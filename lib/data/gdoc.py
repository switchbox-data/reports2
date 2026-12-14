"""Edit a native Google Doc in place, and read its comments.

For regenerating a whole Doc from a rendered ``.docx`` use :func:`lib.data.gdrive.upload_file` (``convert_to="doc"``,
``on_exists="update"``). This module is for small, targeted changes to a Doc that people are also working in. It uses
the same cached Google login as :mod:`lib.data.gdrive` (run ``just google-login`` once) and the Google Docs API.

Safety, in the same spirit as uploads:

- **Direct edits only.** The Docs API cannot make *suggested* edits, so a change is live and shows in the Doc's version
  history under the signed-in account. Say so before editing a Doc a partner is reviewing.
- **Nothing is overwritten blindly.** Every edit is sent with the revision it was planned against; if anyone edited the
  Doc in between, Google rejects it and :class:`DocChanged` is raised instead of clobbering their work.
- **Replacements must match what you expected.** :func:`replace_text` fails unless the text occurs exactly ``expect``
  times (default 1), so a phrase that appears in five places is never changed by accident.
- **``dry_run=True`` changes nothing** and returns what would change, with context.

Text only: inserted and replacement text is plain (it takes the formatting around it). The one formatting change is
``house-style`` (:func:`lib.data.house_style.apply_house_style`), which brings the whole Doc into Switchbox house
style without touching its text.

    uv run python -m lib.data.gdoc outline <doc url or id>
    uv run python -m lib.data.gdoc replace <doc> "old text" "new text" [--expect N] [--dry-run]
    uv run python -m lib.data.gdoc insert-after-heading <doc> "Heading text" "New paragraph" [--dry-run]
    uv run python -m lib.data.gdoc comments <doc>
    uv run python -m lib.data.gdoc house-style <doc> [--dry-run]   # see lib.data.house_style
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterator, Sequence
from dataclasses import asdict, dataclass, field
from functools import cache
from typing import Any

from lib.data import gdrive

CONTEXT_CHARS = 40


class DocError(RuntimeError):
    """An edit could not be planned or applied."""


class DocChanged(DocError):
    """The Doc was edited by someone else after it was read; nothing was changed. Read it again and retry."""


@dataclass(frozen=True)
class Heading:
    level: int
    text: str
    start: int
    end: int


@dataclass(frozen=True)
class EditResult:
    """What an edit did (or, for a dry run, would do)."""

    action: str
    applied: bool
    count: int
    revision: str
    contexts: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Comment:
    id: str
    author: str
    text: str
    quoted: str
    resolved: bool
    created: str
    replies: list[str]


@cache
def docs_service() -> Any:
    """Docs v1 service using the cached Google login (see :func:`lib.data.gsheets.get_user_credentials`)."""
    from googleapiclient.discovery import build

    from lib.data import gsheets

    return build("docs", "v1", credentials=gsheets.get_user_credentials(gdrive.SCOPES), cache_discovery=False)


def get_document(ref: str) -> dict[str, Any]:
    """The Doc's full structure (``body``, ``footnotes``, ``revisionId``, ...) for a file ID or URL."""
    doc = docs_service().documents().get(documentId=gdrive.file_id_from(ref)).execute()
    if "revisionId" not in doc:
        raise DocError("Google returned no revisionId for this Doc, so a safe edit is not possible.")
    return doc


def _elements(content: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    """Every paragraph element in ``content``, descending into tables."""
    for item in content:
        if "paragraph" in item:
            yield item
        for row in item.get("table", {}).get("tableRows", []):
            for cell in row.get("tableCells", []):
                yield from _elements(cell.get("content", []))


def _text(paragraph: dict[str, Any]) -> str:
    return "".join(e.get("textRun", {}).get("content", "") for e in paragraph.get("elements", []))


def paragraphs(doc: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Body paragraphs, then footnote paragraphs (``replaceAllText`` changes both)."""
    yield from _elements(doc.get("body", {}).get("content", []))
    for note in doc.get("footnotes", {}).values():
        yield from _elements(note.get("content", []))


def headings(doc: dict[str, Any]) -> list[Heading]:
    out = []
    for item in _elements(doc.get("body", {}).get("content", [])):
        style = item["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        if style.startswith("HEADING_") or style == "TITLE":
            level = 0 if style == "TITLE" else int(style.rsplit("_", 1)[1])
            out.append(Heading(level, _text(item["paragraph"]).strip(), item["startIndex"], item["endIndex"]))
    return out


def outline(ref: str) -> list[Heading]:
    """The Doc's headings in order, with their positions."""
    return headings(get_document(ref))


def _count_and_contexts(doc: dict[str, Any], needle: str, match_case: bool) -> tuple[int, list[str]]:
    count, contexts = 0, []
    key = needle if match_case else needle.lower()
    for item in paragraphs(doc):
        text = _text(item["paragraph"]).rstrip("\n")
        hay = text if match_case else text.lower()
        start = hay.find(key)
        while start != -1:
            count += 1
            lo, hi = max(0, start - CONTEXT_CHARS), start + len(needle) + CONTEXT_CHARS
            contexts.append(("…" if lo else "") + text[lo:hi] + ("…" if hi < len(text) else ""))
            start = hay.find(key, start + len(key))
    return count, contexts


def _apply(doc_id: str, revision: str, requests: list[dict[str, Any]]) -> None:
    from googleapiclient.errors import HttpError

    body = {"requests": requests, "writeControl": {"requiredRevisionId": revision}}
    try:
        docs_service().documents().batchUpdate(documentId=doc_id, body=body).execute()
    except HttpError as exc:
        if exc.resp.status == 400 and "revision" in str(exc).lower():
            raise DocChanged(
                "The Doc was edited after it was read, so nothing was changed. Read it again and retry."
            ) from exc
        raise


def replace_text(
    ref: str,
    old: str,
    new: str,
    *,
    expect: int | None = 1,
    match_case: bool = True,
    dry_run: bool = False,
) -> EditResult:
    """Replace ``old`` with ``new`` everywhere in the Doc (body, tables and footnotes).

    ``expect`` is how many occurrences there must be (default 1; ``None`` accepts any positive number). If the count
    differs, nothing is changed and :class:`DocError` lists where ``old`` was found. ``match_case=False`` ignores case
    when searching and when replacing.
    """
    if not old:
        raise DocError("The text to replace is empty.")
    doc = get_document(ref)
    count, contexts = _count_and_contexts(doc, old, match_case)
    if count == 0:
        raise DocError(f"{old!r} was not found in the Doc, so nothing was changed.")
    if expect is not None and count != expect:
        shown = "\n".join(f"  {i}. {c}" for i, c in enumerate(contexts, 1))
        raise DocError(
            f"{old!r} occurs {count} times, not the {expect} expected, so nothing was changed:\n{shown}\n"
            "Use a longer, more specific phrase, or pass expect=<count> (CLI --expect N) to change all of them."
        )
    revision = doc["revisionId"]
    if not dry_run:
        request = {"replaceAllText": {"containsText": {"text": old, "matchCase": match_case}, "replaceText": new}}
        _apply(gdrive.file_id_from(ref), revision, [request])
    return EditResult("replace", not dry_run, count, revision, contexts)


def insert_after_heading(ref: str, heading: str, text: str, *, dry_run: bool = False) -> EditResult:
    """Insert ``text`` as a new paragraph directly under the heading whose text is exactly ``heading``.

    The heading must occur exactly once (see :func:`outline`). The new paragraph takes normal-text style.
    """
    doc = get_document(ref)
    found = [h for h in headings(doc) if h.text == heading]
    if len(found) != 1:
        listing = ", ".join(repr(h.text) for h in headings(doc)) or "none"
        raise DocError(f"Expected exactly one heading {heading!r}, found {len(found)}. Headings: {listing}.")
    target = found[0]
    # Split the heading's own paragraph just before its final newline. That index is always valid (unlike the start
    # of whatever follows, which can be a table), and the new paragraph is then restyled as normal text.
    at = target.end - 1
    new_text = text.rstrip("\n")
    requests: list[dict[str, Any]] = [
        {"insertText": {"location": {"index": at}, "text": "\n" + new_text}},
        {
            "updateParagraphStyle": {
                "range": {"startIndex": at + 1, "endIndex": at + 1 + len(new_text) + 1},
                "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                "fields": "namedStyleType",
            }
        },
    ]
    revision = doc["revisionId"]
    if not dry_run:
        _apply(gdrive.file_id_from(ref), revision, requests)
    return EditResult("insert-after-heading", not dry_run, 1, revision, [f"after {heading!r}: {new_text}"])


def comments(ref: str, *, include_resolved: bool = True) -> list[Comment]:
    """The Doc's comment threads (with replies), oldest first."""
    out: list[Comment] = []
    page_token: str | None = None
    while True:
        kwargs: dict[str, Any] = {
            "fileId": gdrive.file_id_from(ref),
            "fields": "nextPageToken, comments(id, content, resolved, createdTime, author(displayName), "
            "quotedFileContent(value), replies(content, author(displayName)))",
            "includeDeleted": False,
            "pageSize": 100,
        }
        if page_token:
            kwargs["pageToken"] = page_token
        listed = gdrive.service().comments().list(**kwargs).execute()
        for c in listed.get("comments", []):
            if c.get("resolved") and not include_resolved:
                continue
            out.append(
                Comment(
                    id=c["id"],
                    author=c.get("author", {}).get("displayName", ""),
                    text=c.get("content", ""),
                    quoted=c.get("quotedFileContent", {}).get("value", ""),
                    resolved=bool(c.get("resolved")),
                    created=c.get("createdTime", ""),
                    replies=[
                        f"{r.get('author', {}).get('displayName', '')}: {r.get('content', '')}"
                        for r in c.get("replies", [])
                    ],
                )
            )
        page_token = listed.get("nextPageToken")
        if not page_token:
            return out


def _print_result(result: EditResult, as_json: bool) -> None:
    if as_json:
        print(json.dumps(asdict(result), indent=2))
        return
    label = "CHANGED" if result.applied else "DRY RUN (nothing changed)"
    print(f"{label}  {result.action}  {result.count} place(s)  [revision {result.revision}]")
    for context in result.contexts:
        print(f"  {context}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Edit a Google Doc in place (direct edits, revision-checked) and read comments."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    out = sub.add_parser("outline", help="list the headings")
    out.add_argument("doc", help="Doc URL or ID")

    rep = sub.add_parser("replace", help="replace text everywhere in the Doc")
    rep.add_argument("doc")
    rep.add_argument("old")
    rep.add_argument("new")
    rep.add_argument("--expect", type=int, default=1, help="how many occurrences there must be (default 1)")
    rep.add_argument("--any-count", action="store_true", help="accept any number of occurrences")
    rep.add_argument("--ignore-case", action="store_true")

    ins = sub.add_parser("insert-after-heading", help="add a paragraph under a heading")
    ins.add_argument("doc")
    ins.add_argument("heading", help="exact heading text")
    ins.add_argument("text")

    com = sub.add_parser("comments", help="list the comment threads")
    com.add_argument("doc")
    com.add_argument("--open-only", action="store_true")

    sty = sub.add_parser("house-style", help="bring the Doc into Switchbox house style (formatting only)")
    sty.add_argument("doc")

    for p in (rep, ins, sty):
        p.add_argument("--dry-run", action="store_true", help="show what would change and change nothing")
    for p in (out, rep, ins, com):
        p.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.command == "outline":
            heads = outline(args.doc)
            if args.json:
                print(json.dumps([asdict(h) for h in heads], indent=2))
            else:
                for h in heads:
                    print(f"{'  ' * max(h.level - 1, 0)}H{h.level}  {h.text}  (index {h.start})")
        elif args.command == "replace":
            expect = None if args.any_count else args.expect
            result = replace_text(
                args.doc, args.old, args.new, expect=expect, match_case=not args.ignore_case, dry_run=args.dry_run
            )
            _print_result(result, args.json)
        elif args.command == "insert-after-heading":
            _print_result(insert_after_heading(args.doc, args.heading, args.text, dry_run=args.dry_run), args.json)
        elif args.command == "house-style":
            from lib.data import house_style

            house_style._print_style_result(house_style.apply_house_style(args.doc, dry_run=args.dry_run))
        else:
            threads = comments(args.doc, include_resolved=not args.open_only)
            if args.json:
                print(json.dumps([asdict(c) for c in threads], indent=2))
            for c in [] if args.json else threads:
                state = "resolved" if c.resolved else "open"
                print(f"[{state}] {c.author} ({c.created}): {c.text}")
                if c.quoted:
                    print(f"    on: {c.quoted!r}")
                for reply in c.replies:
                    print(f"    reply — {reply}")
    except DocError as exc:
        print(f"FAILED\n{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
