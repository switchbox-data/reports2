"""Reader-facing wording for where a source came from, shared by ingest, the DocumentCloud upload and the relabel.

Two links say where a copy of a source came from: the publisher's page ("Downloaded from: pjm.com") and the
Internet Archive snapshot ("Backup copy: Internet Archive, December 14, 2026"). They appear as Zotero link
attachment titles and, as HTML, in the DocumentCloud description. Earlier ingests wrote the titles "Original
source" and "Wayback Machine capture" and a plain-text description; code that *finds* attachments by title uses
:func:`is_original_link` / :func:`is_backup_link`, which accept both wordings.
"""

from __future__ import annotations

import re
from datetime import datetime
from html import escape
from urllib.parse import urlsplit

LEGACY_ORIGINAL_TITLE = "Original source"
LEGACY_WAYBACK_TITLE = "Wayback Machine capture"

_WAYBACK_TIMESTAMP = re.compile(r"/web/(\d{14})(?:[a-z_]{2,3})?/")


def domain(url: str) -> str:
    """The URL's host without a leading ``www.`` (``https://www.pjm.com/x`` gives ``pjm.com``)."""
    host = (urlsplit(url).hostname or "").lower()
    return host.removeprefix("www.") or url


def wayback_date(url: str) -> str | None:
    """``December 14, 2026`` from the 14-digit timestamp in a Wayback URL, or None when it can't be parsed."""
    m = _WAYBACK_TIMESTAMP.search(url)
    if not m:
        return None
    try:
        when = datetime.strptime(m.group(1), "%Y%m%d%H%M%S")
    except ValueError:
        return None
    return f"{when:%B} {when.day}, {when.year}"


def archive_label(wayback_url: str) -> str:
    date = wayback_date(wayback_url)
    return f"Internet Archive, {date}" if date else "Internet Archive"


def original_title(source_url: str) -> str:
    """Zotero title of the link to the publisher's copy."""
    return f"Downloaded from {domain(source_url)}"


def backup_title(wayback_url: str) -> str:
    """Zotero title of the link to the Internet Archive snapshot."""
    date = wayback_date(wayback_url)
    return f"Backup copy (Internet Archive, {date})" if date else "Backup copy (Internet Archive)"


def is_original_link(title: str | None) -> bool:
    return title == LEGACY_ORIGINAL_TITLE or (title or "").startswith("Downloaded from ")


def is_backup_link(title: str | None) -> bool:
    return title == LEGACY_WAYBACK_TITLE or (title or "").startswith("Backup copy (Internet Archive")


def description_html(source_url: str | None, wayback_url: str | None) -> str:
    """The DocumentCloud description: one ``<p>`` per link (DocumentCloud strips ``<br>`` but keeps ``<p>`` and links)."""
    parts = []
    if source_url:
        parts.append(f'<p>Downloaded from: <a href="{escape(source_url)}">{escape(domain(source_url))}</a></p>')
    if wayback_url:
        parts.append(f'<p>Backup copy: <a href="{escape(wayback_url)}">{escape(archive_label(wayback_url))}</a></p>')
    return "".join(parts)
