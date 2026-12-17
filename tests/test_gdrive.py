"""Drive uploads: private by default, refuse to overwrite, md5-verified, one function and one CLI."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from lib.data import gdrive, gsheets

CONTENT = b"PK workbook"
LOCAL_MD5 = hashlib.md5(CONTENT).hexdigest()
FOLDER_URL = "https://drive.google.com/drive/folders/FOLDER1?usp=sharing"


def listed(*files):
    return {
        "files": [{"id": i, "name": "book.xlsx", "md5Checksum": m, "size": "11", "modifiedTime": "t"} for i, m in files]
    }


def fake_service(existing=(), created_md5=LOCAL_MD5):
    svc = MagicMock()
    svc.files.return_value.list.return_value.execute.return_value = listed(*existing)
    created = {"id": "NEW1", "name": "book.xlsx", "md5Checksum": created_md5, "size": "11"}
    svc.files.return_value.create.return_value.execute.return_value = created
    svc.files.return_value.update.return_value.execute.return_value = {**created, "id": "OLD1"}
    svc.permissions.return_value.list.return_value.execute.return_value = {"permissions": []}
    return svc


@pytest.fixture
def book(tmp_path):
    path = tmp_path / "book.xlsx"
    path.write_bytes(CONTENT)
    return path


@pytest.fixture(autouse=True)
def _no_media(monkeypatch):
    monkeypatch.setattr("googleapiclient.http.MediaFileUpload", lambda *a, **k: ("media", a, k))


def use(monkeypatch, svc):
    monkeypatch.setattr(gdrive, "service", lambda: svc)
    return svc


def test_new_file_is_uploaded_private_and_verified(monkeypatch, book):
    svc = use(monkeypatch, fake_service())
    result = gdrive.upload_file(book, FOLDER_URL)
    assert result == gdrive.DriveFile("NEW1", "book.xlsx", LOCAL_MD5, 11, None)
    assert svc.files.return_value.create.call_args.kwargs["body"] == {"name": "book.xlsx", "parents": ["FOLDER1"]}
    svc.permissions.return_value.create.assert_not_called()  # private unless asked


def test_share_flag_makes_it_viewable_by_anyone_with_the_link(monkeypatch, book):
    svc = use(monkeypatch, fake_service())
    gdrive.upload_file(book, "FOLDER1", share=True)
    perm = svc.permissions.return_value.create.call_args.kwargs["body"]
    assert perm["type"] == "anyone" and perm["role"] == "reader"


def test_existing_file_is_refused_with_a_useful_message_and_nothing_is_changed(monkeypatch, book):
    svc = use(monkeypatch, fake_service(existing=[("OLD1", LOCAL_MD5), ("OLD2", "other")]))
    with pytest.raises(gdrive.FileExistsOnDrive) as err:
        gdrive.upload_file(book, "FOLDER1")
    text = str(err.value)
    assert "already in Drive folder FOLDER1" in text and "Nothing was uploaded" in text
    assert "https://drive.google.com/file/d/OLD1/view" in text and "SAME content" in text
    assert "DIFFERENT from your local file" in text
    assert "--update" in text and "--trash" in text
    svc.files.return_value.create.assert_not_called()
    svc.files.return_value.update.assert_not_called()


def test_update_replaces_contents_and_keeps_the_file_id(monkeypatch, book):
    svc = use(monkeypatch, fake_service(existing=[("OLD1", "other")]))
    result = gdrive.upload_file(book, "FOLDER1", on_exists="update")
    assert result.id == "OLD1"
    assert svc.files.return_value.update.call_args.kwargs["fileId"] == "OLD1"
    svc.files.return_value.create.assert_not_called()


def test_update_refuses_when_two_files_share_the_name(monkeypatch, book):
    use(monkeypatch, fake_service(existing=[("OLD1", "a"), ("OLD2", "b")]))
    with pytest.raises(gdrive.DriveError, match="cannot tell which to update"):
        gdrive.upload_file(book, "FOLDER1", on_exists="update")


def test_trash_trashes_every_old_copy_then_uploads_a_new_one(monkeypatch, book):
    svc = use(monkeypatch, fake_service(existing=[("OLD1", "a"), ("OLD2", "b")]))
    result = gdrive.upload_file(book, "FOLDER1", on_exists="trash")
    trashed = [c.kwargs for c in svc.files.return_value.update.call_args_list]
    assert [(t["fileId"], t["body"]) for t in trashed] == [("OLD1", {"trashed": True}), ("OLD2", {"trashed": True})]
    assert result.id == "NEW1"


def test_a_corrupted_upload_is_an_error(monkeypatch, book):
    use(monkeypatch, fake_service(created_md5="deadbeef"))
    with pytest.raises(gdrive.DriveError, match="differs from the local file"):
        gdrive.upload_file(book, "FOLDER1")


def test_name_override_app_properties_and_mime_guess(monkeypatch, tmp_path):
    svc = use(monkeypatch, fake_service())
    path = tmp_path / "x.docx"
    path.write_bytes(CONTENT)
    gdrive.upload_file(path, "FOLDER1", name="Response.docx", app_properties={"citekey": "k"})
    body = svc.files.return_value.create.call_args.kwargs["body"]
    assert body == {"name": "Response.docx", "parents": ["FOLDER1"], "appProperties": {"citekey": "k"}}
    assert "wordprocessingml" in (gdrive.mimetypes.guess_type("x.docx")[0] or "")


def test_folder_id_from_url_or_id():
    assert gdrive.folder_id_from(FOLDER_URL) == "FOLDER1"
    assert gdrive.folder_id_from("FOLDER1") == "FOLDER1"


def test_query_values_are_escaped():
    assert gdrive._q("it's a \\ test") == "it\\'s a \\\\ test"


def test_missing_local_file(monkeypatch, tmp_path):
    use(monkeypatch, fake_service())
    with pytest.raises(FileNotFoundError):
        gdrive.upload_file(tmp_path / "nope.xlsx", "FOLDER1")


def test_cli_fails_by_default_when_the_file_exists(monkeypatch, book, capsys):
    use(monkeypatch, fake_service(existing=[("OLD1", LOCAL_MD5)]))
    assert gdrive.main(["upload", FOLDER_URL, str(book)]) == 1
    assert "already in Drive folder" in capsys.readouterr().err


def test_cli_update_and_json(monkeypatch, book, capsys):
    use(monkeypatch, fake_service(existing=[("OLD1", "other")]))
    assert gdrive.main(["upload", FOLDER_URL, str(book), "--update", "--json"]) == 0
    (row,) = json.loads(capsys.readouterr().out)
    assert row["status"] == "uploaded" and row["id"] == "OLD1"


def test_cli_dry_run_changes_nothing(monkeypatch, book, capsys):
    svc = use(monkeypatch, fake_service(existing=[("OLD1", "other")]))
    assert gdrive.main(["upload", FOLDER_URL, str(book), "--dry-run"]) == 0
    assert "DIFFERENT" in capsys.readouterr().out
    svc.files.return_value.create.assert_not_called()
    svc.files.return_value.update.assert_not_called()


def test_cli_rejects_update_with_trash(book):
    with pytest.raises(SystemExit):
        gdrive.main(["upload", "F", str(book), "--update", "--trash"])


def test_service_uses_the_cached_google_login(monkeypatch):
    seen = {}

    def fake_creds(scopes=None):
        seen["scopes"] = scopes
        return "creds"

    monkeypatch.setattr(gsheets, "get_user_credentials", fake_creds)
    monkeypatch.setattr("googleapiclient.discovery.build", lambda *a, **k: seen.update(args=a, kwargs=k) or "svc")
    gdrive.service.cache_clear()
    assert gdrive.service() == "svc"
    gdrive.service.cache_clear()
    assert seen["args"] == ("drive", "v3") and seen["kwargs"]["credentials"] == "creds"
    assert seen["scopes"] == gdrive.SCOPES == ["https://www.googleapis.com/auth/drive"]


def test_missing_login_tells_the_user_to_run_google_login(monkeypatch, tmp_path):
    monkeypatch.setattr(gsheets, "_gspread_token_path", lambda: tmp_path / "none.json")
    gdrive.service.cache_clear()
    with pytest.raises(gsheets.GoogleLoginRequired, match="just google-login"):
        gdrive.service()
    gdrive.service.cache_clear()


def test_get_user_credentials_refreshes_a_stale_token(monkeypatch, tmp_path):
    token = {
        "refresh_token": "r",
        "client_id": "id",
        "client_secret": "s",
        "token_uri": "https://oauth2.googleapis.com/token",
        "scopes": ["https://www.googleapis.com/auth/drive"],
    }
    path = tmp_path / "token.json"
    path.write_text(json.dumps(token))
    monkeypatch.setattr(gsheets, "_gspread_token_path", lambda: path)
    refreshed = []

    def fake_refresh(self, request):
        refreshed.append(self)
        self.token = "access"

    monkeypatch.setattr("google.oauth2.credentials.Credentials.refresh", fake_refresh)
    creds = gsheets.get_user_credentials(gdrive.SCOPES)
    assert refreshed and creds.token == "access" and creds.refresh_token == "r"


def test_whoami_reports_folder_and_shared_drive(monkeypatch):
    svc = MagicMock()
    svc.files.return_value.get.return_value.execute.return_value = {"id": "ROOT", "name": "Public", "driveId": "D1"}
    use(monkeypatch, svc)
    assert gdrive.whoami("ROOT") == {"folder": "Public", "id": "ROOT", "shared_drive": True}


# --- converting, reading and writing Google-native files -------------------------------------------------------


def native(mime, name="Doc", id="D1"):
    return {"id": id, "name": name, "mimeType": mime}


def test_url_depends_on_the_file_type():
    assert gdrive.DriveFile("D1", mime=gdrive.DOC_MIME).url == "https://docs.google.com/document/d/D1/edit"
    assert gdrive.DriveFile("S1", mime=gdrive.SHEET_MIME).url == "https://docs.google.com/spreadsheets/d/S1/edit"
    assert gdrive.DriveFile("F1", mime="application/pdf").url == "https://drive.google.com/file/d/F1/view"


def test_file_id_from_any_google_url():
    assert gdrive.file_id_from("https://docs.google.com/document/d/ABC_123-x/edit?tab=t.0") == "ABC_123-x"
    assert gdrive.file_id_from("https://docs.google.com/spreadsheets/d/SHEET9/edit#gid=0") == "SHEET9"
    assert gdrive.file_id_from("https://drive.google.com/file/d/FILE7/view?usp=sharing") == "FILE7"
    assert gdrive.file_id_from("https://drive.google.com/open?id=OPEN1") == "OPEN1"
    assert gdrive.file_id_from("RAWID") == "RAWID"


def test_convert_to_doc_creates_a_native_doc_named_by_the_stem(monkeypatch, tmp_path):
    svc = fake_service()
    svc.files.return_value.create.return_value.execute.return_value = native(gdrive.DOC_MIME, "Response", "DOC1")
    use(monkeypatch, svc)
    path = tmp_path / "Response.docx"
    path.write_bytes(CONTENT)
    result = gdrive.upload_file(path, "FOLDER1", convert_to="doc")
    body = svc.files.return_value.create.call_args.kwargs["body"]
    assert body == {"name": "Response", "parents": ["FOLDER1"], "mimeType": gdrive.DOC_MIME}
    assert result.url == "https://docs.google.com/document/d/DOC1/edit" and result.md5 is None


def test_convert_that_does_not_come_back_native_is_an_error(monkeypatch, tmp_path):
    use(monkeypatch, fake_service())  # the fake returns an ordinary file
    path = tmp_path / "Response.docx"
    path.write_bytes(CONTENT)
    with pytest.raises(gdrive.DriveError, match="did not convert"):
        gdrive.upload_file(path, "FOLDER1", convert_to="doc")


def test_existing_native_doc_blocks_upload_and_says_it_cannot_compare(monkeypatch, tmp_path):
    svc = fake_service()
    svc.files.return_value.list.return_value.execute.return_value = {"files": [native(gdrive.DOC_MIME, "Response")]}
    use(monkeypatch, svc)
    path = tmp_path / "Response.docx"
    path.write_bytes(CONTENT)
    with pytest.raises(gdrive.FileExistsOnDrive, match="Google-native file"):
        gdrive.upload_file(path, "FOLDER1", convert_to="doc")


def svc_for_read(mime, name="Thing", content=b"hello"):
    svc = MagicMock()
    svc.files.return_value.get.return_value.execute.return_value = native(mime, name, "ID1")
    svc.files.return_value.export.return_value.execute.return_value = content
    svc.files.return_value.get_media.return_value.execute.return_value = content
    return svc


def test_a_doc_is_exported_as_markdown_by_default(monkeypatch):
    svc = use(monkeypatch, svc_for_read(gdrive.DOC_MIME, content=b"# Title"))
    assert gdrive.read_text("https://docs.google.com/document/d/ID1/edit") == "# Title"
    assert svc.files.return_value.export.call_args.kwargs == {"fileId": "ID1", "mimeType": "text/markdown"}


def test_export_format_is_validated(monkeypatch):
    use(monkeypatch, svc_for_read(gdrive.DOC_MIME))
    with pytest.raises(gdrive.DriveError, match="can be exported as"):
        gdrive.fetch("ID1", format="xlsx")


def test_an_ordinary_file_is_downloaded_as_stored_and_refuses_a_format(monkeypatch):
    svc = use(monkeypatch, svc_for_read("application/pdf", content=b"%PDF"))
    assert gdrive.fetch("ID1") == b"%PDF"
    svc.files.return_value.get_media.assert_called_once()
    with pytest.raises(gdrive.DriveError, match="downloaded as stored"):
        gdrive.fetch("ID1", format="pdf")


def test_binary_files_are_not_read_as_text(monkeypatch):
    use(monkeypatch, svc_for_read("application/pdf"))
    with pytest.raises(gdrive.DriveError, match="binary file"):
        gdrive.read_text("ID1")


def test_download_saves_to_disk(monkeypatch, tmp_path):
    use(monkeypatch, svc_for_read(gdrive.DOC_MIME, content=b"PKdocx"))
    out = gdrive.download("ID1", tmp_path / "sub" / "r.docx", format="docx")
    assert out.read_bytes() == b"PKdocx"


def test_read_sheet_builds_a_typed_dataframe(monkeypatch):
    use(monkeypatch, svc_for_read(gdrive.SHEET_MIME))
    worksheet = MagicMock()
    worksheet.get_all_values.return_value = [["state", "rate", "note"], ["CT", 0.12, ""], ["MA", 0.15, "x"]]
    book = MagicMock(sheet1=worksheet)
    monkeypatch.setattr(gsheets, "open_sheet_by_id", lambda sheet_id: book)
    frame = gdrive.read_sheet("ID1")
    assert frame.columns == ["state", "rate", "note"]
    assert frame["rate"].to_list() == [0.12, 0.15] and frame["note"].to_list() == [None, "x"]


def test_read_sheet_picks_a_tab_and_can_ask_for_formulas(monkeypatch):
    use(monkeypatch, svc_for_read(gdrive.SHEET_MIME))
    worksheet = MagicMock()
    worksheet.get_all_values.return_value = [["a"], ["=1+1"]]
    book = MagicMock()
    book.worksheet.return_value = worksheet
    monkeypatch.setattr(gsheets, "open_sheet_by_id", lambda sheet_id: book)
    frame = gdrive.read_sheet("ID1", "Inputs", formulas=True)
    book.worksheet.assert_called_once_with("Inputs")
    assert frame["a"].to_list() == ["=1+1"]
    assert worksheet.get_all_values.call_args.kwargs["value_render_option"].name == "formula"


def test_create_doc_converts_markdown_with_pandoc_then_uploads_a_native_doc(monkeypatch, tmp_path):
    md = tmp_path / "Proposal.md"
    md.write_text("# Proposal\n\nText with a footnote.[^1]\n\n[^1]: The note.\n")
    svc = fake_service()
    svc.files.return_value.create.return_value.execute.return_value = native(gdrive.DOC_MIME, "Proposal", "DOC2")
    use(monkeypatch, svc)
    captured = {}
    real_upload = gdrive.upload_file

    def spy(path, folder, **kw):
        captured["magic"] = Path(path).read_bytes()[:2]  # a real .docx is a zip file
        captured["kw"] = kw
        return real_upload(path, folder, **kw)

    monkeypatch.setattr(gdrive, "upload_file", spy)
    doc = gdrive.create_doc(md, "FOLDER1", share=False, house_style=False)
    assert captured["magic"] == b"PK" and captured["kw"]["convert_to"] == "doc" and captured["kw"]["name"] == "Proposal"
    assert doc.url == "https://docs.google.com/document/d/DOC2/edit"


def test_create_doc_embeds_images_relative_to_the_markdown_file(monkeypatch, tmp_path):
    memo_dir = tmp_path / "memos"
    (memo_dir / "m1").mkdir(parents=True)
    # A 1x1 PNG.
    (memo_dir / "m1" / "fig-1.png").write_bytes(
        bytes.fromhex(
            "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
            "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082"
        )
    )
    md = memo_dir / "m.md"
    md.write_text("# Memo\n\n![A chart](m1/fig-1.png)\n")
    monkeypatch.chdir(tmp_path)  # not the Markdown file's folder
    svc = fake_service()
    svc.files.return_value.create.return_value.execute.return_value = native(gdrive.DOC_MIME, "m", "DOC4")
    use(monkeypatch, svc)
    captured = {}
    real_upload = gdrive.upload_file

    def spy(path, folder, **kw):
        with zipfile.ZipFile(path) as z:
            captured["media"] = [n for n in z.namelist() if n.startswith("word/media/")]
        return real_upload(path, folder, **kw)

    monkeypatch.setattr(gdrive, "upload_file", spy)
    gdrive.create_doc(md, "FOLDER1", share=False, house_style=False)
    assert captured["media"], "the image was dropped from the .docx"


def test_cli_get_prints_a_doc_and_demands_out_for_binary_formats(monkeypatch, capsys, tmp_path):
    use(monkeypatch, svc_for_read(gdrive.DOC_MIME, content=b"# Hi"))
    assert gdrive.main(["get", "ID1"]) == 0
    assert capsys.readouterr().out == "# Hi"
    assert gdrive.main(["get", "ID1", "--format", "docx"]) == 1
    assert "--out" in capsys.readouterr().err
    assert gdrive.main(["get", "ID1", "--format", "docx", "--out", str(tmp_path / "x.docx")]) == 0


def test_cli_convert_flag(monkeypatch, tmp_path, capsys):
    svc = fake_service()
    svc.files.return_value.create.return_value.execute.return_value = native(gdrive.DOC_MIME, "R", "DOC3")
    use(monkeypatch, svc)
    path = tmp_path / "R.docx"
    path.write_bytes(CONTENT)
    assert gdrive.main(["upload", "FOLDER1", str(path), "--convert", "doc"]) == 0
    assert "docs.google.com/document/d/DOC3/edit" in capsys.readouterr().out
