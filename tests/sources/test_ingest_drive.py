"""The public Drive copy used by source ingest: reused by ID or citekey tag, md5-checked, shared once."""

from __future__ import annotations

import pytest

from lib.data import gdrive
from lib.sources import ingest


@pytest.fixture
def book(monkeypatch, tmp_path):
    monkeypatch.setenv("GDRIVE_PUBLIC_FOLDER_ID", "ROOT")
    path = tmp_path / "model.xlsx"
    path.write_bytes(b"PK workbook")
    return path


def patch(monkeypatch, **fns):
    for name, fn in fns.items():
        monkeypatch.setattr(gdrive, name, fn)


def test_new_upload_goes_to_the_project_folder_tagged_and_shared(monkeypatch, book):
    seen = {}
    patch(
        monkeypatch,
        get_file=lambda fid: None,
        find_by_property=lambda k, v: None,
        ensure_folder=lambda name, parent: seen.update(folder=(name, parent)) or "PROJ",
        upload_file=lambda path, folder, **kw: (
            seen.update(upload=(folder, kw)) or gdrive.DriveFile("NEW1", "model.xlsx", "m1")
        ),
    )
    result = ingest._public_drive_copy(book, "ma_hp_rates", "madpu_X_2025", "m1")
    assert result.id == "NEW1" and seen["folder"] == ("ma_hp_rates", "ROOT")
    assert seen["upload"] == ("PROJ", {"share": True, "app_properties": {"citekey": "madpu_X_2025", "md5": "m1"}})


def test_existing_public_file_is_reused_without_uploading_or_sharing(monkeypatch, book):
    old = gdrive.DriveFile("OLD1", "model.xlsx", "m1")
    boom = lambda *a, **k: pytest.fail("must not be called")  # noqa: E731
    patch(
        monkeypatch,
        get_file=lambda fid: None,
        find_by_property=lambda k, v: old,
        is_public=lambda fid: True,
        upload_file=boom,
        share_anyone=boom,
    )
    assert ingest._public_drive_copy(book, "ma_hp_rates", "madpu_X_2025", "m1") is old


def test_existing_private_file_gets_shared(monkeypatch, book):
    shared = []
    patch(
        monkeypatch,
        get_file=lambda fid: gdrive.DriveFile(fid, "model.xlsx", "m1"),
        is_public=lambda fid: False,
        share_anyone=shared.append,
    )
    ingest._public_drive_copy(book, "ma_hp_rates", "madpu_X_2025", "m1", file_id="OLD1")
    assert shared == ["OLD1"]


def test_md5_mismatch_is_an_error(monkeypatch, book):
    patch(monkeypatch, get_file=lambda fid: gdrive.DriveFile(fid, "model.xlsx", "different"))
    with pytest.raises(ingest.IngestError, match="expected m1"):
        ingest._public_drive_copy(book, "ma_hp_rates", "madpu_X_2025", "m1", file_id="OLD1")
