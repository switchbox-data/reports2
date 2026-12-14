"""Tests for lib.just.watch (reload injection, state endpoint, relevance filter, error survival)."""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import pytest

from lib.just import watch
from lib.just.render import RenderError


def _get(url: str) -> tuple[int, str, str]:
    with urllib.request.urlopen(url, timeout=5) as resp:
        return resp.status, resp.headers.get("Content-Type", ""), resp.read().decode()


def test_inject_reload_goes_before_closing_body() -> None:
    out = watch.inject_reload(b"<html><body><p>hi</p></BODY></html>").decode()

    assert out.index("sb-scroll") < out.index("</BODY>")
    assert "<p>hi</p>" in out


def test_inject_reload_appends_when_no_body() -> None:
    out = watch.inject_reload(b"<p>fragment</p>").decode()

    assert out.startswith("<p>fragment</p>")
    assert out.endswith("</script>")


def test_is_relevant_filters_outputs_and_caches(tmp_path: Path) -> None:
    root = tmp_path / "report"
    assert watch.is_relevant(root / "index.qmd", root)
    assert watch.is_relevant(root / "notebooks" / "helper.py", root)
    assert watch.is_relevant(root / "_quarto.yml", root)
    # render output and caches must not retrigger a render
    assert not watch.is_relevant(root / "docs" / "index.html", root)
    assert not watch.is_relevant(root / "index.html", root)
    assert not watch.is_relevant(root / "index_files" / "fig.svg", root)
    assert not watch.is_relevant(root / "cache" / "data.py", root)
    assert not watch.is_relevant(root / ".quarto" / "x.yml", root)
    assert not watch.is_relevant(root / "doc.quarto_ipynb_3", root)
    # shared style files outside the report still count, including HTML templates
    assert watch.is_relevant(tmp_path / ".style" / "switchbox.html", root)
    assert watch.is_relevant(tmp_path / ".style" / "switchbox.scss", root)


def test_preview_state_versions_and_errors() -> None:
    state = watch.PreviewState()
    assert state.snapshot() == {"version": 0, "rendering": False, "error": None}

    state.start()
    assert state.snapshot()["rendering"] is True
    state.finish("boom")
    assert state.snapshot() == {"version": 1, "rendering": False, "error": "boom"}
    state.start()
    state.finish(None)
    assert state.snapshot() == {"version": 2, "rendering": False, "error": None}


def test_server_injects_reload_and_serves_state(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "doc.html").write_text("<html><body>content</body></html>")
    (docs / "plain.svg").write_text("<svg/>")
    state = watch.PreviewState()
    server = watch.serve(docs, state)
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        status, ctype, body = _get(f"{base}/doc.html")
        assert status == 200
        assert "text/html" in ctype
        assert "content" in body
        assert "sb-scroll" in body

        _, _, svg = _get(f"{base}/plain.svg")
        assert svg == "<svg/>"  # non-HTML is served untouched

        _, ctype, raw = _get(f"{base}{watch.STATE_PATH}")
        assert "json" in ctype
        assert json.loads(raw)["version"] == 0
    finally:
        server.shutdown()


def test_server_shows_error_page_when_first_render_failed(tmp_path: Path) -> None:
    state = watch.PreviewState()
    state.finish("Quarto render failed")
    server = watch.serve(tmp_path / "docs", state)
    try:
        status, _, body = _get(f"http://127.0.0.1:{server.server_address[1]}/doc.html")
        assert status == 200
        assert "Quarto render failed" in body
    finally:
        server.shutdown()


def test_render_once_survives_render_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    state = watch.PreviewState()

    def fail(_qmd: Path, **_kw: object) -> Path:
        raise RenderError("Quarto render failed")

    monkeypatch.setattr(watch, "render_single", fail)
    watch.render_once(Path("doc.qmd"), state)
    assert state.snapshot() == {"version": 1, "rendering": False, "error": "Quarto render failed"}

    monkeypatch.setattr(watch, "render_single", lambda _qmd, **_kw: Path("docs/doc.html"))
    watch.render_once(Path("doc.qmd"), state)
    assert state.snapshot() == {"version": 2, "rendering": False, "error": None}


def test_render_once_survives_unexpected_exceptions(monkeypatch: pytest.MonkeyPatch) -> None:
    state = watch.PreviewState()

    def explode(**_kw: object) -> Path:
        raise OSError("disk full")

    monkeypatch.setattr(watch, "render_project", explode)
    watch.render_once(None, state)

    assert state.snapshot()["error"] == "OSError: disk full"


def test_page_for() -> None:
    assert watch.page_for(None) == "index.html"
    assert watch.page_for(Path("notebooks/a.qmd")) == "notebooks/a.html"


def test_render_once_keeps_kernel_warm(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, object] = {}

    def record(_qmd: Path, execute_daemon: int | None = None) -> Path:
        seen["daemon"] = execute_daemon
        return Path("docs/doc.html")

    monkeypatch.setattr(watch, "render_single", record)
    watch.render_once(Path("doc.qmd"), watch.PreviewState())

    assert seen["daemon"] == watch.EXECUTE_DAEMON_SECONDS
