"""Browser downloads reach the server through Drive's sources_inbox folder."""

from __future__ import annotations

import hashlib

import pytest

from lib.data import gdrive
from lib.sources import browser_inbox

PDF = b"%PDF-1.7 brief"
MD5 = hashlib.md5(PDF).hexdigest()


def fake_drive(monkeypatch, listings, trashed):
    """``list_folder`` returns each listing in turn (the last one repeats); downloads write PDF."""
    calls = iter(listings)
    last: list[list[gdrive.DriveFile]] = [[]]

    def list_folder(folder, name=None):
        last[0] = next(calls, last[0])
        return last[0]

    def download(ref, path, *, format=None):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(PDF)
        return path

    monkeypatch.setattr(gdrive, "list_folder", list_folder)
    monkeypatch.setattr(gdrive, "download", download)
    monkeypatch.setattr(gdrive, "trash_file", trashed.append)


def test_waits_for_sync_then_moves_the_file(monkeypatch, tmp_path):
    trashed: list[str] = []
    arrived = gdrive.DriveFile("F1", "brief.pdf", MD5)
    fake_drive(monkeypatch, [[], [], [arrived]], trashed)
    sleeps: list[float] = []
    out = browser_inbox.pull("brief.pdf", tmp_path, timeout=60, poll=5, sleep=sleeps.append)
    assert out == tmp_path / "brief.pdf" and out.read_bytes() == PDF
    assert sleeps == [5, 5] and trashed == ["F1"]


def test_keep_leaves_the_file_on_drive(monkeypatch, tmp_path):
    trashed: list[str] = []
    fake_drive(monkeypatch, [[gdrive.DriveFile("F1", "brief.pdf", MD5)]], trashed)
    browser_inbox.pull("brief.pdf", tmp_path, keep=True, sleep=lambda s: None)
    assert trashed == []


def test_matches_the_copy_chrome_renames(monkeypatch):
    files = [gdrive.DriveFile("A", "brief.pdf", "x"), gdrive.DriveFile("B", "brief (1).pdf", "y")]
    hit = browser_inbox.match(files, "brief.pdf")
    assert hit is not None and hit.id == "B"
    assert browser_inbox.match(files, "other.pdf") is None


def test_timeout_explains_the_setup(monkeypatch, tmp_path):
    fake_drive(monkeypatch, [[]], [])
    with pytest.raises(browser_inbox.NotArrived, match="chrome://settings/downloads"):
        browser_inbox.pull("brief.pdf", tmp_path, timeout=10, poll=5, sleep=lambda s: None)


def test_md5_mismatch_moves_nothing(monkeypatch, tmp_path):
    trashed: list[str] = []
    fake_drive(monkeypatch, [[gdrive.DriveFile("F1", "brief.pdf", "wrong")]], trashed)
    with pytest.raises(RuntimeError, match="md5"):
        browser_inbox.pull("brief.pdf", tmp_path, sleep=lambda s: None)
    assert trashed == [] and not (tmp_path / "brief.pdf").exists()
