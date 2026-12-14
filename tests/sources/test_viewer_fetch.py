"""Files the Positron Viewer fetches reach the server through a localhost receiver; the route setting is ours to flip."""

from __future__ import annotations

import json
import threading
import urllib.request

import pytest

from lib.sources import viewer_fetch


@pytest.fixture
def settings(tmp_path, monkeypatch):
    path = tmp_path / "Machine" / "settings.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"terminal.integrated.defaultProfile.linux": "zsh"}))
    monkeypatch.setenv("POSITRON_REMOTE_SETTINGS", str(path))
    return path


def test_route_laptop_then_server_then_default_keeps_other_settings(settings):
    viewer_fetch.set_route("laptop")
    assert json.loads(settings.read_text())[viewer_fetch.PROXY_KEY] is False
    viewer_fetch.set_route("server")
    assert json.loads(settings.read_text())[viewer_fetch.PROXY_KEY] is True
    viewer_fetch.set_route("default")
    assert json.loads(settings.read_text()) == {"terminal.integrated.defaultProfile.linux": "zsh"}


def test_route_creates_a_missing_settings_file(tmp_path, monkeypatch):
    path = tmp_path / "Machine" / "settings.json"
    path.parent.mkdir()
    monkeypatch.setenv("POSITRON_REMOTE_SETTINGS", str(path))
    viewer_fetch.set_route("laptop")
    assert json.loads(path.read_text()) == {viewer_fetch.PROXY_KEY: False}


def test_route_refuses_when_positron_is_not_remote(tmp_path, monkeypatch):
    monkeypatch.setenv("POSITRON_REMOTE_SETTINGS", str(tmp_path / "nowhere" / "settings.json"))
    with pytest.raises(viewer_fetch.NotRemote):
        viewer_fetch.set_route("laptop")


def test_route_refuses_settings_with_comments(settings):
    settings.write_text('{\n  // a comment\n  "a": 1\n}')
    with pytest.raises(ValueError):
        viewer_fetch.set_route("laptop")
    assert "// a comment" in settings.read_text()


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ("brief.pdf", "brief.pdf"),
        ("../../etc/passwd", "passwd"),
        ("..\\x.pdf", "x.pdf"),
        (".hidden", "hidden"),
        ("a/b;rm -rf.pdf", "b_rm -rf.pdf"),
        ("", "download.bin"),
    ],
)
def test_safe_name(given, expected):
    assert viewer_fetch.safe_name(given) == expected


def test_describe_flags_decoy_pages():
    assert viewer_fetch.describe(b"%PDF-1.7 ...") == "pdf"
    assert viewer_fetch.describe(b"PK\x03\x04rest") == "zip (xlsx/docx/zip)"
    assert viewer_fetch.describe(b"\n<!DOCTYPE html><html>Just a moment...") == "html"
    assert viewer_fetch.describe(b"a,b\n1,2\n") == "other"


def test_receiver_writes_the_posted_file_with_cors(tmp_path):
    got: list[dict[str, object]] = []
    server = viewer_fetch.make_server(tmp_path / "inbox", port=0, on_file=got.append)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        pre = urllib.request.Request(f"http://127.0.0.1:{port}/?name=x.pdf", method="OPTIONS")
        with urllib.request.urlopen(pre) as resp:
            assert resp.status == 204
            assert resp.headers["Access-Control-Allow-Private-Network"] == "true"
        req = urllib.request.Request(f"http://127.0.0.1:{port}/?name=../brief.pdf", data=b"%PDF-1.7 brief")
        with urllib.request.urlopen(req) as resp:
            record = json.loads(resp.read())
            assert resp.headers["Access-Control-Allow-Origin"] == "*"
    finally:
        server.shutdown()
        server.server_close()
    assert (tmp_path / "inbox" / "brief.pdf").read_bytes() == b"%PDF-1.7 brief"
    assert record["name"] == "brief.pdf"
    assert record["looks_like"] == "pdf"
    assert got == [record]
