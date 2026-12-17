"""Record an original URL found after the fact (``just sources-set-original <citekey> <url>``).

For an item ingested without a source URL, this adds what ingest would have written had it known the URL:

1. the link attachment "Downloaded from <domain>" (refused when the item already has an original-source link,
   old or new title, with a different URL);
2. a Wayback snapshot of the URL through ingest's own code path (``Ingest._wayback_pdf``): the ``Wayback URL``
   Extra line and the "Backup copy (Internet Archive, <date>)" attachment. A failed capture is a note;
3. on the item's DocumentCloud copy, the ``source_url`` / ``wayback_url`` data keys, and the description in the new
   HTML form, but only when the current description is empty or one of the forms ``relabel`` recognizes.

Dry run by default; rerunning finds nothing to do. Applied changes are logged to
``~/.cache/switchbox_sources/logs/set_original.jsonl``.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from lib.sources import env, extra, labels, metadata, relabel, zotero
from lib.sources.ingest import DONE, Ingest


@dataclass
class Outcome:
    citekey: str
    url: str
    ok: bool = True
    actions: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "citekey": self.citekey,
            "url": self.url,
            "ok": self.ok,
            "actions": self.actions,
            "notes": self.notes,
            "error": self.error,
        }


def log_path() -> Path:
    return env.cache_dir() / "logs" / "set_original.jsonl"


def _log(o: Outcome) -> None:
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": datetime.now(UTC).isoformat(timespec="seconds"), **o.to_dict()}) + "\n")


def _links(item_key: str) -> list[dict[str, Any]]:
    return [
        c["data"]
        for c in zotero.children(item_key)
        if c["data"].get("linkMode") == "linked_url" and not c["data"].get("deleted")
    ]


def set_original(
    citekey: str,
    url: str,
    apply: bool = False,
    pause_seconds: float = relabel.DEFAULT_PAUSE_SECONDS,
    sleep: Callable[[float], None] = time.sleep,
    get_doc: Callable[[int], Any | None] | None = None,
) -> Outcome:
    out = Outcome(citekey, url)
    get_doc = get_doc or relabel.fetch_doc
    try:
        item_key = zotero.pinned_keys().get(citekey)
        if item_key is None:
            raise ValueError("no Zotero item with this citation key")
        data = zotero.get_item(item_key)["data"]
        links = _links(item_key)
        existing = [d["url"] for d in links if labels.is_original_link(d.get("title")) and d.get("url")]
        if existing and url not in existing:
            raise ValueError(f"item already has an original-source link ({existing[0]}); not replacing it")
        if not existing:
            out.actions.append(f"attach link {labels.original_title(url)!r}")
            if apply:
                zotero.attach_link(item_key, url, labels.original_title(url))

        wayback = extra.get(data.get("extra"), extra.WAYBACK_URL)
        if wayback:
            if not any(labels.is_backup_link(d.get("title")) and d.get("url") == wayback for d in links):
                out.actions.append(f"attach link {labels.backup_title(wayback)!r}")
                if apply:
                    zotero.attach_link(item_key, wayback, labels.backup_title(wayback))
        elif apply:
            card = metadata.SourceMetadata.model_construct(
                citekey=citekey, item_type="document", title=data.get("title", ""), source_url=url, wayback_url=None
            )
            ing = Ingest(card)
            ing.item_key = item_key
            status, detail = ing._wayback_pdf()
            out.notes += ing.report.notes
            if status == DONE:
                wayback = detail
                out.actions.append(f"Wayback snapshot {detail}")
        else:
            out.actions.append("try a Wayback snapshot")

        dc_id = extra.get(data.get("extra"), zotero.DOCUMENTCLOUD_ID)
        if dc_id:
            _document(out, int(dc_id), url, wayback, apply, pause_seconds, sleep, get_doc)
    except Exception as e:
        out.ok, out.error = False, f"{type(e).__name__}: {e}"
    if apply and (out.actions or out.error):
        _log(out)
    return out


def _document(
    out: Outcome,
    doc_id: int,
    url: str,
    wayback: str | None,
    apply: bool,
    pause_seconds: float,
    sleep: Callable[[float], None],
    get_doc: Callable[[int], Any | None],
) -> None:
    doc = get_doc(doc_id)
    if doc is None:
        out.notes.append(f"DocumentCloud document {doc_id} no longer exists")
        return
    keys = dict(getattr(doc, "data", None) or {})
    want = {"source_url": [url], **({"wayback_url": [wayback]} if wayback else {})}
    data_changed = any(keys.get(k) != v for k, v in want.items())
    old = getattr(doc, "description", None) or ""
    new = labels.description_html(url, wayback)
    recognized = not old or relabel.old_form_urls(old) is not None or old == new
    if not recognized:
        out.notes.append(f"document {doc_id} description left alone (not empty or an old form): {old[:100]!r}")
    desc_changed = recognized and old != new
    if not (data_changed or desc_changed):
        return
    if data_changed:
        out.actions.append(f"set document {doc_id} data keys {sorted(want)}")
    if desc_changed:
        out.actions.append(f"rewrite document {doc_id} description")
    if apply:
        if data_changed:
            doc.data = {**keys, **want}
        if desc_changed:
            doc.description = new
        doc.save()
        sleep(pause_seconds)


def report(outcomes: list[Outcome], apply: bool) -> str:
    lines = []
    for o in outcomes:
        head = "FAILED" if not o.ok else ("done" if apply else "would do") if o.actions else "nothing to do"
        lines.append(f"{o.citekey}  {o.url}\n  {head}" + (f": {o.error}" if o.error else ""))
        lines += [f"  - {a}" for a in o.actions] + [f"  note: {n}" for n in o.notes]
    return "\n".join(lines)
