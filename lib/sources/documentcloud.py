"""Public copies of PDFs on DocumentCloud (a thin wrapper over ``python-documentcloud``).

Uploads are tagged with the citation key in DocumentCloud's key-value data (``data_citekey``), so a rerun can
find a document whose ID was never recorded on the Zotero item. Only verified organizations can publish
publicly; ``just sources-doctor`` shows the account's organization.

DocumentCloud sits behind Cloudflare, which blocks requests from AWS (our dev servers). MuckRock allowlists
known integrations by User-Agent, so every request this module makes (login, API, file upload to storage)
carries the same one, built from ``DOCUMENTCLOUD_CONTACT_EMAIL``. The string must match what MuckRock has on
its allowlist exactly: change :data:`USER_AGENT_FORMAT` or the email only after telling them.

MuckRock also asks that every upload say where the document came from, since an agent is involved: the
uploader's organization goes in ``source``, and the original URL and its Wayback snapshot go in the
description and in the key-value data.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

import requests
from documentcloud import DocumentCloud
from documentcloud import documents as dc_documents
from documentcloud.exceptions import APIError, DoesNotExistError

from lib.sources import env, labels

DEFAULT_TIMEOUT = 900.0  # large filings (hundreds of pages) take minutes to process
IN_PROGRESS = frozenset({"pending", "readable", "nofile"})
USER_AGENT_FORMAT = "switch.box reporting tool email: {email}"


class UploadError(RuntimeError):
    """DocumentCloud could not process the upload."""


def user_agent() -> str:
    """The User-Agent MuckRock allowlists for us; identical on every machine."""
    env.require("DOCUMENTCLOUD_CONTACT_EMAIL")
    return USER_AGENT_FORMAT.format(email=env.get("DOCUMENTCLOUD_CONTACT_EMAIL"))


class _Client(DocumentCloud):
    """``DocumentCloud`` with our User-Agent on every session it opens.

    The library makes requests through ``requests_retry_session``: with its main session for API calls, and with
    fresh sessions for the login and token refresh. Overriding it covers all of them.
    """

    def requests_retry_session(self, *args: Any, **kwargs: Any) -> requests.Session:
        session = super().requests_retry_session(*args, **kwargs)
        session.headers["User-Agent"] = user_agent()
        return session


def _upload_session_with_user_agent() -> None:
    """Give the file upload to storage (a module-level helper in ``documentcloud.documents``) our User-Agent."""
    original = dc_documents.requests_retry_session
    if original.__name__ == "with_user_agent":  # already wrapped
        return

    def with_user_agent(*args: Any, **kwargs: Any) -> requests.Session:
        session = original(*args, **kwargs)
        session.headers["User-Agent"] = user_agent()
        return session

    dc_documents.requests_retry_session = with_user_agent  # ty: ignore[invalid-assignment]


@cache
def client() -> DocumentCloud:
    """Authenticated client (credentials from ``.env``) that sends our allowlisted User-Agent."""
    env.require(*env.VARIABLES["documentcloud"])
    _upload_session_with_user_agent()
    c = _Client(env.get("DOCUMENTCLOUD_USERNAME"), env.get("DOCUMENTCLOUD_PASSWORD"))
    c.session.headers["User-Agent"] = user_agent()
    c.documents._asset_session.headers["User-Agent"] = user_agent()  # fetches of files on s3.documentcloud.org
    return c


def provenance(source_url: str | None, wayback_url: str | None) -> tuple[str, dict[str, list[str]]]:
    """Description (HTML, see :func:`labels.description_html`) and key-value data saying where a document came from."""
    data = {}
    if source_url:
        data["source_url"] = [source_url]
    if wayback_url:
        data["wayback_url"] = [wayback_url]
    return labels.description_html(source_url, wayback_url), data


def _data_values(doc: Any, key: str) -> list[str]:
    data = getattr(doc, "data", None) or {}
    value = data.get(key) or []
    return [value] if isinstance(value, str) else list(value)


def find_by_citekey(citekey: str) -> Any | None:
    """The document tagged ``citekey`` in DocumentCloud's data, if one was uploaded."""
    for doc in client().documents.search(f'data_citekey:"{citekey}"'):
        if citekey in _data_values(doc, "citekey"):
            return doc
    return None


def project_id(title: str) -> int:
    """ID of the DocumentCloud project named ``title`` (created when missing)."""
    project, _ = client().projects.get_or_create_by_title(title)
    return project.id


def start_upload(
    path: Path,
    title: str,
    source: str,
    description: str,
    project: str | None,
    citekey: str,
    access: str = "public",
    source_url: str | None = None,
    wayback_url: str | None = None,
) -> int:
    """Upload ``path`` and return the DocumentCloud ID as soon as processing has started.

    ``source`` names who published the document; ``source_url`` and ``wayback_url`` say where it came from.
    """
    where, data = provenance(source_url, wayback_url)
    kwargs: dict[str, Any] = {
        "title": title,
        "source": source,
        "description": "".join(part for part in (description, where) if part),
        "access": access,
        "data": {"citekey": [citekey], **data},
    }
    if project:
        kwargs["project"] = project_id(project)
    doc = client().documents.upload(str(path), **kwargs)
    return int(doc.id)


def wait_until_ready(
    doc_id: int,
    timeout: float = DEFAULT_TIMEOUT,
    poll_seconds: float = 5.0,
    sleep: Callable[[float], None] = time.sleep,
) -> str:
    """Poll until the document is processed and public; return its canonical URL.

    Raises :class:`UploadError` when processing fails, so the caller can re-upload.
    """
    deadline = time.monotonic() + timeout
    while True:
        doc = client().documents.get(doc_id)
        if doc.status == "success":
            if doc.access != "public":
                doc.access = "public"
                doc.save()
            return str(doc.canonical_url)
        if doc.status == "error":
            raise UploadError(f"DocumentCloud failed to process document {doc_id}")
        if time.monotonic() >= deadline:
            raise TimeoutError(f"DocumentCloud document {doc_id} still {doc.status!r} after {timeout:.0f}s")
        sleep(poll_seconds)


def upload(
    path: Path,
    title: str,
    source: str,
    description: str,
    project: str | None,
    citekey: str,
    access: str = "public",
    source_url: str | None = None,
    wayback_url: str | None = None,
) -> tuple[int, str]:
    """Upload, wait for processing, and return ``(id, canonical_url)``."""
    doc_id = start_upload(path, title, source, description, project, citekey, access, source_url, wayback_url)
    return doc_id, wait_until_ready(doc_id)


def exists(doc_id: int) -> bool:
    """False when DocumentCloud answers 404 for the document (deleted, e.g. after failing to process)."""
    try:
        client().documents.get(doc_id)
    except DoesNotExistError:
        return False
    except APIError as e:
        if getattr(e, "status_code", None) == 404:
            return False
        raise
    return True


def delete(doc_id: int) -> None:
    """Remove a failed upload so it can be retried."""
    client().documents.delete(doc_id)


def whoami() -> dict[str, Any]:
    """Account, organization and whether the organization is verified (needed to publish publicly)."""
    c = client()
    user = c.users.get(c.user_id)
    org = user.organization
    if isinstance(org, int):  # the users endpoint returns the organization as a bare ID
        org = c.organizations.get(org)
    return {
        "user": getattr(user, "name", None),
        "organization": getattr(org, "name", None),
        "verified": getattr(org, "verified_journalist", None),
    }
