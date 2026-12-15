"""Move PDFs that ingest put on Google Drive onto DocumentCloud (``just sources-rehost-pdfs``).

For a few weeks DocumentCloud's Cloudflare blocked our servers, so ingest hosted PDFs on Drive and pointed their
short links (``https://pub.switch.box/<key>``) at Drive. DocumentCloud works again (``metadata.PDF_HOST``), so
those PDFs should move. Workbooks stay on Drive: that is where ingest puts them on purpose.

**Selecting.** A candidate is a short link in ``links.json`` that forwards to Drive, whose Zotero item (found by
its pinned citation key) stores a PDF and has no DOI. Links to workbooks, PDFs with a DOI (ingest keeps those off
DocumentCloud), items with no stored file, other file types, and keys with no Zotero item are counted and left
alone.

**Moving.** Each candidate is run through the same ingest steps a new PDF goes through, on the existing item:
Wayback snapshot of the original URL (the "Downloaded from" link attachment), upload to DocumentCloud with the
provenance fields (``Ingest.documentcloud_start``), wait until public (``Ingest.documentcloud_ready``, which also
attaches the DocumentCloud link), and repoint the short link (``Ingest.short_link``). Then the extract's
``public_url`` front matter is updated. Nothing on Drive is touched: the Drive copy, its Zotero attachment and
``Google Drive ID`` stay, so old links keep working.

**Resuming.** There is no state file; the systems are the state (as in ingest). A document already tagged with
the key in DocumentCloud, or recorded in Extra, is not uploaded again; a link already pointing at DocumentCloud
is no longer a candidate. A failure on one document is reported and the batch continues. Uploads start for a
whole batch (with a pause between them) before any is waited on, and the batch's short-link changes are
published in one commit and push.
"""

from __future__ import annotations

import json
import time
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from lib.data import gdrive
from lib.sources import documentcloud, env, extra, frontmatter, labels, metadata, shortlinks, zotero
from lib.sources.ingest import ALREADY, DONE, PENDING, Ingest

DRIVE_HOSTS = ("drive.google.com", "docs.google.com")
DEFAULT_BATCH_SIZE = 25  # MuckRock: batches of 25 are supported
DEFAULT_PAUSE_SECONDS = 5.0  # between upload starts

# What a Drive-hosted source turns out to be.
PDF, WORKBOOK, OTHER_FILE, NO_FILE, NO_ITEM = "pdf", "workbook", "other file", "no stored file", "no Zotero item"
# Ingest never puts a PDF with a DOI on DocumentCloud (mostly journal articles: copyrighted, and not the primary
# sources DocumentCloud is for), so the move doesn't either.
HAS_DOI = "has a DOI"
# DocumentCloud takes PDFs up to 500 MB (MuckRock release notes, Nov 2020:
# https://www.muckrock.com/news/archives/2020/nov/10/release-notes-beta-document-types/). Bigger ones stay on Drive.
TOO_LARGE = "too large for DocumentCloud"
MAX_PDF_BYTES = 500_000_000
WORKBOOK_SUFFIXES = (".xlsx", ".xlsm", ".xls", ".csv")


def is_drive_url(url: str | None) -> bool:
    host = (urlsplit(url or "").hostname or "").lower()
    return host in DRIVE_HOSTS


def is_documentcloud_url(url: str | None) -> bool:
    host = (urlsplit(url or "").hostname or "").lower()
    return host == "documentcloud.org" or host.endswith(".documentcloud.org")


@dataclass
class Candidate:
    """A Drive-hosted PDF to move."""

    citekey: str
    item_key: str
    title: str
    filename: str
    drive_url: str
    source_url: str | None  # the "Downloaded from" link attachment
    wayback_url: str | None
    documentcloud_id: str | None  # already in Extra: an earlier run uploaded it but did not finish
    item_type: str
    creators: list[dict[str, Any]]
    projects: list[str]
    size: int | None = None  # bytes of the Drive copy, when known

    @property
    def resume(self) -> bool:
        return self.documentcloud_id is not None


@dataclass
class Selection:
    candidates: list[Candidate] = field(default_factory=list)
    others: dict[str, list[str]] = field(default_factory=lambda: defaultdict(list))  # kind -> citekeys
    drive_links: int = 0
    on_documentcloud: int = 0  # short links already pointing at DocumentCloud (not counted as Drive)
    stale: dict[str, tuple[str, str]] = field(default_factory=dict)  # citekey -> (item key, deleted DocumentCloud ID)
    cleared: list[str] = field(default_factory=list)  # citekeys whose stale ID was removed from Extra

    def counts(self) -> Counter[str]:
        c: Counter[str] = Counter({PDF: len(self.candidates)})
        for kind, keys in self.others.items():
            c[kind] = len(keys)
        return c


def _stored_files(kids: list[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """The item's stored files, apart from a web page snapshot (``download_attachment`` ranks those last)."""
    return [
        k["data"]
        for k in kids
        if k["data"].get("linkMode") in zotero.STORED_LINK_MODES
        and not k["data"].get("deleted")
        and k["data"].get("contentType") != "text/html"
    ]


def classify(stored: list[Mapping[str, Any]]) -> tuple[str, str]:
    """``(kind, filename)`` of what ``Zotero.download_attachment`` would fetch for an item's stored files.

    A PDF only counts when every stored file is a PDF, so a PDF beside a workbook is left for a person
    (``other file``) rather than guessing which one the public copy should be.
    """
    if not stored:
        return NO_FILE, ""
    names = [(s.get("filename") or "").lower() for s in stored]
    types = [s.get("contentType") or "" for s in stored]
    is_pdf = [t == "application/pdf" or n.endswith(".pdf") for t, n in zip(types, names, strict=True)]
    name = stored[0].get("filename") or ""
    if all(is_pdf):
        return PDF, name
    if not any(is_pdf) and all(n.endswith(WORKBOOK_SUFFIXES) for n in names):
        return WORKBOOK, name
    return OTHER_FILE, name


def _link_url(kids: list[Mapping[str, Any]], is_wanted: Callable[[str | None], bool]) -> str | None:
    """URL of the first link attachment whose title ``is_wanted`` (old and new wordings, see ``labels``)."""
    for k in kids:
        d = k["data"]
        if d.get("linkMode") == "linked_url" and is_wanted(d.get("title")) and not d.get("deleted") and d.get("url"):
            return str(d["url"])
    return None


def drive_size(file_id: str) -> int | None:
    """Bytes of a Drive file, or None when Drive can't say."""
    try:
        return gdrive.get_metadata(file_id).size
    except Exception:
        return None


def check_candidates(selection: Selection, size_of: Callable[[str], int | None] | None = None) -> None:
    """Move PDFs over DocumentCloud's limit out of the candidates, and note recorded IDs whose document is gone.

    A stale ID (the document was deleted, e.g. after failing to process) is not resumed: the candidate is treated as
    not yet uploaded. It is only noted here; ``clear_stale`` removes the Extra line.
    """
    size_of = size_of or drive_size
    keep = []
    for c in selection.candidates:
        if c.documentcloud_id and not documentcloud.exists(int(c.documentcloud_id)):
            selection.stale[c.citekey] = (c.item_key, c.documentcloud_id)
            c.documentcloud_id = None
        c.size = size_of(gdrive.file_id_from(c.drive_url))
        if c.size is not None and c.size > MAX_PDF_BYTES:
            selection.others[TOO_LARGE].append(c.citekey)
        else:
            keep.append(c)
    selection.candidates = keep


def clear_stale(selection: Selection, citekeys: list[str] | None = None) -> None:
    """Remove the ``DocumentCloud ID`` line from items whose recorded document no longer exists."""
    for citekey, (item_key, _doc_id) in sorted(selection.stale.items()):
        if citekeys and citekey not in citekeys:
            continue
        zotero.set_extra_fields(item_key, {zotero.DOCUMENTCLOUD_ID: None})
        selection.cleared.append(citekey)


def select(items: Sequence[Mapping[str, Any]], links: Mapping[str, str]) -> Selection:
    """Sort every Drive-hosted short link into a PDF to move or the reason it stays."""
    kids: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    pinned: dict[str, Mapping[str, Any]] = {}
    for it in items:
        data = it["data"]
        if parent := data.get("parentItem"):
            kids[parent].append(it)
        elif data["itemType"] not in zotero.NON_BIB_TYPES and not data.get("deleted"):
            try:
                key = extra.get(data.get("extra"), extra.CITATION_KEY)
            except extra.ExtraError:
                continue
            if key:
                pinned[key] = it
    names = {key: name for name, key in zotero.project_collections().items()}
    out = Selection()
    for citekey, target in sorted(links.items()):
        if is_documentcloud_url(target):
            out.on_documentcloud += 1
        if not is_drive_url(target):
            continue
        out.drive_links += 1
        item = pinned.get(citekey)
        if item is None:
            out.others[NO_ITEM].append(citekey)
            continue
        data = item["data"]
        kind, filename = classify(_stored_files(kids[item["key"]]))
        if kind == PDF and (data.get("DOI") or "").strip():
            kind = HAS_DOI
        if kind != PDF:
            out.others[kind].append(citekey)
            continue
        projects = [names[c] for c in data.get("collections") or [] if c in names]
        out.candidates.append(
            Candidate(
                citekey=citekey,
                item_key=item["key"],
                title=data.get("title", ""),
                filename=filename,
                drive_url=target,
                source_url=_link_url(kids[item["key"]], labels.is_original_link),
                wayback_url=extra.get(data.get("extra"), extra.WAYBACK_URL),
                documentcloud_id=extra.get(data.get("extra"), extra.DOCUMENTCLOUD_ID),
                item_type=data["itemType"],
                creators=list(data.get("creators") or []),
                projects=projects,
            )
        )
    out.candidates.sort(key=lambda c: (not c.resume, c.citekey))  # finish half-done documents first
    return out


def card_for(c: Candidate) -> metadata.SourceMetadata:
    """A details card rebuilt from the Zotero item, enough for the ingest steps that upload and link a PDF.

    Not validated (the item is already in the library; ingest validated its card then). ``Ingest`` reads the
    title, creators, first project, source and Wayback URLs and the citation key from it.
    """
    creators = [
        metadata.Creator.model_construct(
            name=cr.get("name"),
            first_name=cr.get("firstName"),
            last_name=cr.get("lastName"),
            creator_type=cr.get("creatorType", "author"),
        )
        for cr in c.creators
    ]
    return metadata.SourceMetadata.model_construct(
        citekey=c.citekey,
        item_type=c.item_type if c.item_type in metadata.ITEM_TYPES else "document",
        title=c.title,
        creators=creators,
        projects=c.projects,
        source_file=c.filename,
        source_url=c.source_url,
        wayback_url=c.wayback_url,
        doi=None,
        upload_documentcloud=True,
        workbook_in_repo=None,
        front_matter={},
    )


@dataclass
class Result:
    citekey: str
    ok: bool = False
    steps: dict[str, str] = field(default_factory=dict)
    documentcloud_id: int | None = None
    url: str | None = None
    notes: list[str] = field(default_factory=list)
    error: str | None = None
    queued: bool = False  # short-link change waiting for the batch's push

    def to_dict(self) -> dict[str, Any]:
        return {
            "citekey": self.citekey,
            "ok": self.ok,
            "steps": self.steps,
            "documentcloud_id": self.documentcloud_id,
            "url": self.url,
            "notes": self.notes,
            "error": self.error,
        }


def log_path() -> Path:
    return env.cache_dir() / "logs" / "rehost_pdfs.jsonl"


def _log(result: Result) -> None:
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {"at": datetime.now(UTC).isoformat(timespec="seconds"), **result.to_dict()}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def _update_extract(citekey: str, url: str, root: Path | None) -> str:
    """Point the extract's ``public_url`` at the DocumentCloud copy (the extract is a repo file: commit it)."""
    path = frontmatter.find_by_citekey(citekey, root)
    if path is None:
        return "no extract"
    return "public_url updated" if frontmatter.update(path, {"public_url": url}) else "public_url already set"


def move_batch(
    batch_candidates: list[Candidate],
    pause_seconds: float = DEFAULT_PAUSE_SECONDS,
    sources_root: Path | None = None,
    sleep: Callable[[float], None] = time.sleep,
    links: shortlinks.Batch | None = None,
) -> list[Result]:
    """Move one batch: start every upload, wait for each, then publish the batch's short links once."""
    batch = links or shortlinks.Batch()
    runs: list[tuple[Candidate, Ingest, Result]] = []
    for i, cand in enumerate(batch_candidates):
        result = Result(cand.citekey)
        ing = Ingest(card_for(cand), links=batch)
        ing.item_key = cand.item_key
        runs.append((cand, ing, result))
        try:
            try:
                result.steps["wayback"] = ing.wayback()[0]
            except Exception as e:  # the snapshot is a bonus (ingest treats a missed one the same way)
                result.steps["wayback"] = "failed"
                ing.report.notes.append(f"Wayback failed: {type(e).__name__}: {e}")
            status, detail = ing.documentcloud_start()
            result.steps["documentcloud_start"] = status
            if status not in (DONE, ALREADY):
                raise RuntimeError(f"not uploaded: {detail}")
        except Exception as e:
            result.error = f"{type(e).__name__}: {e}"
        if i < len(batch_candidates) - 1 and result.steps.get("documentcloud_start") == DONE:
            sleep(pause_seconds)
    for cand, ing, result in runs:
        result.notes = ing.report.notes
        if result.error:
            continue
        try:
            status, detail = ing.documentcloud_ready()
            result.steps["documentcloud"] = status
            result.url = ing.meta.documentcloud_url
            result.documentcloud_id = ing._dc_id
            assert result.url, detail
            status, _ = ing.short_link()
            result.steps["short_link"] = status
            result.queued = status == PENDING
            result.steps["extract"] = _update_extract(cand.citekey, result.url, sources_root)
        except Exception as e:
            result.error = f"{type(e).__name__}: {e}"
    if any(r.queued for _, _, r in runs):
        moved = sum(r.queued for _, _, r in runs)
        batch.message = f"Repoint {moved} PDF short link{'s' if moved != 1 else ''} from Drive to DocumentCloud"
        try:
            batch.publish()
        except Exception as e:
            for _, _, r in runs:
                if r.queued:
                    r.error = f"short links not published: {type(e).__name__}: {e}"
    for _, _, result in runs:
        result.ok = result.error is None and result.steps.get("short_link") in (ALREADY, PENDING)
        _log(result)
    return [r for _, _, r in runs]


def report(selection: Selection, show_all: bool = True) -> str:
    """The dry-run listing: counts, then one line per PDF to move."""
    n = len(selection.candidates)
    lines = [
        f"{selection.drive_links} short links point to Drive; {selection.on_documentcloud} already point to DocumentCloud",
        f"  PDFs to move to DocumentCloud: {n}"
        f" ({sum(c.resume for c in selection.candidates)} already uploaded, link not yet moved;"
        f" {sum(bool(c.source_url) for c in selection.candidates)} have an original source URL for Wayback)",
    ]
    for kind in (WORKBOOK, HAS_DOI, TOO_LARGE, OTHER_FILE, NO_FILE, NO_ITEM):
        keys = selection.others.get(kind, [])
        stays = kind in (WORKBOOK, HAS_DOI, TOO_LARGE)
        lines.append(f"  {kind}: {len(keys)}" + ("  (stays on Drive)" if stays else "  (left alone)"))
    for citekey, (_, doc_id) in sorted(selection.stale.items()):
        done = "cleared" if citekey in selection.cleared else "would be cleared with --apply"
        lines.append(f"  stale DocumentCloud ID {doc_id} (document deleted) on {citekey}: {done}")
    for kind in (HAS_DOI, TOO_LARGE, OTHER_FILE, NO_FILE, NO_ITEM):
        for key in selection.others.get(kind, []):
            lines.append(f"    {kind}: {key}")
    if show_all and n:
        lines.append("PDFs to move:")
        for c in selection.candidates:
            flags = ("resume " if c.resume else "") + ("source-url" if c.source_url else "no-source-url")
            lines.append(f"  {c.citekey}  [{flags}]  {c.filename}")
    return "\n".join(lines)


def run(
    apply: bool = False,
    limit: int | None = None,
    batch_size: int = DEFAULT_BATCH_SIZE,
    pause_seconds: float = DEFAULT_PAUSE_SECONDS,
    citekeys: list[str] | None = None,
    sleep: Callable[[float], None] = time.sleep,
    emit: Callable[[str], None] = print,
    size_of: Callable[[str], int | None] | None = None,
) -> tuple[Selection, list[Result]]:
    """Select the PDFs to move and, with ``apply``, move up to ``limit`` of them in batches. Dry run by default."""
    items = zotero.all_items(refresh=True)
    repo = shortlinks.ensure_clone()
    selection = select(items, shortlinks.load_links(repo))
    if citekeys:  # only look up Drive and DocumentCloud for the keys asked for
        selection.candidates = [c for c in selection.candidates if c.citekey in citekeys]
    check_candidates(selection, size_of=size_of)
    if apply:
        clear_stale(selection, citekeys)
    todo = [c for c in selection.candidates if not citekeys or c.citekey in citekeys]
    if limit is not None:
        todo = todo[:limit]
    if not apply:
        return selection, []
    results: list[Result] = []
    for start in range(0, len(todo), batch_size):
        chunk = todo[start : start + batch_size]
        emit(f"batch {start // batch_size + 1}: {len(chunk)} documents")
        for r in move_batch(chunk, pause_seconds=pause_seconds, sleep=sleep):
            results.append(r)
            emit(f"  {'ok     ' if r.ok else 'FAILED '}{r.citekey} {r.url or ''} {r.error or ''}".rstrip())
        if start + batch_size < len(todo):
            sleep(pause_seconds)
    return selection, results
