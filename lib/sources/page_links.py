"""Which sources are on DocumentCloud: the snapshot ``sources-highlight`` and ``sources-cite`` read.

A page link ``https://pub.switch.box/<citekey>#p<N>`` (or ``#p<N>/a<note id>`` for a highlighted passage) opens the
source at that page only when the short link forwards to DocumentCloud, whose viewer reads the fragment. Where each
short link forwards is ``links.json`` in the ``switchbox-data/pub`` repo, which reports2 does not have on every
machine. So ``just sync-bib`` copies the DocumentCloud entries of ``links.json`` into
``reports/documentcloud_links.json``, next to ``references.yaml``: a committed file (citekey to DocumentCloud
URL, whose document id is the number after ``/documents/``) that every machine reads the same way.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

from lib.sources import env, shortlinks

SNAPSHOT = env.REPO_ROOT / "reports" / "documentcloud_links.json"
_DOCUMENT_PATH = re.compile(r"^/documents/\d+")


def is_documentcloud(url: str) -> bool:
    """A DocumentCloud document page (``https://www.documentcloud.org/documents/<id>-<slug>/``)."""
    parts = urlsplit(url)
    return (
        parts.scheme == "https"
        and parts.netloc in ("www.documentcloud.org", "documentcloud.org")
        and bool(_DOCUMENT_PATH.match(parts.path))
    )


def documentcloud_links(links: dict[str, str]) -> dict[str, str]:
    """The entries of ``links.json`` that forward to DocumentCloud, sorted by citekey."""
    return {key: url for key, url in sorted(links.items()) if is_documentcloud(url)}


def write_snapshot(links: dict[str, str], path: Path = SNAPSHOT) -> bool:
    """Write the DocumentCloud entries of ``links``; True when the file changed."""
    text = json.dumps(documentcloud_links(links), indent=2, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8")
    return True


def refresh_snapshot(path: Path = SNAPSHOT, repo: Path | None = None) -> str:
    """Update the snapshot from the local ``pub`` clone (pulled first). Returns a line for the person.

    A failed pull (offline, no access) falls back to the clone as it is; with no clone the snapshot is kept.
    """
    note = ""
    try:
        clone = shortlinks.ensure_clone(repo)
    except (subprocess.CalledProcessError, OSError) as e:
        clone = Path(repo) if repo else shortlinks.clone_dir()
        if not (clone / "links.json").exists():
            return f"Kept {path.name}: no pub clone to read ({type(e).__name__})."
        note = " (pull failed; used the local pub clone as it is)"
    links = shortlinks.load_links(clone)
    changed = write_snapshot(links, path)
    count = len(documentcloud_links(links))
    return f"{'Wrote' if changed else 'Up to date:'} {path.name} ({count} DocumentCloud sources){note}."
