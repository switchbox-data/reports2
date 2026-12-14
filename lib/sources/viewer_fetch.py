"""Fetch files that only a real browser can get, through Positron's Viewer, without leaving Positron.

Some sites block the server: they answer scripts and headless browsers with a 403, a decoy page or a Cloudflare
check. Positron's Viewer is a real browser window on the user's laptop, and Claude Code drives it with the positron
MCP ``positronViewer.*`` commands. Two pieces make it a fetcher:

* **The route** (:func:`set_route`). When Positron is connected to a remote host, the Viewer's requests go out
  through that host by default (``workbench.browser.enableRemoteProxy``). ``server`` keeps that: the site sees the
  server's address, and the page can reach this machine's ``localhost``. ``laptop`` turns it off: the site sees the
  laptop's home address, which is what gets past address blocks and Cloudflare checks, but ``localhost`` is then the
  laptop's. The setting lives in the remote host's Machine settings file, and Positron applies a change at once.
* **The receiver** (:func:`serve`). A small HTTP server on ``127.0.0.1`` that the page POSTs each file to, with the
  route on ``server``. It writes the body to a local folder under the name given in ``?name=``.

So a blocked file is fetched with the route on ``laptop`` and kept in the page's memory, then the route goes back to
``server`` and the page posts it here. The steps for agents are in
``.claude/skills/discover-sources/browser-handoff.md``.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Literal
from urllib.parse import parse_qs, urlparse

PROXY_KEY = "workbench.browser.enableRemoteProxy"
DEFAULT_PORT = 8765

Route = Literal["laptop", "server", "default"]


class NotRemote(RuntimeError):
    """This machine is not a Positron remote host, so the Viewer already runs here and needs no route change."""


def settings_path() -> Path:
    """The Positron remote host's Machine settings file (override with ``POSITRON_REMOTE_SETTINGS``)."""
    override = os.environ.get("POSITRON_REMOTE_SETTINGS")
    if override:
        return Path(override)
    return Path.home() / ".positron-server" / "data" / "Machine" / "settings.json"


def set_route(route: Route, path: Path | None = None) -> str:
    """Point the Viewer's traffic at the laptop or the server; ``default`` removes the override. Returns a summary."""
    path = path or settings_path()
    if not path.parent.is_dir():
        raise NotRemote(
            f"No Positron remote settings at {path.parent}. Positron runs on this machine, so the Viewer already "
            "uses this machine's address and localhost: no route change is needed."
        )
    text = path.read_text(encoding="utf-8") if path.exists() else "{}"
    try:
        settings = json.loads(text or "{}")
    except json.JSONDecodeError as err:
        raise ValueError(f"{path} is not plain JSON ({err}); set {PROXY_KEY} by hand in Positron's settings") from err
    if route == "default":
        settings.pop(PROXY_KEY, None)
    else:
        settings[PROXY_KEY] = route == "server"
    path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    return {
        "laptop": "Viewer traffic now leaves from the laptop",
        "server": "Viewer traffic now goes through this server",
    }.get(route, "Viewer route back to Positron's default (through this server)")


def safe_name(name: str) -> str:
    """A bare file name: no folders, no leading dots, nothing outside letters, digits and ``._- ()``."""
    base = Path(name.replace("\\", "/")).name
    base = re.sub(r"[^A-Za-z0-9._\- ()]", "_", base).lstrip(".")
    return base or "download.bin"


def describe(body: bytes) -> str:
    """What the bytes look like, so a decoy web page saved as ``.pdf`` is caught at once."""
    head = body[:512].lstrip().lower()
    if body.startswith(b"%PDF-"):
        return "pdf"
    if body.startswith(b"PK\x03\x04"):
        return "zip (xlsx/docx/zip)"
    if head.startswith((b"<!doctype html", b"<html")) or b"<head" in head:
        return "html"
    return "other"


def _handler(dest: Path, on_file: Callable[[dict[str, object]], None]) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def _cors(self) -> None:
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.send_header("Access-Control-Allow-Private-Network", "true")

        def do_OPTIONS(self) -> None:
            self.send_response(204)
            self._cors()
            self.end_headers()

        def do_POST(self) -> None:
            name = safe_name(parse_qs(urlparse(self.path).query).get("name", ["download.bin"])[0])
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            out = dest / name
            out.write_bytes(body)
            record: dict[str, object] = {
                "name": name,
                "path": str(out),
                "bytes": len(body),
                "md5": hashlib.md5(body).hexdigest(),
            }
            record["looks_like"] = describe(body)
            on_file(record)
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(record).encode())

        def log_message(self, format: str, *args: object) -> None:  # quiet: one JSON line per file instead
            return

    return Handler


def make_server(dest: Path, port: int = DEFAULT_PORT, on_file: Callable[[dict[str, object]], None] | None = None):
    """A receiver bound to 127.0.0.1 that writes each POSTed body into ``dest``."""
    dest.mkdir(parents=True, exist_ok=True)
    return ThreadingHTTPServer(("127.0.0.1", port), _handler(dest, on_file or (lambda _r: None)))


def serve(dest: Path, port: int = DEFAULT_PORT, idle_timeout: float = 900) -> None:
    """Receive files until ``idle_timeout`` seconds pass with none arriving; print one JSON line per file."""
    last = [0.0]
    stop = threading.Event()

    def on_file(record: dict[str, object]) -> None:
        print(json.dumps(record), flush=True)
        last[0] = 0.0

    server = make_server(dest, port, on_file)
    print(json.dumps({"listening": f"http://localhost:{port}/", "dest": str(dest.resolve())}), flush=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        while not stop.wait(5):
            last[0] += 5
            if last[0] >= idle_timeout:
                print(json.dumps({"stopped": f"no file for {idle_timeout:.0f} s"}), flush=True)
                break
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
