#!/usr/bin/env python3
"""Preview a Quarto report: re-render on save through ``lib.just.render`` and live-reload.

Run from a report directory (like ``just render``):

    uv run python -m lib.just.watch                 # whole project, serves index.html
    uv run python -m lib.just.watch foo.qmd         # one document

What it does:

1. Renders once with the same pipeline as ``just render`` (output in ``docs/``,
   ``fig-format`` forwarded, SVGs inlined, diff baseline snapshotted).
2. Serves ``docs/`` on a free localhost port. A small reload script is injected into
   HTML responses at serve time (nothing extra is written to ``docs/``). It polls
   ``/__sb/state``, reloads the page after each successful render (keeping the scroll
   position), and shows a banner, keeping the last good page, when a render fails.
3. Watches the report's sources and re-renders on change (debounced). Changes that
   arrive during a render are batched into exactly one follow-up render.
4. Prints ``SB_PREVIEW_URL=<url>`` once the server is listening. The SB Quarto editor
   extension (``tools/sb-quarto``) reads that line to open the preview pane.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import signal
import sys
import threading
from dataclasses import dataclass, field
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from watchfiles import watch

from lib.just.render import RenderError, render_project, render_single

STATE_PATH = "/__sb/state"
# Seconds the Jupyter kernel stays warm between renders (what `quarto preview` does).
EXECUTE_DAEMON_SECONDS = 600
URL_MARKER = "SB_PREVIEW_URL="

# Only these file types trigger a re-render. An allowlist (rather than "everything
# except outputs") keeps files written during a render from re-triggering it.
WATCHED_SUFFIXES = frozenset(
    {".qmd", ".py", ".yml", ".yaml", ".scss", ".css", ".js", ".bib", ".csl", ".lua", ".md", ".html"}
)
IGNORED_DIRS = frozenset(
    {"docs", ".quarto", ".diff", "_freeze", "cache", "__pycache__", ".git", "node_modules", ".ipynb_checkpoints"}
)

RELOAD_SNIPPET = """<script>
(function () {
  var KEY = "sb-scroll:" + location.pathname;
  var saved = null;
  try { saved = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); } catch (e) {}
  if (saved !== null) {
    var restore = function () { window.scrollTo(0, Number(saved)); };
    window.addEventListener("load", function () { restore(); setTimeout(restore, 250); });
  }
  var bar = document.createElement("div");
  bar.style.cssText = "position:fixed;left:0;right:0;bottom:0;z-index:2147483647;" +
    "font:13px/1.4 monospace;white-space:pre-wrap;max-height:40vh;overflow:auto;" +
    "padding:8px 12px;color:#fff;display:none";
  document.addEventListener("DOMContentLoaded", function () { document.body.appendChild(bar); });
  var version = null;
  function show(text, bg) { bar.textContent = text; bar.style.background = bg; bar.style.display = "block"; }
  function poll() {
    fetch("__STATE__", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (s) {
      if (s.rendering) { show("Rendering\\u2026", "#555"); }
      else if (s.error) { show("Render failed (showing last good output):\\n" + s.error, "#b00020"); }
      else { bar.style.display = "none"; }
      if (version === null) { version = s.version; }
      else if (s.version !== version && !s.rendering) {
        version = s.version;
        if (!s.error) {
          try { sessionStorage.setItem(KEY, String(window.scrollY)); } catch (e) {}
          location.reload();
        }
      }
    }).catch(function () {});
  }
  setInterval(poll, 250);
  poll();
})();
</script>""".replace("__STATE__", STATE_PATH)


@dataclass
class PreviewState:
    """Render status shared between the watcher loop and the HTTP handler."""

    version: int = 0
    rendering: bool = False
    error: str | None = None
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def start(self) -> None:
        with self._lock:
            self.rendering = True

    def finish(self, error: str | None) -> None:
        with self._lock:
            self.rendering = False
            self.error = error
            self.version += 1

    def snapshot(self) -> dict[str, object]:
        with self._lock:
            return {"version": self.version, "rendering": self.rendering, "error": self.error}


def inject_reload(page: bytes) -> bytes:
    """Insert the reload script before ``</body>`` (or append it when there is none)."""
    text = page.decode("utf-8", errors="replace")
    match = list(re.finditer(r"</body\s*>", text, flags=re.IGNORECASE))
    snippet = RELOAD_SNIPPET
    if match:
        at = match[-1].start()
        return (text[:at] + snippet + text[at:]).encode("utf-8")
    return (text + snippet).encode("utf-8")


def is_relevant(path: Path, root: Path) -> bool:
    """Whether a changed file should trigger a re-render."""
    suffix = path.suffix.lower()
    if suffix not in WATCHED_SUFFIXES:
        return False
    try:
        parts = path.relative_to(root).parts[:-1]
    except ValueError:  # outside the report dir (e.g. ../.style): only the suffix matters
        return True
    if suffix == ".html":  # HTML inside the report is render output (a render writes it next to the source)
        return False
    return not any(part in IGNORED_DIRS or part.endswith("_files") for part in parts)


def error_page(message: str) -> bytes:
    """Placeholder served when the first render failed and there is no output yet."""
    body = f"<html><body><h2>Render failed</h2><pre>{html.escape(message)}</pre></body></html>"
    return inject_reload(body.encode("utf-8"))


class _Handler(SimpleHTTPRequestHandler):
    state: PreviewState

    def log_message(self, format: str, *args: object) -> None:
        pass

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        route = self.path.split("?", 1)[0].split("#", 1)[0]
        if route == STATE_PATH:
            self._send(200, json.dumps(self.state.snapshot()).encode(), "application/json")
            return

        target = Path(self.translate_path(route))
        if target.is_dir():
            target = target / "index.html"
        if target.suffix == ".html":
            if target.is_file():
                self._send(200, inject_reload(target.read_bytes()), "text/html; charset=utf-8")
                return
            error = self.state.snapshot()["error"]
            if error:
                self._send(200, error_page(str(error)), "text/html; charset=utf-8")
                return
        super().do_GET()

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def serve(docs: Path, state: PreviewState, port: int = 0) -> ThreadingHTTPServer:
    """Start the preview server in a daemon thread and return it (bound to localhost)."""
    docs.mkdir(parents=True, exist_ok=True)
    handler = type("PreviewHandler", (_Handler,), {"state": state})
    server = ThreadingHTTPServer(("127.0.0.1", port), partial(handler, directory=str(docs)))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, name="sb-preview-http", daemon=True).start()
    return server


def render_once(qmd: Path | None, state: PreviewState) -> None:
    """Run one render and record the outcome; never raises (the watcher must survive)."""
    state.start()
    error: str | None = None
    try:
        if qmd is None:
            render_project(execute_daemon=EXECUTE_DAEMON_SECONDS)
        else:
            render_single(qmd, execute_daemon=EXECUTE_DAEMON_SECONDS)
    except RenderError as err:
        error = str(err)
    except Exception as err:
        error = f"{type(err).__name__}: {err}"
    if error:
        print(f"💥 {error}", file=sys.stderr, flush=True)
    state.finish(error)


def page_for(qmd: Path | None) -> str:
    return "index.html" if qmd is None else qmd.with_suffix(".html").as_posix()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path_qmd", nargs="?", help="a .qmd file; omit to preview the whole project")
    parser.add_argument("--port", type=int, default=0, help="port to serve on (default: any free port)")
    parser.add_argument("--debounce-ms", type=int, default=150, help="wait this long after a save before rendering")
    args = parser.parse_args(argv)

    qmd = Path(args.path_qmd) if args.path_qmd else None
    root = Path.cwd()
    state = PreviewState()

    stop = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())

    render_once(qmd, state)
    server = serve(root / "docs", state, args.port)
    print(f"{URL_MARKER}http://127.0.0.1:{server.server_address[1]}/{page_for(qmd)}", flush=True)
    print("👀 Watching for changes (Ctrl+C to stop)", flush=True)

    watch_roots = [root]
    style = root.parent / ".style"
    if style.is_dir():
        watch_roots.append(style)

    try:
        for changes in watch(
            *watch_roots,
            watch_filter=lambda _change, path: is_relevant(Path(path), root),
            debounce=args.debounce_ms,
            stop_event=stop,
            raise_interrupt=False,
        ):
            names = sorted({Path(p).name for _, p in changes})
            print(f"✏️  Changed: {', '.join(names)}", flush=True)
            render_once(qmd, state)
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
