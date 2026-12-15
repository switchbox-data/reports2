"""One-time relabel of provenance wording (``just sources-relabel-provenance``).

Ingest used to write the Zotero link titles "Original source" and "Wayback Machine capture" and a plain-text
DocumentCloud description (``Original: <url>\\nArchived: <url>``). ``lib.sources.labels`` has the reader-facing
wording that replaced them. This command brings existing sources up to date:

- Zotero link attachments titled exactly with an old title get the new title, computed from the attachment's URL.
- The description of a DocumentCloud document that is ours is rewritten, but only when it is exactly the old
  plain-text form (or the one-off HTML test form on document 28990621). Any other
  description is left alone and reported.

**Which documents.** The citekey to DocumentCloud URL entries of ``links.json`` in the ``pub`` clone (the same
source ``reports/documentcloud_links.json`` is copied from, read directly so that running this does not modify
a committed file). A document is "ours" when it carries our ``citekey`` data key for that citekey and was
uploaded by our login or organization. Listing the organization's documents through the API would also find
documents that no short link points to, but those are not sources in the library.

Dry run by default. DocumentCloud writes are paced (1 second apart). Each applied change is logged to
``~/.cache/switchbox_sources/logs/relabel_provenance.jsonl``. A second run finds nothing to do.
"""

from __future__ import annotations

import json
import re
import time
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from html import unescape
from pathlib import Path
from typing import Any

from lib.sources import documentcloud, env, labels, page_links, shortlinks, zotero

DEFAULT_PAUSE_SECONDS = 1.0
SAMPLES = 3

_OLD_TEXT = re.compile(r"Original: (\S+)(?:\nArchived: (\S+))?")
_TEST_HTML = re.compile(
    r'<p>Original: <a href="([^"]*)">[^<]*</a></p><p>Archived: <a href="([^"]*)">Wayback Machine, [^<]*</a></p>'
)
_DOC_ID = re.compile(r"/documents/(\d+)")


@dataclass
class TitleChange:
    attachment_key: str
    old: str
    new: str
    url: str


@dataclass
class DescriptionChange:
    doc_id: int
    old: str
    new: str


@dataclass
class Work:
    citekey: str
    item_key: str | None = None
    titles: list[TitleChange] = field(default_factory=list)
    description: DescriptionChange | None = None


@dataclass
class Plan:
    work: dict[str, Work] = field(default_factory=dict)
    skipped: list[tuple[str, int, str]] = field(default_factory=list)  # (citekey, doc id, description)
    not_ours: list[tuple[str, int]] = field(default_factory=list)

    def entry(self, citekey: str) -> Work:
        return self.work.setdefault(citekey, Work(citekey))

    @property
    def titles(self) -> list[tuple[str, TitleChange]]:
        return [(w.citekey, t) for w in self.work.values() for t in w.titles]

    @property
    def descriptions(self) -> list[tuple[str, DescriptionChange]]:
        return [(w.citekey, w.description) for w in self.work.values() if w.description]


def old_form_urls(description: str) -> tuple[str, str | None] | None:
    """``(source_url, wayback_url)`` when ``description`` is exactly one of the two forms we rewrite."""
    if m := _OLD_TEXT.fullmatch(description):
        return m.group(1), m.group(2)
    if m := _TEST_HTML.fullmatch(description):
        return unescape(m.group(1)), unescape(m.group(2))
    return None


def _first(doc: Any, key: str) -> str | None:
    value = (getattr(doc, "data", None) or {}).get(key) or []
    value = [value] if isinstance(value, str) else list(value)
    return value[0] if value else None


def _has_citekey(doc: Any, citekey: str) -> bool:
    value = (getattr(doc, "data", None) or {}).get("citekey") or []
    return citekey in ([value] if isinstance(value, str) else value)


def fetch_doc(doc_id: int) -> Any | None:
    """The DocumentCloud document, or None when it no longer exists."""
    try:
        return documentcloud.client().documents.get(doc_id)
    except Exception as e:
        if type(e).__name__ == "DoesNotExistError" or getattr(e, "status_code", None) == 404:
            return None
        raise


def fetch_docs(doc_ids: Sequence[int], chunk: int = 50) -> dict[int, Any]:
    """The documents that exist among ``doc_ids``, fetched ``chunk`` per API call (one call per document is slow)."""
    found: dict[int, Any] = {}
    ids = list(doc_ids)
    for i in range(0, len(ids), chunk):
        part = ids[i : i + chunk]
        for doc in documentcloud.client().documents.list(id__in=",".join(map(str, part)), per_page=chunk):
            found[int(doc.id)] = doc
    return found


def _owner(doc: Any) -> tuple[Any, Any]:
    """``(user, organization)`` ids that come with the document (``doc.user`` would fetch the user from the API)."""
    return (
        getattr(doc, "user_id", None) or getattr(doc, "user", None),
        getattr(doc, "organization_id", None) or getattr(doc, "organization", None),
    )


def our_owner(docs: Mapping[str, Any]) -> tuple[Any, Any]:
    """The ``(user, organization)`` that uploaded most of our documents: our login.

    Asking DocumentCloud who we are goes through its users and organizations endpoints, which Cloudflare
    rate-limits (HTTP 429) from our servers, so the uploader is read off the documents themselves. A document
    that carries our citekey but was uploaded by someone else is then reported as "not ours".
    """
    counts = Counter(_owner(d) for k, d in docs.items() if _has_citekey(d, k))
    return counts.most_common(1)[0][0] if counts else (None, None)


def _is_ours(doc: Any, citekey: str, owner: tuple[Any, Any]) -> bool:
    return _owner(doc) == owner and _has_citekey(doc, citekey)


def plan_titles(items: Sequence[Mapping[str, Any]], plan: Plan, citekeys: list[str] | None = None) -> None:
    """Link attachments with an old title, by item (found through the pinned citation key)."""
    from lib.sources import extra

    kids: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    parents: dict[str, str] = {}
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
                parents[it["key"]] = key
    for item_key, citekey in sorted(parents.items(), key=lambda kv: kv[1]):
        if citekeys and citekey not in citekeys:
            continue
        for k in kids[item_key]:
            d = k["data"]
            if d.get("linkMode") != "linked_url" or d.get("deleted") or not d.get("url"):
                continue
            title = d.get("title")
            if title == labels.LEGACY_ORIGINAL_TITLE:
                new = labels.original_title(d["url"])
            elif title == labels.LEGACY_WAYBACK_TITLE:
                new = labels.backup_title(d["url"])
            else:
                continue
            w = plan.entry(citekey)
            w.item_key = item_key
            w.titles.append(TitleChange(k["key"], title, new, d["url"]))


def plan_descriptions(
    links: Mapping[str, str],
    plan: Plan,
    citekeys: list[str] | None = None,
    get_doc: Callable[[int], Any | None] | None = None,
) -> tuple[Any, Any]:
    """Plan the description rewrites; returns the ``(user, organization)`` treated as ours."""
    wanted: dict[str, int] = {}
    for citekey, url in sorted(page_links.documentcloud_links(dict(links)).items()):
        if m := _DOC_ID.search(url):
            wanted[citekey] = int(m.group(1))
    if get_doc:
        found = {i: d for i in wanted.values() if (d := get_doc(i)) is not None}
    else:
        found = fetch_docs(list(wanted.values()))
    docs = {k: found[i] for k, i in wanted.items() if i in found}
    owner = our_owner(docs)  # from every document, so a --citekey run judges ownership the same way
    for citekey, doc in docs.items():
        if citekeys and citekey not in citekeys:
            continue
        doc_id = wanted[citekey]
        if not _is_ours(doc, citekey, owner):
            plan.not_ours.append((citekey, doc_id))
            continue
        old = getattr(doc, "description", None) or ""
        parsed = old_form_urls(old)
        if parsed is None:
            if old != labels.description_html(_first(doc, "source_url"), _first(doc, "wayback_url")):
                plan.skipped.append((citekey, doc_id, old))
            continue
        source_url = _first(doc, "source_url") or parsed[0]
        wayback_url = _first(doc, "wayback_url") or parsed[1]
        new = labels.description_html(source_url, wayback_url)
        if new != old:
            plan.entry(citekey).description = DescriptionChange(doc_id, old, new)
    return owner


def build_plan(
    citekeys: list[str] | None = None,
    get_doc: Callable[[int], Any | None] | None = None,
) -> Plan:
    plan = Plan()
    plan_titles(zotero.all_items(refresh=True), plan, citekeys)
    plan_descriptions(shortlinks.load_links(shortlinks.ensure_clone()), plan, citekeys, get_doc)
    return plan


def log_path() -> Path:
    return env.cache_dir() / "logs" / "relabel_provenance.jsonl"


def _log(row: dict[str, Any]) -> None:
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": datetime.now(UTC).isoformat(timespec="seconds"), **row}) + "\n")


def apply(
    plan: Plan,
    limit: int | None = None,
    pause_seconds: float = DEFAULT_PAUSE_SECONDS,
    sleep: Callable[[float], None] = time.sleep,
    get_doc: Callable[[int], Any | None] | None = None,
    emit: Callable[[str], None] = print,
) -> list[str]:
    """Write the planned changes for up to ``limit`` citation keys; return the failures."""
    failures: list[str] = []
    get_doc = get_doc or fetch_doc
    todo = sorted(plan.work.values(), key=lambda w: w.citekey)
    for w in todo[:limit]:
        for t in w.titles:
            try:
                zotero.set_title(t.attachment_key, t.new)
                _log(
                    {"citekey": w.citekey, "kind": "zotero_title", "key": t.attachment_key, "old": t.old, "new": t.new}
                )
                emit(f"  titled {w.citekey}: {t.old!r} -> {t.new!r}")
            except Exception as e:
                failures.append(f"{w.citekey} title {t.attachment_key}: {type(e).__name__}: {e}")
        if d := w.description:
            try:
                doc = get_doc(d.doc_id)
                if doc is None:
                    raise RuntimeError("document no longer exists")
                doc.description = d.new
                doc.save()
                _log({"citekey": w.citekey, "kind": "description", "doc_id": d.doc_id, "old": d.old, "new": d.new})
                emit(f"  described {w.citekey} (document {d.doc_id})")
            except Exception as e:
                failures.append(f"{w.citekey} document {d.doc_id}: {type(e).__name__}: {e}")
            sleep(pause_seconds)
    return failures


def report(plan: Plan, limit: int | None = None) -> str:
    titles, descriptions = plan.titles, plan.descriptions
    lines = [
        f"Zotero link titles to rename: {len(titles)}",
        f"DocumentCloud descriptions to rewrite: {len(descriptions)}",
        f"DocumentCloud descriptions skipped as non-matching (left untouched): {len(plan.skipped)}",
        f"DocumentCloud documents skipped as not ours: {len(plan.not_ours)}",
    ]
    if limit is not None:
        lines.append(f"(--limit {limit}: only the first {limit} citation keys with changes would be written)")
    if titles:
        lines.append("\nSample title renames:")
        for citekey, t in titles[:SAMPLES]:
            lines.append(f"  {citekey}\n    before: {t.old}\n    after:  {t.new}")
    if descriptions:
        lines.append("\nSample description rewrites:")
        for citekey, d in descriptions[:SAMPLES]:
            lines.append(f"  {citekey} (document {d.doc_id})\n    before: {d.old!r}\n    after:  {d.new!r}")
    if plan.skipped:
        lines.append("\nSkipped descriptions (not our old form):")
        for citekey, doc_id, old in plan.skipped[:10]:
            lines.append(f"  {citekey} (document {doc_id}): {old[:120]!r}")
        if len(plan.skipped) > 10:
            lines.append(f"  ... and {len(plan.skipped) - 10} more")
    if plan.not_ours:
        lines.append("\nNot ours: " + ", ".join(f"{k} ({i})" for k, i in plan.not_ours[:10]))
    return "\n".join(lines)
