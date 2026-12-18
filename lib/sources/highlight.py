"""Highlight a cited passage on DocumentCloud and print the link to paste into a footnote.

A DocumentCloud note is a box on a page; a link ``https://pub.switch.box/<citekey>#p<PDF page>/a<note id>`` opens
the document at that page with the note highlighted (the short link expands the fragment, see ``shortlinks``).
The box comes from DocumentCloud's own word positions for the page (``get_page_position_json``: every word with
``x1, x2, y1, y2`` as fractions of the page size, from the text layer or, for scans, from DocumentCloud's OCR):

* ``--lines 12:12-15``: printed page 12, lines 12 to 15. Testimony line numbers sit in a narrow left margin
  column that OCR garbles or drops, so the lines are placed on the column's regular spacing (the median step
  between margin tokens and the offset between a token's number and its position), never by looking up the
  literal number.
* ``--quote "..."``: the densest run of words that match the quote, tolerating words OCR mangled.

Printed page to PDF page uses the extract's ``[PDF p. N | printed p. M]`` markers (``pagelines``), the same code
behind ``just sources-cite``. A range across a page break (``19:4-20:2``) puts a note on every page it covers and links
to the first (``resolve_line_targets``). A lines box is checked against the extract's text for those lines, because
the margin grid can slip a line near a figure. Everything that can go wrong (not on DocumentCloud, a weak match, a
box that does not match its lines, no margin numbers) refuses and falls back to the plain page link.
"""

from __future__ import annotations

import difflib
import itertools
import json
import re
import statistics
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from lib.sources import frontmatter, page_links, pagelines

Word = dict[str, Any]  # {"text", "x1", "x2", "y1", "y2"}; coordinates are fractions of the page

PUB = "https://pub.switch.box"
REUSE_IOU = 0.8  # an existing note this close to the new box is reused, not duplicated
MIN_QUOTE_MATCH = 0.8  # share of the quote's words that must be found
MAX_GAP = 3  # words skipped inside one run of matches
PAD = 0.006  # breathing room around the words, as a fraction of the page
MARGIN_X = 0.2  # line numbers sit in the leftmost fifth of the page
BODY_GAP = 0.03  # body text starts at least this far right of the margin column
SNAPSHOT_COLUMNS = ("x1", "y1", "x2", "y2")
_LINES = re.compile(r"^(?P<page>[^:\s]+):(?P<lo>\d+)(?:\s*[-–]\s*(?P<hi>\d+))?$")
_CROSS_PAGE = re.compile(r"^[^:\s]+:\d+\s*[-–]\s*[^:\s]+:\d+$")


class Refused(Exception):
    """The passage cannot be highlighted; the message says why. The plain page link is the fallback."""

    def __init__(self, reason: str, page: int | None = None):
        super().__init__(reason)
        self.reason = reason
        self.page = page


@dataclass(frozen=True)
class Box:
    x1: float
    y1: float
    x2: float
    y2: float

    def area(self) -> float:
        return max(0.0, self.x2 - self.x1) * max(0.0, self.y2 - self.y1)

    def iou(self, other: Box) -> float:
        w = min(self.x2, other.x2) - max(self.x1, other.x1)
        h = min(self.y2, other.y2) - max(self.y1, other.y1)
        inter = max(0.0, w) * max(0.0, h)
        union = self.area() + other.area() - inter
        return inter / union if union else 0.0

    def as_kwargs(self) -> dict[str, float]:
        return {k: round(getattr(self, k), 4) for k in SNAPSHOT_COLUMNS}


def _mid(w: Word) -> float:
    return (w["y1"] + w["y2"]) / 2


def _boxed(words: Sequence[Word]) -> Box:
    return Box(
        max(0.0, min(w["x1"] for w in words) - PAD),
        max(0.0, min(w["y1"] for w in words) - PAD),
        min(1.0, max(w["x2"] for w in words) + PAD),
        min(1.0, max(w["y2"] for w in words) + PAD),
    )


# --- lines -------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class MarginGrid:
    """Where each line number falls on the page: ``y0`` is the first margin token, ``step`` one line."""

    column: float  # x of the margin column
    y0: float
    step: float
    height: float  # of a margin token
    offset: int  # line number of the first token (index 0)

    def center(self, n: int) -> float:
        return self.y0 + (n - self.offset) * self.step


def margin_grid(words: Sequence[Word]) -> MarginGrid | None:
    """The margin column's grid, or None when the page has no usable line numbers."""
    cand = [w for w in words if re.fullmatch(r"[\dIl|]{1,2}", w["text"]) and w["x1"] < MARGIN_X]
    nums = [w for w in cand if w["text"].isdigit()]
    if len(nums) < 3:
        return None
    column = statistics.median(w["x1"] for w in nums)
    col_ws = sorted((w for w in cand if abs(w["x1"] - column) < BODY_GAP), key=_mid)
    mids = [_mid(w) for w in col_ws]
    gaps = [b - a for a, b in itertools.pairwise(mids) if b - a > 0.005]
    if not gaps:
        return None
    # A dropped number doubles one gap, but the median gap is still one line.
    step = statistics.median(gaps)
    y0 = _mid(col_ws[0])
    offsets = [int(w["text"]) - round((_mid(w) - y0) / step) for w in col_ws if w["text"].isdigit()]
    if not offsets:
        return None
    offset = statistics.mode(offsets)
    height = statistics.median(w["y2"] - w["y1"] for w in col_ws)
    return MarginGrid(column, y0, step, height, offset)


def box_for_lines(words: Sequence[Word], lo: int, hi: int) -> Box:
    """The box around printed lines ``lo`` to ``hi`` of a testimony page."""
    grid = margin_grid(words)
    if grid is None:
        raise Refused("no margin line numbers found on this page")
    top, bottom = grid.center(lo), grid.center(hi)
    ylo, yhi = top - grid.height, bottom + grid.height
    body = [w for w in words if ylo <= _mid(w) <= yhi and w["x1"] > grid.column + BODY_GAP]
    if not body:
        raise Refused(f"no text found at lines {lo}-{hi} of this page")
    return _boxed(body)


# --- quotes ------------------------------------------------------------------------------------------------


def _norm(text: str) -> str:
    return re.sub(r"\W", "", text).lower()


def box_for_quote(words: Sequence[Word], quote: str) -> tuple[Box, float]:
    """The box around the densest run of words matching ``quote``, and the share of the quote's words found.

    OCR mangles some words, so the match is a ``SequenceMatcher`` over normalized tokens. Matching blocks more
    than ``MAX_GAP`` words apart start a new run, so a stray common word elsewhere on the page doesn't stretch
    the box; the run with the most matched words wins.
    """
    page = [_norm(w["text"]) for w in words]
    target = [t for t in (_norm(t) for t in quote.split()) if t]
    if not target:
        raise Refused("the quote has no words")
    blocks = [b for b in difflib.SequenceMatcher(None, page, target, autojunk=False).get_matching_blocks() if b.size]
    if not blocks:
        raise Refused("none of the quote's words are on this page")
    runs: list[list[Any]] = [[blocks[0]]]
    for prev, b in itertools.pairwise(blocks):
        if b.a - (prev.a + prev.size) > MAX_GAP or b.b - (prev.b + prev.size) > MAX_GAP:
            runs.append([])
        runs[-1].append(b)
    best = max(runs, key=lambda r: sum(b.size for b in r))
    share = sum(b.size for b in best) / len(target)
    span = list(words[best[0].a : best[-1].a + best[-1].size])
    grid = margin_grid(words)
    edge = grid.column + BODY_GAP if grid else 0.12
    span = [w for w in span if not (re.fullmatch(r"\d{1,2}", w["text"]) and w["x1"] < edge)] or span
    return _boxed(span), share


# --- notes -------------------------------------------------------------------------------------------------


def note_box(note: Any) -> Box:
    return Box(float(note.x1), float(note.y1), float(note.x2), float(note.y2))


def find_existing(notes: Iterable[Any], page_number: int, box: Box) -> Any | None:
    """A public note on the page (0-based ``page_number``) whose box overlaps ``box`` at ``REUSE_IOU`` or more."""
    best, best_iou = None, REUSE_IOU
    for n in notes:
        if getattr(n, "page_number", None) != page_number or getattr(n, "access", "public") != "public":
            continue
        if any(getattr(n, c, None) is None for c in SNAPSHOT_COLUMNS):
            continue
        iou = note_box(n).iou(box)
        if iou >= best_iou:
            best, best_iou = n, iou
    return best


def note_link(citekey: str, pdf_page: int, note_id: int | None = None) -> str:
    return f"{PUB}/{citekey}#p{pdf_page}" + (f"/a{note_id}" if note_id is not None else "")


def markdown_link(text: str, url: str) -> str:
    return f"[{text}]({url})"


# --- resolving the request ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class Target:
    """What to highlight, found in the extract: PDF page, how to find the box, and the pinpoint's text."""

    citekey: str
    pdf_page: int
    label: str  # link text, e.g. ``12:12–15`` or ``283`` or ``PDF p. 2``
    lines: tuple[int, int] | None = None
    quote: str | None = None
    expect: str | None = None  # the extract's text of ``lines``, to check the box against


def documentcloud_id(url: str) -> int | None:
    """The document id in a DocumentCloud URL (the number after ``/documents/``)."""
    m = re.match(r"^/documents/(\d+)", urlsplit(url).path)
    return int(m.group(1)) if m and page_links.is_documentcloud(url) else None


def load_snapshot(path: Path = page_links.SNAPSHOT) -> dict[str, str]:
    return json.loads(path.read_text(encoding="utf-8"))


def find_extract(arg: str) -> Path:
    """An extract path, or a citekey whose extract is found by its front matter."""
    path = Path(arg)
    if path.is_file():
        return path
    found = frontmatter.find_by_citekey(arg)
    if found is None:
        raise Refused(f"no extract for {arg!r}: pass a path or a citekey whose extract exists")
    return found


def _en_dash(lo: int, hi: int) -> str:
    return f"{lo}–{hi}" if hi != lo else str(lo)


def _pdf_page_of(ex: pagelines.ExtractPages, printed: str) -> int:
    hits = {m.first for m in ex.markers if not m.omitted and (m.printed or "").lower() == printed.lower()}
    if not hits:
        raise Refused(f"printed page {printed} is not in the extract's page markers")
    if len(hits) > 1:
        raise Refused(f"printed page {printed} is on several PDF pages ({', '.join(map(str, sorted(hits)))})")
    return hits.pop()


def _try_page(text: str, printed: str) -> int | None:
    try:
        return _pdf_page_of(pagelines.parse_extract(text), printed)
    except Refused:
        return None


def _checked_pdf_page(ex: pagelines.ExtractPages, printed: str, pdf_page: int | None) -> int:
    """The PDF page of a printed page: looked up, or given (``--pdf-page``) and checked against the markers.

    A filing whose attachments restart their page numbers prints the same page number twice; the lookup then
    refuses and the caller names the PDF page instead.
    """
    if pdf_page is None:
        return _pdf_page_of(ex, printed)
    labels = {(m.printed or "").lower() for m in ex.markers if not m.omitted and m.first == pdf_page}
    if labels and printed.lower() not in labels:
        raise Refused(f"PDF p. {pdf_page} prints page {', '.join(sorted(labels))}, not {printed}", pdf_page)
    return pdf_page


def _expected_text(ex: pagelines.ExtractPages, pdf_page: int, lo: int, hi: int) -> str | None:
    """The extract's text of lines ``lo`` to ``hi`` on a PDF page, or None when it does not give every one."""
    units = [
        u
        for u in ex.lines
        if u.pdf_page == pdf_page
        and u.start is not None
        and u.footnote is None
        and u.start <= hi
        and (u.end or u.start) >= lo
    ]
    covered = {n for u in units for n in range(u.start or 0, (u.end or u.start or 0) + 1)}
    return " ".join(u.text for u in units) if set(range(lo, hi + 1)) <= covered else None


def _numbered_span(ex: pagelines.ExtractPages, pdf_page: int) -> tuple[int, int] | None:
    """First and last line number the extract gives on a PDF page (body text, not footnotes)."""
    spans = [
        (u.start, u.end) for u in ex.lines if u.pdf_page == pdf_page and u.start is not None and u.footnote is None
    ]
    return (min(s for s, _ in spans), max(e or s for s, e in spans)) if spans else None


def resolve_lines(text: str, citekey: str, spec: str, pdf_page: int | None = None) -> Target:
    """``12:12-15`` (printed page, lines) to a target; a range crossing pages is refused (see ``resolve_line_targets``)."""
    spec = spec.strip()
    if _CROSS_PAGE.match(spec):
        first = spec.split(":", 1)[0].strip()
        raise Refused("the passage crosses a page break; cite each page separately", _try_page(text, first))
    m = _LINES.match(spec)
    if not m:
        raise Refused(f"--lines wants PAGE:LINE or PAGE:LINE-LINE (printed page and lines), got {spec!r}")
    lo, hi = int(m["lo"]), int(m["hi"] or m["lo"])
    if hi < lo:
        raise Refused(f"lines {lo}-{hi} run backwards")
    ex = pagelines.parse_extract(text)
    pdf = _checked_pdf_page(ex, m["page"], pdf_page)
    return Target(
        citekey, pdf, f"{m['page']}:{_en_dash(lo, hi)}", lines=(lo, hi), expect=_expected_text(ex, pdf, lo, hi)
    )


_RANGE = re.compile(r"^(?P<p1>\d+):(?P<lo>\d+)\s*[-–]\s*(?P<p2>\d+):(?P<hi>\d+)$")


def resolve_line_targets(text: str, citekey: str, spec: str, pdf_page: int | None = None) -> list[Target]:
    """One target per page the pinpoint covers; the first carries the whole pinpoint as its label.

    ``19:4-20:2`` becomes lines 4 to the page's last line on printed page 19, then lines 1 to 2 on page 20, so the
    reader sees the whole passage boxed on DocumentCloud while the footnote links to the first box. Pages in
    between are boxed whole. ``pdf_page`` is the PDF page of the first printed page, for filings that print the
    same page number twice.
    """
    spec = spec.strip()
    m = _RANGE.match(spec)
    if not m:
        return [resolve_lines(text, citekey, spec, pdf_page)]
    p1, lo, p2, hi = int(m["p1"]), int(m["lo"]), int(m["p2"]), int(m["hi"])
    if p2 <= p1:
        raise Refused(f"pages {p1}-{p2} run backwards")
    ex = pagelines.parse_extract(text)
    first = _checked_pdf_page(ex, str(p1), pdf_page)
    targets = []
    for i, printed in enumerate(range(p1, p2 + 1)):
        pdf = _checked_pdf_page(ex, str(printed), first + i)
        span = _numbered_span(ex, pdf)
        if span is None:
            raise Refused(f"the extract has no numbered lines on PDF p. {pdf} (printed p. {printed})", first)
        a = lo if printed == p1 else span[0]
        b = hi if printed == p2 else span[1]
        if b < a:
            raise Refused(f"lines {a}-{b} on printed page {printed} run backwards", first)
        label = f"{p1}:{lo}–{p2}:{hi}" if i == 0 else f"{printed}:{_en_dash(a, b)}"
        targets.append(Target(citekey, pdf, label, lines=(a, b), expect=_expected_text(ex, pdf, a, b)))
    return targets


def resolve_quote(text: str, citekey: str, quote: str) -> Target:
    """Find ``quote`` in the extract; the page (and testimony lines, for the label) come from the hit."""
    ex = pagelines.parse_extract(text)
    hits = pagelines.cite(text, quote)
    if not hits:
        raise Refused("quote not found in the extract")
    if len(hits) > 1:
        where = "; ".join(str(h) for h in hits)
        raise Refused(f"quote occurs {len(hits)} times ({where}); quote a longer passage")
    h = hits[0]
    if h.start.pdf_page != h.end.pdf_page or h.start.pdf_page is None:
        raise Refused("the passage crosses a page break; cite each page separately", h.start.pdf_page)
    pdf = h.start.pdf_page
    printed = h.start.printed
    if ex.scheme == "page_line" and printed and h.start.line is not None and h.end.line is not None:
        label = f"{printed}:{_en_dash(h.start.line, h.end.line)}"
    else:
        label = printed or f"PDF p. {pdf}"
    return Target(citekey, pdf, label, quote=quote)


def default_title(label: str) -> str:
    return f"p. {label}" if ":" not in label and not label.startswith("PDF") else label


# --- the whole operation -----------------------------------------------------------------------------------


@dataclass
class Result:
    target: Target
    box: Box
    note_id: int | None
    created: bool
    words: int
    match: float | None = None

    @property
    def link(self) -> str:
        return markdown_link(self.target.label, note_link(self.target.citekey, self.target.pdf_page, self.note_id))


MIN_LINES_RECALL = 0.85  # share of the extract's words for the lines that fall inside the box
MIN_LINES_PRECISION = 0.8  # share of the box's words that belong to those lines


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower().replace("\u2019", "'"))


def check_lines_box(words: Sequence[Word], box: Box, expect: str) -> tuple[float, float]:
    """How well a lines box matches the extract: (recall, precision) of words, refusing a box off by a line or more.

    The margin grid can slip near a figure or a table, which breaks the spacing of the line numbers; the words
    then land a line or more away from the cited ones, so the box is checked against the extract's own text.
    """
    inside = [w["text"] for w in words if box.x1 <= (w["x1"] + w["x2"]) / 2 <= box.x2 and box.y1 <= _mid(w) <= box.y2]
    want, got = _tokens(expect), _tokens(" ".join(inside))
    want_set, got_set = set(want), set(got)
    recall = sum(w in got_set for w in want) / max(len(want), 1)
    precision = sum(w in want_set or w.isdigit() for w in got) / max(len(got), 1)
    if recall < MIN_LINES_RECALL or precision < MIN_LINES_PRECISION:
        raise Refused(
            f"the box does not match these lines in the extract ({recall:.0%} of their words inside it, "
            f"{precision:.0%} of its words from them); highlight with --quote instead"
        )
    return recall, precision


def compute_box(words: Sequence[Word], target: Target) -> tuple[Box, float | None]:
    """The box for a target on its page's words, and the quote match share (None for lines)."""
    if target.lines:
        box = box_for_lines(words, *target.lines)
        if target.expect:
            check_lines_box(words, box, target.expect)
        return box, None
    assert target.quote is not None
    box, share = box_for_quote(words, target.quote)
    if share < MIN_QUOTE_MATCH:
        raise Refused(f"only {share:.0%} of the quote's words match this page (need {MIN_QUOTE_MATCH:.0%})")
    return box, share


def highlight(doc: Any, target: Target, *, title: str | None = None, dry_run: bool = False) -> Result:
    """Reuse or create the note for ``target`` on ``doc`` (a python-documentcloud Document)."""
    try:
        return _highlight(doc, target, title, dry_run)
    except Refused as e:
        e.page = e.page or target.pdf_page
        raise


def _highlight(doc: Any, target: Target, title: str | None, dry_run: bool) -> Result:
    words = doc.get_page_position_json(target.pdf_page)
    if not words:
        raise Refused("DocumentCloud has no word positions for this page")
    box, share = compute_box(words, target)
    page_number = target.pdf_page - 1  # the API counts pages from 0; the link from 1
    existing = find_existing(doc.notes.list(), page_number, box)
    if existing is not None:
        return Result(target, box, int(existing.id), False, len(words), share)
    if dry_run:
        return Result(target, box, None, False, len(words), share)
    note = doc.notes.create(
        title or default_title(target.label), page_number, content="", access="public", **box.as_kwargs()
    )
    return Result(target, box, int(note.id), True, len(words), share)


def snapshot_entry(citekey: str, snapshot: dict[str, str] | None = None) -> tuple[str, int] | None:
    """``(DocumentCloud URL, document id)`` of a source on DocumentCloud, else None."""
    url = (snapshot if snapshot is not None else load_snapshot()).get(citekey)
    doc_id = documentcloud_id(url) if url else None
    return (url, doc_id) if url and doc_id else None


def plain_page_link(citekey: str, pdf_page: int, label: str) -> str:
    return markdown_link(label, note_link(citekey, pdf_page))


def cite_page_link(text: str, citation: pagelines.Citation, citekey: str, snapshot: dict[str, str]) -> str | None:
    """The plain page link for a ``sources-cite`` hit, when the source is on DocumentCloud (no network)."""
    if not citekey or snapshot_entry(citekey, snapshot) is None:
        return None
    page = citation.start.pdf_page
    if page is None:
        return None
    scheme = pagelines.parse_extract(text).scheme
    printed = citation.start.printed
    testimony = scheme == "page_line"
    label = (printed if testimony else f"p. {printed}") if printed else f"PDF p. {page}"
    return plain_page_link(citekey, page, label)
