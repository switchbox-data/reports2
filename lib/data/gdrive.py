"""Upload files to Google Drive: one function for scripts and notebooks, one command for the terminal.

Uses the cached Google login that :mod:`lib.data.gsheets` keeps (run ``just google-login`` once). Files are
uploaded **unchanged** (an ``.xlsx`` stays an ``.xlsx``, a ``.docx`` a ``.docx``), checked against Drive's md5, and
**private** unless you ask for sharing.

The default is to refuse. If a file with that name is already in the folder, nothing is uploaded and the error says
what is there and whether it is the same file, because replacing a file Drive is serving can break links people
already have. Replacing is an explicit choice:

- ``on_exists="update"`` replaces the contents and keeps the same file ID, so existing links keep working.
- ``on_exists="trash"`` moves the old file to the trash and uploads a new one with a new link.

In a script::

    from lib.data import gdrive

    file = gdrive.upload_file("filing/CT 26-05-10_RRU-229 Response.docx", "https://drive.google.com/drive/folders/<id>")
    print(file.url)

From the terminal (``just drive-upload`` runs the same thing)::

    uv run python -m lib.data.gdrive upload <folder id or url> <file>... [--update | --trash] [--share] [--dry-run]

Google-native files (Docs, Sheets, Slides) have no bytes to download, so they take a different path from ordinary
files. **Reading:** :func:`read_text` and :func:`fetch` export a Doc (Markdown by default) or Sheet; :func:`read_sheet`
returns a Sheet as a polars DataFrame; :func:`download` saves an ordinary file as-is or exports a native one.
**Writing:** ``upload_file(..., convert_to="doc")`` turns a ``.docx`` into a native Google Doc (``"sheet"`` for an
``.xlsx``); :func:`create_doc` writes a new Doc from a Markdown file. Editing a Doc in place (the Docs API) is not
built yet.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    import polars as pl

SCOPES = ["https://www.googleapis.com/auth/drive"]
FOLDER_MIME = "application/vnd.google-apps.folder"
DOC_MIME = "application/vnd.google-apps.document"
SHEET_MIME = "application/vnd.google-apps.spreadsheet"
SLIDES_MIME = "application/vnd.google-apps.presentation"
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
OnExists = Literal["fail", "update", "trash"]
ConvertTo = Literal["doc", "sheet"]
_NATIVE_MIME: dict[str, str] = {"doc": DOC_MIME, "sheet": SHEET_MIME}
# What a Google-native file can be exported as, and the default when no format is asked for.
EXPORT_FORMATS: dict[str, dict[str, str]] = {
    DOC_MIME: {
        "md": "text/markdown",
        "txt": "text/plain",
        "html": "text/html",
        "docx": DOCX_MIME,
        "pdf": "application/pdf",
    },
    SHEET_MIME: {"xlsx": XLSX_MIME, "csv": "text/csv", "pdf": "application/pdf"},
    SLIDES_MIME: {
        "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "pdf": "application/pdf",
        "txt": "text/plain",
    },
}
DEFAULT_EXPORT = {DOC_MIME: "md", SHEET_MIME: "xlsx", SLIDES_MIME: "pdf"}
_LIST_ARGS = {"supportsAllDrives": True, "includeItemsFromAllDrives": True}
_FILE_FIELDS = "id, name, md5Checksum, size, modifiedTime, mimeType"


class DriveError(RuntimeError):
    """An upload could not be completed or verified."""


@dataclass(frozen=True)
class DriveFile:
    """A file on Drive: ID, name, md5 (none for Google-native files), size in bytes, modified time and MIME type."""

    id: str
    name: str = ""
    md5: str | None = None
    size: int | None = None
    modified: str | None = None
    mime: str = ""

    @property
    def is_native(self) -> bool:
        """A Google Doc, Sheet or Slides file: no bytes of its own, so it is exported rather than downloaded."""
        return self.mime in EXPORT_FORMATS

    @property
    def url(self) -> str:
        kind = {DOC_MIME: "document", SHEET_MIME: "spreadsheets", SLIDES_MIME: "presentation"}.get(self.mime)
        if kind == "spreadsheets":
            return f"https://docs.google.com/spreadsheets/d/{self.id}/edit"
        if kind:
            return f"https://docs.google.com/{kind}/d/{self.id}/edit"
        return f"https://drive.google.com/file/d/{self.id}/view"


class FileExistsOnDrive(DriveError):
    """A file with this name is already in the folder; nothing was uploaded."""

    def __init__(self, name: str, folder_id: str, existing: list[DriveFile], local_md5: str) -> None:
        self.name = name
        self.folder_id = folder_id
        self.existing = existing
        self.local_md5 = local_md5
        lines = [f"{name!r} is already in Drive folder {folder_id}. Nothing was uploaded."]
        for f in existing:
            if f.md5 is None:
                verdict = "a Google-native file, so its content cannot be compared with your local file"
            else:
                verdict = (
                    "the SAME content as your local file" if f.md5 == local_md5 else "DIFFERENT from your local file"
                )
            size = f"{f.size:,} bytes" if f.size is not None else "size unknown"
            lines.append(f"  {f.url}  {size}, modified {f.modified or 'unknown'}: {verdict}")
        lines.append(
            "To proceed, choose one: on_exists='update' (CLI --update) replaces the contents and keeps the same URL; "
            "on_exists='trash' (CLI --trash) trashes the old file and uploads a new one with a new URL. "
            "Or upload under a different name."
        )
        super().__init__("\n".join(lines))


@cache
def service() -> Any:
    """Drive v3 service using the cached Google login (see :func:`lib.data.gsheets.get_user_credentials`)."""
    from googleapiclient.discovery import build

    from lib.data import gsheets

    return build("drive", "v3", credentials=gsheets.get_user_credentials(SCOPES), cache_discovery=False)


def _q(value: str) -> str:
    """Escape a value for a Drive query string."""
    return value.replace("\\", "\\\\").replace("'", "\\'")


def file_id_from(ref: str) -> str:
    """The file ID from any Drive, Docs or Sheets URL (``/d/<id>/``, ``?id=<id>``), or ``ref`` when it is already an ID."""
    match = re.search(r"/d/([A-Za-z0-9_-]+)", ref) or re.search(r"[?&]id=([A-Za-z0-9_-]+)", ref)
    return match.group(1) if match else ref.strip()


def folder_id_from(folder: str) -> str:
    """The folder ID from a ``drive.google.com/.../folders/<id>`` URL, or ``folder`` itself when it is already an ID."""
    match = re.search(r"/folders/([A-Za-z0-9_-]+)", folder)
    return match.group(1) if match else folder.strip()


def file_md5(path: str | Path) -> str:
    digest = hashlib.md5()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _as_file(raw: dict[str, Any]) -> DriveFile:
    size = raw.get("size")
    return DriveFile(
        id=raw["id"],
        name=raw.get("name", ""),
        md5=raw.get("md5Checksum"),
        size=int(size) if size is not None else None,
        modified=raw.get("modifiedTime"),
        mime=raw.get("mimeType", ""),
    )


def list_folder(folder: str, name: str | None = None) -> list[DriveFile]:
    """Files directly in ``folder`` (ID or URL), oldest first; only those called ``name`` when given."""
    folder_id = folder_id_from(folder)
    query = f"'{_q(folder_id)}' in parents and trashed = false"
    if name is not None:
        query += f" and name = '{_q(name)}'"
    found: list[DriveFile] = []
    page_token: str | None = None
    while True:
        kwargs: dict[str, Any] = {
            "q": query,
            "fields": f"nextPageToken, files({_FILE_FIELDS})",
            "orderBy": "createdTime",
            "pageSize": 100,
            **_LIST_ARGS,
        }
        if page_token:
            kwargs["pageToken"] = page_token
        listed = service().files().list(**kwargs).execute()
        found.extend(_as_file(f) for f in listed.get("files", []))
        page_token = listed.get("nextPageToken")
        if not page_token:
            return found


def get_file(file_id: str) -> DriveFile | None:
    """The file with this ID, or ``None`` when it is in the trash."""
    raw = service().files().get(fileId=file_id, fields=f"{_FILE_FIELDS}, trashed", supportsAllDrives=True).execute()
    return None if raw.get("trashed") else _as_file(raw)


def get_metadata(ref: str) -> DriveFile:
    """Metadata for a file ID or URL, trashed or not (unlike :func:`get_file`)."""
    raw = service().files().get(fileId=file_id_from(ref), fields=_FILE_FIELDS, supportsAllDrives=True).execute()
    return _as_file(raw)


def find_by_property(key: str, value: str) -> DriveFile | None:
    """The first untrashed file anywhere on Drive whose ``appProperties[key] == value``."""
    query = f"appProperties has {{ key='{_q(key)}' and value='{_q(value)}' }} and trashed = false"
    listed = (
        service()
        .files()
        .list(q=query, fields=f"files({_FILE_FIELDS})", pageSize=10, corpora="allDrives", **_LIST_ARGS)
        .execute()
    )
    files = listed.get("files", [])
    return _as_file(files[0]) if files else None


def ensure_folder(name: str, parent: str) -> str:
    """ID of the folder ``name`` under ``parent`` (ID or URL), created when missing."""
    parent_id = folder_id_from(parent)
    query = f"name = '{_q(name)}' and '{_q(parent_id)}' in parents and mimeType = '{FOLDER_MIME}' and trashed = false"
    listed = service().files().list(q=query, fields="files(id)", pageSize=10, **_LIST_ARGS).execute()
    if listed.get("files"):
        return listed["files"][0]["id"]
    body = {"name": name, "mimeType": FOLDER_MIME, "parents": [parent_id]}
    return service().files().create(body=body, fields="id", supportsAllDrives=True).execute()["id"]


def is_public(file_id: str) -> bool:
    perms = (
        service().permissions().list(fileId=file_id, fields="permissions(type, role)", supportsAllDrives=True).execute()
    )
    return any(p.get("type") == "anyone" for p in perms.get("permissions", []))


def share_anyone(file_id: str) -> None:
    """Anyone with the link can view (the file is not listed in search)."""
    body = {"type": "anyone", "role": "reader", "allowFileDiscovery": False}
    service().permissions().create(fileId=file_id, body=body, supportsAllDrives=True).execute()


def trash_file(file_id: str) -> None:
    """Move a file to the Drive trash (it can be restored from there for 30 days)."""
    service().files().update(fileId=file_id, body={"trashed": True}, supportsAllDrives=True).execute()


def upload_file(
    path: str | Path,
    folder: str,
    *,
    name: str | None = None,
    on_exists: OnExists = "fail",
    share: bool = False,
    app_properties: dict[str, str] | None = None,
    mime_type: str | None = None,
    convert_to: ConvertTo | None = None,
) -> DriveFile:
    """Upload ``path`` to ``folder`` (unchanged unless ``convert_to`` is set), verify it, and return the file.

    Args:
        path: Local file.
        folder: Drive folder ID or ``drive.google.com/.../folders/<id>`` URL.
        name: Name on Drive; defaults to the local file name (its stem when converting).
        on_exists: What to do when a file of that name is already in the folder. ``"fail"`` (the default) raises
            :class:`FileExistsOnDrive` and uploads nothing. ``"update"`` replaces the contents and keeps the file
            ID, so existing links keep working (it refuses when two files share the name). ``"trash"`` trashes the
            old file(s) and uploads a new one with a new link.
        share: Make the file viewable by anyone with the link. Files are private otherwise.
        app_properties: Key-value tags stored on the file, searchable with :func:`find_by_property`.
        mime_type: Overrides the type guessed from the file extension.
        convert_to: ``"doc"`` turns a ``.docx`` (or ``.html``) into a native Google Doc; ``"sheet"`` turns an ``.xlsx``
            or ``.csv`` into a native Google Sheet. Conversion is never automatic. Native files have no md5, so the
            check is that Drive returned a file of the requested type. ``on_exists="update"`` on an existing Doc
            replaces its contents and keeps the URL (comments and manual edits in it are lost).

    Raises:
        FileExistsOnDrive: ``on_exists="fail"`` and the name is taken (nothing was uploaded).
        DriveError: The name is taken twice and ``on_exists="update"``, Drive's md5 differs from the local file's, or a
            converted file did not come back as the requested type.
        lib.data.gsheets.GoogleLoginRequired: No cached login; run ``just google-login``.
    """
    from googleapiclient.http import MediaFileUpload

    local = Path(path)
    if not local.is_file():
        raise FileNotFoundError(local)
    folder_id = folder_id_from(folder)
    file_name = name or (local.stem if convert_to else local.name)
    local_md5 = file_md5(local)
    existing = list_folder(folder_id, file_name)
    if existing and on_exists == "fail":
        raise FileExistsOnDrive(file_name, folder_id, existing, local_md5)
    if len(existing) > 1 and on_exists == "update":
        raise DriveError(
            f"{len(existing)} files named {file_name!r} are in folder {folder_id}; cannot tell which to update. "
            "Use on_exists='trash' to replace them all."
        )

    mime = mime_type or mimetypes.guess_type(local.name)[0] or "application/octet-stream"
    media = MediaFileUpload(str(local), mimetype=mime, resumable=True)
    files = service().files()
    if existing and on_exists == "update":
        body: dict[str, Any] = {"appProperties": app_properties} if app_properties else {}
        raw = files.update(
            fileId=existing[0].id, body=body, media_body=media, fields=_FILE_FIELDS, supportsAllDrives=True
        ).execute()
    else:
        for old in existing:  # only reached with on_exists="trash"
            files.update(fileId=old.id, body={"trashed": True}, supportsAllDrives=True).execute()
        body = {"name": file_name, "parents": [folder_id]}
        if convert_to:
            body["mimeType"] = _NATIVE_MIME[convert_to]
        if app_properties:
            body["appProperties"] = app_properties
        raw = files.create(body=body, media_body=media, fields=_FILE_FIELDS, supportsAllDrives=True).execute()

    result = _as_file({**raw, "name": raw.get("name", file_name)})
    if convert_to:
        if result.mime != _NATIVE_MIME[convert_to]:
            raise DriveError(
                f"Drive did not convert {file_name!r} to a Google {convert_to} (it came back as {result.mime or 'unknown'}); "
                f"the upload is at {result.url} and should not be used."
            )
    elif result.md5 != local_md5:
        raise DriveError(
            f"Drive's md5 for {file_name!r} ({result.md5}) differs from the local file's ({local_md5}); "
            f"the upload is at {result.url} and should not be used."
        )
    if share and not is_public(result.id):
        share_anyone(result.id)
    return result


def fetch(ref: str, *, format: str | None = None) -> bytes:
    """The content of a Drive file (ID or URL) as bytes.

    An ordinary file is downloaded exactly as stored. A Google-native file has no bytes, so it is exported:
    ``format`` picks the type (Docs: ``md`` default, ``txt``, ``html``, ``docx``, ``pdf``; Sheets: ``xlsx`` default,
    ``csv``, ``pdf``; Slides: ``pdf`` default, ``pptx``, ``txt``). Google caps exports at about 10 MB.
    """
    meta = get_metadata(ref)
    if not meta.is_native:
        if format is not None:
            raise DriveError(
                f"{meta.name!r} is an ordinary file, so it is downloaded as stored; drop format={format!r}."
            )
        return service().files().get_media(fileId=meta.id, supportsAllDrives=True).execute()
    formats = EXPORT_FORMATS[meta.mime]
    key = format or DEFAULT_EXPORT[meta.mime]
    if key not in formats:
        raise DriveError(f"{meta.name!r} can be exported as {sorted(formats)}, not {key!r}.")
    return service().files().export(fileId=meta.id, mimeType=formats[key]).execute()


def read_text(ref: str) -> str:
    """The text of a Google Doc (as Markdown), a Google Sheet (as CSV), or an ordinary text file."""
    meta = get_metadata(ref)
    if meta.mime == SHEET_MIME:
        return fetch(ref, format="csv").decode("utf-8")
    if meta.is_native:
        return fetch(ref, format="md" if meta.mime == DOC_MIME else "txt").decode("utf-8")
    if meta.mime.startswith("text/") or meta.mime in ("application/json", "application/xml"):
        return fetch(ref).decode("utf-8")
    raise DriveError(f"{meta.name!r} is a binary file ({meta.mime}); use download() to save it instead.")


def download(ref: str, path: str | Path, *, format: str | None = None) -> Path:
    """Save a Drive file (ID or URL) to ``path`` (see :func:`fetch` for ``format``); creates parent folders."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(fetch(ref, format=format))
    return out


def read_sheet(ref: str, tab: str | None = None, *, formulas: bool = False) -> pl.DataFrame:
    """A Google Sheet tab (first tab by default) as a polars DataFrame; the first row is the header.

    ``formulas=True`` returns formula text (``=A1+B1``) instead of computed values. An ``.xlsx`` or ``.csv`` stored on
    Drive as an ordinary file is downloaded and read the same way (``formulas`` then does not apply).
    """
    import io

    import polars as pl

    meta = get_metadata(ref)
    if meta.mime == SHEET_MIME:
        from gspread.utils import ValueRenderOption

        from lib.data import gsheets

        book = gsheets.open_sheet_by_id(meta.id)
        sheet = book.worksheet(tab) if tab else book.sheet1
        render = ValueRenderOption.formula if formulas else ValueRenderOption.unformatted
        rows = sheet.get_all_values(value_render_option=render)
        if not rows:
            return pl.DataFrame()
        header = [str(h) if str(h) else f"column_{i + 1}" for i, h in enumerate(rows[0])]
        columns = []
        for i, name in enumerate(header):
            values = [(r[i] if i < len(r) and r[i] != "" else None) for r in rows[1:]]
            try:
                columns.append(pl.Series(name, values))
            except (TypeError, pl.exceptions.PolarsError):
                columns.append(pl.Series(name, [None if v is None else str(v) for v in values]))
        return pl.DataFrame(columns)
    if meta.mime == XLSX_MIME or meta.name.lower().endswith(".xlsx"):
        return pl.read_excel(io.BytesIO(fetch(ref)), sheet_name=tab) if tab else pl.read_excel(io.BytesIO(fetch(ref)))
    if meta.mime == "text/csv" or meta.name.lower().endswith(".csv"):
        return pl.read_csv(io.BytesIO(fetch(ref)))
    raise DriveError(f"{meta.name!r} ({meta.mime}) is not a Sheet, .xlsx or .csv.")


def create_doc(
    path_markdown: str | Path,
    folder: str,
    *,
    name: str | None = None,
    reference_doc: str | Path | None = None,
    on_exists: OnExists = "fail",
    share: bool = False,
    house_style: bool = True,
) -> DriveFile:
    """Write a new native Google Doc from a Markdown file: pandoc (bundled with Quarto) makes a ``.docx``, which
    Drive converts. Headings, lists, tables, footnotes and links carry over. ``name`` defaults to the file stem.

    With ``house_style`` (the default) the Doc is in Switchbox house style: pandoc uses the house reference doc and
    filter (``lib/just/templates/switchbox_doc.*``), then :func:`lib.data.house_style.apply_house_style` sets the
    template's named styles and formats tables, captions, Source lines, links and footnote numbers. The house footer
    shows the document's title: its YAML ``title:``, else its first ``#`` heading, else ``name``. ``reference_doc``
    replaces the house reference doc (the Google-side formatting still runs unless ``house_style=False``). Column
    widths follow pandoc's rule: in a table with a line over 72 characters, the dashes under each header set its
    relative width. The existing-file rules are those of :func:`upload_file`.
    """
    from lib.data import house_style as hs

    source = Path(path_markdown)
    if not source.is_file():
        raise FileNotFoundError(source)
    if house_style and reference_doc is None:
        reference_doc = hs.REFERENCE_DOCX
    with tempfile.TemporaryDirectory() as tmp:
        docx = Path(tmp) / f"{source.stem}.docx"
        # Images are resolved relative to the Markdown file, not the working directory, so a memo's
        # `![...](<memo>/fig-1.png)` embeds wherever `just drive-create-doc` is run from.
        resource_path = os.pathsep.join([str(source.resolve().parent), "."])
        cmd = ["quarto", "pandoc", "-f", "markdown", "-t", "docx", "--resource-path", resource_path, "-o", str(docx)]
        cmd.append(str(source))
        if reference_doc:
            cmd[-1:-1] = ["--reference-doc", str(reference_doc)]
        if house_style:
            cmd[-1:-1] = ["--lua-filter", str(hs.LUA_FILTER)]
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
        except FileNotFoundError as exc:
            raise DriveError("create_doc needs Quarto (it bundles pandoc); `quarto` was not found on PATH.") from exc
        except subprocess.CalledProcessError as exc:
            raise DriveError(f"pandoc could not convert {source}: {exc.stderr.strip()}") from exc
        if house_style:
            hs.plain_tables_for_google(docx)
            hs.color_list_markers(docx)
            title = hs.markdown_title(source.read_text(encoding="utf-8")) or name or source.stem
            hs.fill_footer_title(docx, title)
        doc = upload_file(docx, folder, name=name or source.stem, on_exists=on_exists, share=share, convert_to="doc")
    if house_style:
        hs.apply_house_style(doc.id)
    return doc


def whoami(folder: str) -> dict[str, Any]:
    """The name of ``folder`` and whether it is on a shared drive (for the sources doctor)."""
    f = (
        service()
        .files()
        .get(fileId=folder_id_from(folder), fields="id, name, mimeType, driveId", supportsAllDrives=True)
        .execute()
    )
    return {"folder": f.get("name"), "id": f.get("id"), "shared_drive": bool(f.get("driveId"))}


def _plan(path: Path, folder: str, name: str | None, convert_to: ConvertTo | None = None) -> dict[str, Any]:
    """What an upload of ``path`` would do, without doing it."""
    file_name = name or (path.stem if convert_to else path.name)
    existing = list_folder(folder, file_name)
    local_md5 = file_md5(path)
    if not existing:
        action = "upload (new file)"
    elif all(f.md5 is not None and f.md5 == local_md5 for f in existing):
        action = "already there, identical"
    else:
        action = "already there, DIFFERENT (needs --update or --trash)"
    return {"file": str(path), "name": file_name, "action": action, "existing": [asdict(f) for f in existing]}


def _cli_upload(args: argparse.Namespace) -> int:
    on_exists: OnExists = "update" if args.update else "trash" if args.trash else "fail"
    results: list[dict[str, Any]] = []
    failed = False
    for path in args.path_files:
        if args.dry_run:
            results.append(_plan(path, args.folder, args.name, args.convert))
            continue
        try:
            uploaded = upload_file(
                path, args.folder, name=args.name, on_exists=on_exists, share=args.share, convert_to=args.convert
            )
            results.append({"file": str(path), "status": "uploaded", "url": uploaded.url, **asdict(uploaded)})
        except (DriveError, FileNotFoundError) as exc:
            failed = True
            results.append({"file": str(path), "status": "failed", "error": str(exc)})
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            if "action" in r:
                print(f"DRY RUN  {r['name']}: {r['action']}")
            elif r["status"] == "uploaded":
                detail = f"{r['size']:,} bytes, md5 verified" if r.get("md5") else "converted"
                print(f"OK  {r['name']}  {r['url']}  ({detail})")
            else:
                print(f"FAILED  {r['file']}\n{r['error']}", file=sys.stderr)
    return 1 if failed else 0


def _cli_ls(args: argparse.Namespace) -> int:
    files = list_folder(args.folder)
    if args.json:
        print(json.dumps([{**asdict(f), "url": f.url} for f in files], indent=2))
    else:
        for f in files:
            kind = f.mime.rsplit(".", 1)[-1] if f.is_native else "file"
            print(f"{f.id}  {kind:<12}  {f.size if f.size is not None else '-':>10}  {f.modified or ''}  {f.name}")
    return 0


def _cli_get(args: argparse.Namespace) -> int:
    if args.out:
        print(download(args.ref, args.out, format=args.format))
        return 0
    meta = get_metadata(args.ref)
    if meta.is_native:
        format = args.format or ("csv" if meta.mime == SHEET_MIME else "md" if meta.mime == DOC_MIME else "txt")
        printable = format in ("md", "txt", "html", "csv")
    else:
        format = None
        printable = meta.mime.startswith("text/") or meta.mime == "application/json"
    if not printable:
        print(f"{meta.name!r} as {format or meta.mime} is binary: pass --out PATH to save it.", file=sys.stderr)
        return 1
    sys.stdout.write(fetch(args.ref, format=format).decode("utf-8"))
    return 0


def _cli_sheet(args: argparse.Namespace) -> int:
    frame = read_sheet(args.ref, args.tab, formulas=args.formulas)
    sys.stdout.write(frame.write_csv())
    return 0


def _cli_create_doc(args: argparse.Namespace) -> int:
    on_exists: OnExists = "update" if args.update else "trash" if args.trash else "fail"
    try:
        doc = create_doc(
            args.path_markdown,
            args.folder,
            name=args.name,
            reference_doc=args.reference_doc,
            on_exists=on_exists,
            share=args.share,
            house_style=not args.no_house_style,
        )
    except DriveError as exc:
        print(f"FAILED  {args.path_markdown}\n{exc}", file=sys.stderr)
        return 1
    print(f"OK  {doc.name}  {doc.url}  (new Google Doc)")
    return 0


def _cli_whoami(args: argparse.Namespace) -> int:
    print(json.dumps(whoami(args.folder), indent=2))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Upload files to Google Drive (private, md5-verified, never overwrites unless told)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    up = sub.add_parser("upload", help="upload files to a folder; refuses if a file of that name is already there")
    up.add_argument("folder", help="Drive folder ID or URL")
    up.add_argument("path_files", nargs="+", type=Path, help="local files")
    mode = up.add_mutually_exclusive_group()
    mode.add_argument("--update", action="store_true", help="replace the contents of the existing file; same URL")
    mode.add_argument("--trash", action="store_true", help="trash the existing file and upload a new one; new URL")
    up.add_argument("--share", action="store_true", help="anyone with the link can view (default: private)")
    up.add_argument("--name", help="name on Drive (only with a single file; default: local file name)")
    up.add_argument(
        "--convert",
        choices=["doc", "sheet"],
        help="convert a .docx/.html to a Google Doc, or an .xlsx/.csv to a Google Sheet",
    )
    up.add_argument("--dry-run", action="store_true", help="show what would happen and upload nothing")
    up.add_argument("--json", action="store_true", help="machine-readable output")
    up.set_defaults(func=_cli_upload)

    get = sub.add_parser(
        "get", help="print a Doc (as Markdown), Sheet (as CSV) or text file; or save any file with --out"
    )
    get.add_argument("ref", help="Drive file ID or URL (drive, docs or sheets)")
    get.add_argument(
        "--format", help="export format for Google-native files (md, txt, html, docx, pdf, xlsx, csv, pptx)"
    )
    get.add_argument("--out", type=Path, help="save to this path instead of printing")
    get.set_defaults(func=_cli_get)

    sheet = sub.add_parser("sheet", help="print one tab of a Google Sheet (or a Drive .xlsx/.csv) as CSV")
    sheet.add_argument("ref", help="Drive file ID or URL")
    sheet.add_argument("--tab", help="tab name (default: first tab)")
    sheet.add_argument("--formulas", action="store_true", help="show formulas instead of computed values")
    sheet.set_defaults(func=_cli_sheet)

    doc = sub.add_parser("create-doc", help="write a new Google Doc from a Markdown file")
    doc.add_argument("folder", help="Drive folder ID or URL")
    doc.add_argument("path_markdown", type=Path)
    doc.add_argument("--name", help="Doc title (default: the file stem)")
    doc.add_argument("--reference-doc", type=Path, help="a .docx whose styles pandoc applies (default: house style)")
    doc.add_argument(
        "--no-house-style", action="store_true", help="skip Switchbox house style (fonts, tables, captions, links)"
    )
    doc_mode = doc.add_mutually_exclusive_group()
    doc_mode.add_argument("--update", action="store_true", help="replace the contents of the existing Doc; same URL")
    doc_mode.add_argument("--trash", action="store_true", help="trash the existing Doc and create a new one; new URL")
    doc.add_argument("--share", action="store_true", help="anyone with the link can view (default: private)")
    doc.set_defaults(func=_cli_create_doc)

    ls = sub.add_parser("ls", help="list the files in a folder")
    ls.add_argument("folder", help="Drive folder ID or URL")
    ls.add_argument("--json", action="store_true")
    ls.set_defaults(func=_cli_ls)

    who = sub.add_parser("whoami", help="check the login can see a folder")
    who.add_argument("folder", help="Drive folder ID or URL")
    who.set_defaults(func=_cli_whoami)

    args = parser.parse_args(argv)
    if args.command == "upload" and args.name and len(args.path_files) != 1:
        parser.error("--name only works with a single file")
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
