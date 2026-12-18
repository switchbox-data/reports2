"""Switchbox house style for Google Docs and Word files.

The house look lives in **Switchbox Document Template** (Admin shared drive, :data:`TEMPLATE_DOC_ID`), the Doc behind
New > Google Doc > From a template. It has two layers:

1. **Named styles** (Normal text, Title, Heading 1-6): Lora body, IBM Plex Sans headings, grey Heading 5 for
   figure and table titles. They are read live from the template (:func:`template_named_styles`), so when the
   designer changes the template, the next Doc picks it up.
2. **Everything a named style cannot hold**, written down here from the template's style guide (read 2026-12-08):
   table rules, caption leads, Source lines, links, footnote numbers and text size, list spacing and bullet color.
   A few house sizes override the template (:data:`NAMED_STYLE_OVERRIDES`: Heading 5 captions at 10 pt).

Two ways in:

- :func:`apply_house_style` brings a Google Doc (new or existing) into line in one revision-checked batch: it sets the
  named styles (``updateNamedStyle``) and formats links, captions, Source lines, tables, footnote numbers and lists.
  Text is never changed, so comments survive. Off-color bullets are fixed first by a Word round trip into the same
  Doc, only when nothing would be lost (no comments, suggestions, extra tabs or chips). It is idempotent: on a Doc already in house style it sends nothing.
- ``lib/just/templates/switchbox_doc.docx`` (built by ``lib.just.templates.build_switchbox_doc``) is the pandoc
  reference doc for Word output; :func:`lib.data.gdrive.create_doc` uses it, then calls :func:`apply_house_style`.

Markdown conventions the formatting relies on (the ``doc-style`` skill teaches them):

- A callout is a one-column grid table: the header cell is its title, the body cell holds its text and lists.

- A table or figure title is a Heading 5 that starts ``Table N:`` or ``Figure N:`` (``##### Table 1: Title``).
- The line after a table or figure starts ``Source:``.

    uv run python -m lib.data.house_style apply <doc url or id> [--dry-run]
    uv run python -m lib.data.house_style docx <in.docx> <out.docx>
"""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
import zipfile
from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

TEMPLATE_DOC_ID = "1tjOHIEB3MeW_i8UIaFwtfoHa0xeiG3c4wY25ummq-wM"
TEMPLATE_URL = f"https://docs.google.com/document/d/{TEMPLATE_DOC_ID}/edit"

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "just" / "templates"
REFERENCE_DOCX = TEMPLATES_DIR / "switchbox_doc.docx"
LUA_FILTER = TEMPLATES_DIR / "filters" / "switchbox_doc.lua"

# --- Palette (from the template's "Switchbox Colors" table) -----------------------------------------------------
SKY = "#68BED8"
CARROT = "#FC9706"
MIDNIGHT = "#023047"
MIDNIGHT_LIGHT = "#0B6082"  # text only: links
SAFFRON = "#FFC729"
PISTACHIO = "#A0AF12"
PISTACHIO_DARK = "#546800"  # text only
GREY_RULE = "#999999"  # table body rules, Source lines
BLACK = "#000000"

# --- Element specs (measured from the template's sample table, captions and links) ------------------------------
SANS = "IBM Plex Sans"
TABLE_FONT_SIZE = 9
TABLE_BODY_WEIGHT = 400
TABLE_HEADER_WEIGHT = 500  # IBM Plex Sans Medium
TABLE_HEADER_TOP_RULE = 2.25  # pt, black
TABLE_RULE = 0.5  # pt: below the header (black), between body rows (grey)
TABLE_CELL_PADDING = 2.88  # pt, all four sides
SOURCE_FONT_SIZE = 8
FOOTNOTE_FONT_SIZE = 8  # footnote text (the numbers in the body keep the body size)
FOOTNOTE_COLOR = GREY_RULE  # footnote text: the same grey as Source lines
FOOTNOTE_WEIGHT = 400  # footnote text is IBM Plex Sans, like captions and Source lines (the web reports' margin notes)
FOOTNOTE_LINK_COLOR = SKY  # links in footnotes: SKY, not underlined, as in the web reports' margin notes
FOOTNOTE_SPACE_BELOW = 4  # pt between footnotes: compact, with a little air
FOOTNOTE_LINE_SPACING = 100  # percent, single-spaced
CAPTION_FONT_SIZE = 10  # Heading 5, the "Table N:" / "Figure N:" titles (the template's own Heading 5 is 11)
BULLET_COLOR = SKY  # list bullets, as in the template's lists
# Callouts (the template's "Note" box): a one-column table, title row on light sky, body on paler sky, 1 pt SKY frame.
CALLOUT_TITLE_FILL = "#C0D9EA"
CALLOUT_BODY_FILL = "#F2F7FA"
CALLOUT_BORDER = 1.0  # pt, SKY
CALLOUT_PADDING = 5.0  # pt, all four sides
CALLOUT_SPACE_AFTER = 12  # pt above the paragraph that follows a callout
FOOTNOTE_REF_WEIGHT = 600  # IBM Plex Sans SemiBold
LIST_ITEM_SPACE_BELOW = 6  # pt; the last item of a list keeps the body's 12
LIST_END_SPACE_BELOW = 12

FOOTER_RULE = "#B7B7B7"  # the template footer's 0.5 pt rule
FOOTER_TITLE_PLACEHOLDER = "[Document Title / Date]"  # the template footer's text; create_doc fills in the title
FOOTER_TITLE_WEIGHT = 600  # IBM Plex Sans SemiBold, as in the template's footer
FOOTER_PAGE_WEIGHT = 500  # IBM Plex Sans Medium

CAPTION_LEAD = re.compile(r"^(?:Table|Figure) \d+[A-Za-z]?:")
SOURCE_LINE = re.compile(r"^Sources?:")

# The named styles a Doc carries, all copied from the template.
NAMED_STYLE_TYPES = (
    "NORMAL_TEXT",
    "TITLE",
    "SUBTITLE",
    "HEADING_1",
    "HEADING_2",
    "HEADING_3",
    "HEADING_4",
    "HEADING_5",
    "HEADING_6",
)
# Where the house departs from the template's named styles.
NAMED_STYLE_OVERRIDES: dict[str, dict[str, Any]] = {
    "HEADING_5": {"fontSize": {"magnitude": CAPTION_FONT_SIZE, "unit": "PT"}}
}
_BODY_STYLES = {"NORMAL_TEXT", "TITLE", "SUBTITLE"} | {f"HEADING_{i}" for i in range(1, 7)}


def rgb(hex_color: str) -> dict[str, Any]:
    """A Docs API ``OptionalColor`` for ``#RRGGBB``."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return {"color": {"rgbColor": {"red": r, "green": g, "blue": b}}}


def _pt(magnitude: float) -> dict[str, Any]:
    return {"magnitude": magnitude, "unit": "PT"}


def _font(weight: int) -> dict[str, Any]:
    return {"fontFamily": SANS, "weight": weight}


# ----------------------------------------------------------------------------------------------------------------
# Reading the template
# ----------------------------------------------------------------------------------------------------------------


@cache
def template_named_styles() -> dict[str, dict[str, Any]]:
    """The template's named styles, keyed by type (``NORMAL_TEXT``, ``HEADING_1``, ...), read live."""
    from lib.data import gdoc

    doc = gdoc.docs_service().documents().get(documentId=TEMPLATE_DOC_ID).execute()
    return {s["namedStyleType"]: s for s in doc["namedStyles"]["styles"]}


def with_house_overrides(named: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """The template's named styles with :data:`NAMED_STYLE_OVERRIDES` merged into their text styles."""
    out = dict(named)
    for kind, override in NAMED_STYLE_OVERRIDES.items():
        if kind in out:
            out[kind] = {**out[kind], "textStyle": {**out[kind].get("textStyle", {}), **override}}
    return out


# ----------------------------------------------------------------------------------------------------------------
# Comparing styles (so a second run sends nothing)
# ----------------------------------------------------------------------------------------------------------------


def _norm(value: Any) -> Any:
    """Normalize a Docs API style value for comparison.

    Floats are rounded; a dimension (``{"magnitude": m, "unit": "PT"}``) becomes ``m`` (an absent magnitude is 0);
    an ``rgbColor`` gets all three channels (Google returns black as ``{}``); empty dicts are dropped.
    """
    if isinstance(value, float):
        return round(value, 3)
    if isinstance(value, dict):
        if "unit" in value and set(value) <= {"magnitude", "unit"}:
            return round(float(value.get("magnitude", 0)), 3)
        out: dict[str, Any] = {}
        for k, v in value.items():
            if k == "rgbColor" and isinstance(v, dict):
                out[k] = {c: round(float(v.get(c, 0)), 3) for c in ("red", "green", "blue")}
                continue
            nv = _norm(v)
            if nv not in ({}, None):
                out[k] = nv
        return out
    if isinstance(value, list):
        return [_norm(v) for v in value]
    return value


def _same(current: Any, desired: Any) -> bool:
    """Whether ``current`` already has every value in ``desired`` (a subset check after normalization)."""
    cur, want = _norm(current), _norm(desired)
    if want is False and cur == {}:
        return True  # Google does not store an explicit False; absent means off
    if isinstance(want, dict):
        if not isinstance(cur, dict):
            return want == {}
        return all(_same(cur.get(k, {}), v) for k, v in want.items())
    return cur == want


# ----------------------------------------------------------------------------------------------------------------
# Building the requests
# ----------------------------------------------------------------------------------------------------------------


@dataclass
class Plan:
    """The requests that bring a Doc into house style, with a count of what each kind changes."""

    requests: list[dict[str, Any]] = field(default_factory=list)
    counts: Counter[str] = field(default_factory=Counter)

    def add(self, kind: str, request: dict[str, Any]) -> None:
        self.requests.append(request)
        self.counts[kind] += 1


def _range(start: int, end: int, segment: str | None = None) -> dict[str, Any]:
    r: dict[str, Any] = {"startIndex": start, "endIndex": end}
    if segment:
        r["segmentId"] = segment
    return r


def _text_style(plan: Plan, kind: str, rng: dict[str, Any], style: dict[str, Any], fields: str) -> None:
    plan.add(kind, {"updateTextStyle": {"range": rng, "textStyle": style, "fields": fields}})


def _runs(paragraph: dict[str, Any]) -> Iterator[dict[str, Any]]:
    for el in paragraph.get("elements", []):
        if "textRun" in el:
            yield el


def _para_text(paragraph: dict[str, Any]) -> str:
    return "".join(e["textRun"].get("content", "") for e in _runs(paragraph))


def _named_style_requests(plan: Plan, doc: dict[str, Any], template: dict[str, dict[str, Any]]) -> None:
    current = {s["namedStyleType"]: s for s in doc.get("namedStyles", {}).get("styles", [])}
    template = with_house_overrides(template)
    for kind in NAMED_STYLE_TYPES:
        want = template.get(kind)
        if not want:
            continue
        text_style = want.get("textStyle", {})
        para_style = {
            k: v for k, v in want.get("paragraphStyle", {}).items() if k not in ("namedStyleType", "headingId")
        }
        have = current.get(kind, {})
        have_para = {
            k: v for k, v in have.get("paragraphStyle", {}).items() if k not in ("namedStyleType", "headingId")
        }
        if _same(have.get("textStyle", {}), text_style) and _same(have_para, para_style):
            continue
        plan.add(
            "named style",
            {
                "updateNamedStyle": {
                    "namedStyle": {"namedStyleType": kind, "textStyle": text_style, "paragraphStyle": para_style},
                    "fields": "namedStyleType,textStyle,paragraphStyle",
                }
            },
        )


def _paragraph_requests(
    plan: Plan,
    paragraph: dict[str, Any],
    next_item: dict[str, Any] | None,
    *,
    list_end: float = LIST_END_SPACE_BELOW,
) -> None:
    """Body paragraphs outside tables: font overrides, links, caption leads, Source lines, list spacing."""
    style = paragraph.get("paragraphStyle", {})
    named = style.get("namedStyleType", "NORMAL_TEXT")
    text = _para_text(paragraph)
    runs = list(_runs(paragraph))
    if not runs:
        return
    start, end = runs[0]["startIndex"], runs[-1]["endIndex"]

    if named == "NORMAL_TEXT" and SOURCE_LINE.match(text):
        want = {"weightedFontFamily": _font(400), "fontSize": _pt(SOURCE_FONT_SIZE), "foregroundColor": rgb(GREY_RULE)}

        # Links keep their own color (set just below), so only the font and size are checked on them.
        def ok(r: dict[str, Any]) -> bool:
            ts = r["textRun"].get("textStyle", {})
            return _same(ts, {k: v for k, v in want.items() if k != "foregroundColor"} if "link" in ts else want)

        if not all(ok(r) for r in runs):
            _text_style(plan, "source line", _range(start, end), want, "weightedFontFamily,fontSize,foregroundColor")
        _link_requests(plan, runs, None)
        return

    # One-off font and size overrides hide the named style; clear them so the template's fonts show.
    if named in _BODY_STYLES:
        for r in runs:
            ts = r["textRun"].get("textStyle", {})
            if r["textRun"].get("content") == "\n":
                continue  # a bare paragraph mark shows no font (a footnote number's style leaks onto it)
            if "weightedFontFamily" in ts or "fontSize" in ts:
                _text_style(
                    plan,
                    "font override cleared",
                    _range(r["startIndex"], r["endIndex"]),
                    {},
                    "weightedFontFamily,fontSize",
                )

    if named == "HEADING_5" and (m := CAPTION_LEAD.match(text)):
        lead_end = start + len(m.group(0))
        lead_runs = [r for r in runs if r["startIndex"] < lead_end]
        if not all(_same(r["textRun"].get("textStyle", {}), {"foregroundColor": rgb(CARROT)}) for r in lead_runs):
            _text_style(
                plan, "caption lead", _range(start, lead_end), {"foregroundColor": rgb(CARROT)}, "foregroundColor"
            )

    _link_requests(plan, runs, None)

    if "bullet" in paragraph:
        list_id = paragraph["bullet"].get("listId")
        same_list_next = bool(next_item and next_item.get("paragraph", {}).get("bullet", {}).get("listId") == list_id)
        space = LIST_ITEM_SPACE_BELOW if same_list_next else list_end
        if not _same(style.get("spaceBelow", {}), _pt(space)):
            plan.add(
                "list spacing",
                {
                    "updateParagraphStyle": {
                        "range": _range(start, end),
                        "paragraphStyle": {"spaceBelow": _pt(space)},
                        "fields": "spaceBelow",
                    }
                },
            )


def _link_requests(plan: Plan, runs: list[dict[str, Any]], segment: str | None) -> None:
    want = {"foregroundColor": rgb(MIDNIGHT_LIGHT), "underline": True}
    for r in runs:
        ts = r["textRun"].get("textStyle", {})
        if "link" in ts and not _same(ts, want):
            _text_style(
                plan, "link", _range(r.get("startIndex", 0), r["endIndex"], segment), want, "foregroundColor,underline"
            )


def _footnote_text_requests(plan: Plan, paragraph: dict[str, Any], note_id: str) -> None:
    """Footnote text: IBM Plex Sans 8 pt grey with SKY links, single-spaced, a little space between notes.

    The number at the head of a footnote is drawn by Google, not stored as text; it takes the style of the note's
    first character (the space Google puts after it). Styling that character like the numbers in the body (CARROT,
    Plex SemiBold) makes the two numbers match.
    """
    runs = list(_runs(paragraph))
    if not runs:
        return
    number_style = {"foregroundColor": rgb(CARROT), "weightedFontFamily": _font(FOOTNOTE_REF_WEIGHT)}
    for r in runs:
        ts = r["textRun"].get("textStyle", {})
        start, end = r.get("startIndex", 0), r["endIndex"]
        size = {"fontSize": _pt(FOOTNOTE_FONT_SIZE)}
        trimmed = False
        if start == 0:  # the note's first character carries the number's style
            if not _same(ts, {**size, **number_style}):
                _text_style(
                    plan,
                    "footnote number",
                    _range(0, 1, note_id),
                    {**size, **number_style},
                    "fontSize,foregroundColor,weightedFontFamily",
                )
            if end - start == 1:
                continue
            if not _same(ts, number_style):
                start, trimmed = 1, True  # the rest of this run is ordinary note text
        want: dict[str, Any] = {**size, "weightedFontFamily": _font(FOOTNOTE_WEIGHT)}
        if "link" in ts:
            want |= {"foregroundColor": rgb(FOOTNOTE_LINK_COLOR), "underline": False}
        else:
            want["foregroundColor"] = rgb(FOOTNOTE_COLOR)
        if not _same(ts, want) or trimmed:
            fields = ",".join(want)
            _text_style(plan, "footnote text", _range(start, end, note_id), want, fields)
    want_para = {"spaceAbove": _pt(0), "spaceBelow": _pt(FOOTNOTE_SPACE_BELOW), "lineSpacing": FOOTNOTE_LINE_SPACING}
    if not _same(paragraph.get("paragraphStyle", {}), want_para):
        plan.add(
            "footnote spacing",
            {
                "updateParagraphStyle": {
                    "range": _range(runs[0].get("startIndex", 0), runs[-1]["endIndex"], note_id),
                    "paragraphStyle": want_para,
                    "fields": "spaceAbove,spaceBelow,lineSpacing",
                }
            },
        )


def _footnote_ref_requests(plan: Plan, paragraph: dict[str, Any]) -> None:
    want = {"foregroundColor": rgb(CARROT), "weightedFontFamily": _font(FOOTNOTE_REF_WEIGHT)}
    for el in paragraph.get("elements", []):
        ref = el.get("footnoteReference")
        if ref is not None and not _same(ref.get("textStyle", {}), want):
            _text_style(
                plan,
                "footnote number",
                _range(el["startIndex"], el["endIndex"]),
                want,
                "foregroundColor,weightedFontFamily",
            )


def _border(width: float, color: str) -> dict[str, Any]:
    return {"color": rgb(color), "width": _pt(width), "dashStyle": "SOLID"}


def _no_border() -> dict[str, Any]:
    # Docs will not take a zero-width border with no color; white at zero width hides the rule.
    return {"color": rgb("#FFFFFF"), "width": _pt(0), "dashStyle": "SOLID"}


def _cell_style(row: int) -> dict[str, Any]:
    top = _border(TABLE_HEADER_TOP_RULE, BLACK) if row == 0 else _border(TABLE_RULE, BLACK if row == 1 else GREY_RULE)
    bottom = _border(TABLE_RULE, BLACK) if row == 0 else _border(TABLE_RULE, GREY_RULE)
    return {
        "borderTop": top,
        "borderBottom": bottom,
        "borderLeft": _no_border(),
        "borderRight": _no_border(),
        "paddingTop": _pt(TABLE_CELL_PADDING),
        "paddingBottom": _pt(TABLE_CELL_PADDING),
        "paddingLeft": _pt(TABLE_CELL_PADDING),
        "paddingRight": _pt(TABLE_CELL_PADDING),
    }


_CELL_FIELDS = "borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight"


def _cell_differs(current: dict[str, Any], want: dict[str, Any]) -> bool:
    for side in ("borderLeft", "borderRight"):
        if _norm(current.get(side, {})).get("width"):
            return True
    return not all(_same(current.get(k, {}), v) for k, v in want.items() if k not in ("borderLeft", "borderRight"))


def _table_run_style(current: dict[str, Any], *, header: bool) -> dict[str, Any]:
    """The house text style for one run in a table cell.

    The header row is Plex Medium, never bold. In body rows a bold run (a row label) stays bold: setting a font
    family resets bold unless it is sent too, so ``bold`` is always part of the request. Google stores bold as weight
    400 with ``bold: true``.
    """
    if header:
        return {"weightedFontFamily": _font(TABLE_HEADER_WEIGHT), "fontSize": _pt(TABLE_FONT_SIZE), "bold": False}
    bold = bool(current.get("bold")) or current.get("weightedFontFamily", {}).get("weight", 400) >= 600
    return {"weightedFontFamily": _font(TABLE_BODY_WEIGHT), "fontSize": _pt(TABLE_FONT_SIZE), "bold": bold}


# Average advance of IBM Plex Sans at the table size, as a share of the font size (measured ~0.55 from a wrapped word; a little more so a
# word that is estimated to fit really does).
_CHAR_WIDTH = 0.57 * TABLE_FONT_SIZE
_MIN_COLUMN = 36.0  # pt


def _cell_text(cell: dict[str, Any]) -> str:
    return " ".join(_para_text(item["paragraph"]) for item in cell.get("content", []) if "paragraph" in item)


def column_widths(table: dict[str, Any], available: float) -> list[float] | None:
    """New column widths (pt) for a table whose columns would break a word, or None if every word already fits.

    Each column needs room for its longest word plus padding; what is left of ``available`` is shared in proportion
    to how much text each column holds. Widths someone set by hand are kept as long as no word breaks.
    """
    rows = table.get("tableRows", [])
    n = table.get("columns", max((len(r.get("tableCells", [])) for r in rows), default=0))
    if not n:
        return None
    longest = [0] * n
    volume = [0] * n
    for row in rows:
        for ci, cell in enumerate(row.get("tableCells", [])[:n]):
            text = _cell_text(cell)
            words = text.split()
            longest[ci] = max(longest[ci], max((len(w) for w in words), default=0))
            volume[ci] += len(text.strip())
    need = [max(_MIN_COLUMN, w * _CHAR_WIDTH + 2 * TABLE_CELL_PADDING + 2) for w in longest]
    props = table.get("tableStyle", {}).get("tableColumnProperties", [])
    current = [
        p.get("width", {}).get("magnitude") if p.get("widthType") == "FIXED_WIDTH" else None
        for p in (props + [{}] * n)[:n]
    ]
    fixed = sum(c for c in current if c)
    free = [i for i, c in enumerate(current) if not c]
    even = (available - fixed) / len(free) if free else 0
    have = [c or even for c in current]
    if all(h + 0.5 >= nd for h, nd in zip(have, need, strict=True)):
        return None
    spare = available - sum(need)
    if spare <= 0:
        return [round(available * nd / sum(need), 1) for nd in need]
    share = [max(v, 1) for v in volume]
    return [round(nd + spare * v / sum(share), 1) for nd, v in zip(need, share, strict=True)]


def _available_width(doc: dict[str, Any]) -> float:
    style = doc.get("documentStyle", {})
    page = style.get("pageSize", {}).get("width", {}).get("magnitude", 612)
    left = style.get("marginLeft", {}).get("magnitude", 72)
    right = style.get("marginRight", {}).get("magnitude", 72)
    return float(page - left - right)


def _width_requests(plan: Plan, element: dict[str, Any], available: float) -> None:
    widths = column_widths(element["table"], available)
    for ci, width in enumerate(widths or []):
        plan.add(
            "column width",
            {
                "updateTableColumnProperties": {
                    "tableStartLocation": {"index": element["startIndex"]},
                    "columnIndices": [ci],
                    "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": _pt(width)},
                    "fields": "widthType,width",
                }
            },
        )


def _callout_requests(plan: Plan, element: dict[str, Any], available: float = 468.0) -> None:
    """A one-column table is a callout: a bold Plex title row and a body that reads like the text around it.

    Its rows do not break across pages, so the box moves to the next page whole rather than splitting.
    """
    table = element["table"]
    loc = {"index": element["startIndex"]}
    props = table.get("tableStyle", {}).get("tableColumnProperties", [])
    if not props or not _same(props[0], {"widthType": "FIXED_WIDTH", "width": _pt(available)}):
        plan.add(
            "callout",
            {
                "updateTableColumnProperties": {
                    "tableStartLocation": loc,
                    "columnIndices": [0],
                    "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": _pt(available)},
                    "fields": "widthType,width",
                }
            },
        )
    rows = table.get("tableRows", [])
    for ri, row in enumerate(rows):
        frame = _border(CALLOUT_BORDER, SKY)
        want_cell = {
            "backgroundColor": rgb(CALLOUT_TITLE_FILL if ri == 0 else CALLOUT_BODY_FILL),
            "borderTop": frame,
            "borderBottom": frame,
            "borderLeft": frame,
            "borderRight": frame,
            **{f"padding{side}": _pt(CALLOUT_PADDING) for side in ("Top", "Bottom", "Left", "Right")},
        }
        if not row.get("tableRowStyle", {}).get("preventOverflow"):
            plan.add(
                "callout",
                {
                    "updateTableRowStyle": {
                        "tableStartLocation": loc,
                        "rowIndices": [ri],
                        "tableRowStyle": {"preventOverflow": True},
                        "fields": "preventOverflow",
                    }
                },
            )
        cell = row["tableCells"][0]
        if not _same(cell.get("tableCellStyle", {}), want_cell):
            plan.add(
                "callout",
                {
                    "updateTableCellStyle": {
                        "tableRange": {
                            "tableCellLocation": {"tableStartLocation": loc, "rowIndex": ri, "columnIndex": 0},
                            "rowSpan": 1,
                            "columnSpan": 1,
                        },
                        "tableCellStyle": want_cell,
                        "fields": "backgroundColor," + _CELL_FIELDS,
                    }
                },
            )
        content = cell.get("content", [])
        for i, item in enumerate(content):
            p = item.get("paragraph")
            if not p:
                continue
            runs = list(_runs(p))
            if not runs:
                continue
            start, end = runs[0]["startIndex"], runs[-1]["endIndex"]
            if ri == 0:
                want_text = {"weightedFontFamily": _font(400), "bold": True}
                for r in runs:
                    if not _same(r["textRun"].get("textStyle", {}), want_text):
                        _text_style(
                            plan,
                            "callout",
                            _range(r["startIndex"], r["endIndex"]),
                            want_text,
                            "weightedFontFamily,bold",
                        )
                _link_requests(plan, runs, None)
                want_para = {"spaceAbove": _pt(0), "spaceBelow": _pt(0), "lineSpacing": 100, "keepWithNext": True}
            else:
                nxt = content[i + 1] if i + 1 < len(content) else None
                _paragraph_requests(plan, p, nxt, list_end=LIST_END_SPACE_BELOW if nxt is not None else 0)
                _footnote_ref_requests(plan, p)
                if nxt is not None or "bullet" in p:
                    continue  # a list item's spacing is set above (0 for the last one)
                want_para = {"spaceBelow": _pt(0)}  # the cell padding is the bottom margin
            if not _same(p.get("paragraphStyle", {}), want_para):
                plan.add(
                    "callout",
                    {
                        "updateParagraphStyle": {
                            "range": _range(start, end),
                            "paragraphStyle": want_para,
                            "fields": ",".join(want_para),
                        }
                    },
                )


def _space_after_callout(plan: Plan, item: dict[str, Any]) -> None:
    p = item["paragraph"]
    runs = list(_runs(p))
    want = {"spaceAbove": _pt(CALLOUT_SPACE_AFTER)}
    if runs and not _same(p.get("paragraphStyle", {}), want):
        plan.add(
            "callout",
            {
                "updateParagraphStyle": {
                    "range": _range(runs[0]["startIndex"], runs[-1]["endIndex"]),
                    "paragraphStyle": want,
                    "fields": "spaceAbove",
                }
            },
        )


def _table_requests(plan: Plan, element: dict[str, Any], available: float = 468.0) -> None:
    table = element["table"]
    rows = table.get("tableRows", [])
    _width_requests(plan, element, available)
    for ri, row in enumerate(rows):
        want_cell = _cell_style(ri)
        if any(_cell_differs(c.get("tableCellStyle", {}), want_cell) for c in row.get("tableCells", [])):
            plan.add(
                "table rules",
                {
                    "updateTableCellStyle": {
                        "tableRange": {
                            "tableCellLocation": {
                                "tableStartLocation": {"index": element["startIndex"]},
                                "rowIndex": ri,
                                "columnIndex": 0,
                            },
                            "rowSpan": 1,
                            "columnSpan": table.get("columns", len(row.get("tableCells", []))),
                        },
                        "tableCellStyle": want_cell,
                        "fields": _CELL_FIELDS,
                    }
                },
            )
        want_para = {"spaceAbove": _pt(0), "spaceBelow": _pt(0), "lineSpacing": 100}
        for cell in row.get("tableCells", []):
            for item in cell.get("content", []):
                p = item.get("paragraph")
                if not p:
                    continue
                runs = list(_runs(p))
                if not runs:
                    continue
                start, end = runs[0]["startIndex"], runs[-1]["endIndex"]
                for r in runs:
                    ts = r["textRun"].get("textStyle", {})
                    want_text = _table_run_style(ts, header=ri == 0)
                    if not _same(ts, want_text):
                        _text_style(
                            plan,
                            "table text",
                            _range(r["startIndex"], r["endIndex"]),
                            want_text,
                            "weightedFontFamily,fontSize,bold",
                        )
                if not _same(p.get("paragraphStyle", {}), want_para):
                    plan.add(
                        "table spacing",
                        {
                            "updateParagraphStyle": {
                                "range": _range(start, end),
                                "paragraphStyle": want_para,
                                "fields": "spaceAbove,spaceBelow,lineSpacing",
                            }
                        },
                    )
                _link_requests(plan, runs, None)
                _footnote_ref_requests(plan, p)


def _footer_requests(plan: Plan, footer_id: str, footer: dict[str, Any]) -> None:
    """The house footer's font weights, which Word cannot carry: title SemiBold, page number Medium.

    Only a footer table of three cells whose first cell holds an image (the logo) is the house footer.
    """
    for item in footer.get("content", []):
        table = item.get("table", {})
        rows = table.get("tableRows", [])
        if table.get("columns") != 3 or len(rows) != 1:
            continue
        logo, title, page = rows[0]["tableCells"]
        if not any(
            "inlineObjectElement" in e for p in logo["content"] for e in p.get("paragraph", {}).get("elements", [])
        ):
            continue
        for cell, weight in ((title, FOOTER_TITLE_WEIGHT), (page, FOOTER_PAGE_WEIGHT)):
            for p in cell["content"]:
                for el in p.get("paragraph", {}).get("elements", []):
                    run = el.get("textRun") or el.get("autoText")
                    if run is None or run.get("content") == "\n":
                        continue
                    ts = run.get("textStyle", {})
                    if ts.get("weightedFontFamily", {}).get("weight") != weight or ts.get("bold"):
                        rng = _range(el.get("startIndex", 0), el["endIndex"], footer_id)
                        _text_style(
                            plan,
                            "footer",
                            rng,
                            {"weightedFontFamily": _font(weight), "bold": False},
                            "weightedFontFamily,bold",
                        )


def house_style_requests(doc: dict[str, Any], template: dict[str, dict[str, Any]]) -> Plan:
    """Every request needed to bring ``doc`` (a Docs API document) into house style. Pure: no network.

    ``template`` is :func:`template_named_styles`. Only what differs is requested, so a Doc already in house style
    gives an empty plan.
    """
    plan = Plan()
    _named_style_requests(plan, doc, template)
    content = doc.get("body", {}).get("content", [])
    for i, item in enumerate(content):
        if "paragraph" in item:
            nxt = content[i + 1] if i + 1 < len(content) else None
            _paragraph_requests(plan, item["paragraph"], nxt)
            prev = content[i - 1] if i else {}
            if prev.get("table", {}).get("columns") == 1:  # room between a callout and the text after it
                _space_after_callout(plan, item)
            _footnote_ref_requests(plan, item["paragraph"])
        elif "table" in item and item["table"].get("columns") == 1:
            _callout_requests(plan, item, _available_width(doc))
        elif "table" in item:
            _table_requests(plan, item, _available_width(doc))
    for note_id, note in doc.get("footnotes", {}).items():
        for item in note.get("content", []):
            if "paragraph" in item:
                _footnote_text_requests(plan, item["paragraph"], note_id)
    for footer_id, footer in doc.get("footers", {}).items():
        _footer_requests(plan, footer_id, footer)
    return plan


# ----------------------------------------------------------------------------------------------------------------
# Applying it
# ----------------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class StyleResult:
    applied: bool
    counts: dict[str, int]
    revision: str
    notes: tuple[str, ...] = ()

    @property
    def total(self) -> int:
        return sum(self.counts.values())


def _is_bullet_color(text_style: dict[str, Any]) -> bool:
    return _same(text_style.get("foregroundColor"), rgb(BULLET_COLOR))


def off_color_lists(doc: dict[str, Any]) -> int:
    """How many of the Doc's lists have a bullet or number that is not the house :data:`BULLET_COLOR`. Pure."""
    return sum(
        1
        for lst in doc.get("lists", {}).values()
        if not all(
            _is_bullet_color(level.get("textStyle", {}))
            for level in lst.get("listProperties", {}).get("nestingLevels", [])
        )
    )


_SUGGESTION_KEYS = ("suggestedInsertionIds", "suggestedDeletionIds")
# Elements a Word round trip turns into plain text or drops.
_NON_DOCX_ELEMENTS = {
    "person": "people chips",
    "richLink": "smart chips",
    "dateElement": "date chips",
    "equation": "equations",
}


def _walk(node: Any) -> Iterator[dict[str, Any]]:
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value)


def round_trip_blockers(doc: dict[str, Any], n_comments: int, n_tabs: int = 1) -> list[str]:
    """Why a Word round trip (export, re-import into the same Doc) would lose something. Pure; empty means safe.

    The import replaces the Doc's contents, so comments (open or resolved) and suggestions are dropped, a second
    tab would not come back, and chips and equations become text.
    """
    reasons = []
    if n_comments:
        reasons.append(f"{n_comments} comment thread(s)")
    if n_tabs > 1:
        reasons.append(f"{n_tabs} tabs")
    found: Counter[str] = Counter()
    for node in _walk(doc):
        if any(node.get(key) for key in _SUGGESTION_KEYS):
            found["suggested edits"] += 1
        for key, label in _NON_DOCX_ELEMENTS.items():
            if key in node:
                found[label] += 1
    reasons += [f"{n} {label}" for label, n in sorted(found.items())]
    return reasons


def doc_text(doc: dict[str, Any]) -> str:
    """The Doc's body and footnote text, in order, with runs of whitespace collapsed. Pure."""
    parts = [
        node["textRun"].get("content", "")
        for content in [doc.get("body", {}).get("content", [])]
        + [n.get("content", []) for _, n in sorted(doc.get("footnotes", {}).items())]
        for node in _walk(content)
        if "textRun" in node
    ]
    return re.sub(r"\s+", " ", "".join(parts)).strip()


DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _tab_count(ref: str) -> int:
    """How many tabs (child tabs included) the Doc has; :func:`lib.data.gdoc.get_document` sees only the first."""
    from lib.data import gdoc, gdrive

    nested = "tabProperties(tabId)"
    for _ in range(3):
        nested = f"tabProperties(tabId),childTabs({nested})"
    got = (
        gdoc.docs_service()
        .documents()
        .get(documentId=gdrive.file_id_from(ref), includeTabsContent=True, fields=f"tabs({nested})")
        .execute()
    )
    return sum(1 for node in _walk(got.get("tabs", [])) if "tabProperties" in node)


def _recolor_list_markers(ref: str, doc: dict[str, Any]) -> None:
    """Give an existing Doc SKY bullets by a Word round trip that keeps its file ID (and so its link).

    The Docs API cannot change list formatting, but Google keeps a marker color it imports from Word. So the Doc is
    exported to ``.docx``, :func:`color_list_markers` and :func:`plain_tables_for_google` patch it, and the patched
    file replaces the Doc's contents. Before that, it is imported as a temporary copy (trashed afterwards) whose text
    must match the Doc's exactly, and the Doc must still be at the revision that was exported. The caller checks
    :func:`round_trip_blockers` first.
    """
    from googleapiclient.http import MediaFileUpload

    from lib.data import gdoc, gdrive

    doc_id = gdrive.file_id_from(ref)
    with tempfile.TemporaryDirectory() as tmp:
        docx = gdrive.download(doc_id, Path(tmp) / f"zz-lists-{doc_id}.docx", format="docx")
        color_list_markers(docx)
        plain_tables_for_google(docx)
        copy = gdrive.upload_file(docx, "root", convert_to="doc")
        try:
            if doc_text(gdoc.get_document(copy.id)) != doc_text(doc):
                raise gdoc.DocError(
                    "List bullets NOT recolored: the text changed in a trial Word round trip, so the Doc was left "
                    "as it was. Color the bullets by hand in the Doc."
                )
        finally:
            gdrive.trash_file(copy.id)
        if gdoc.get_document(doc_id)["revisionId"] != doc["revisionId"]:
            raise gdoc.DocError("List bullets NOT recolored: the Doc changed while it was being checked. Run again.")
        media = MediaFileUpload(str(docx), mimetype=DOCX_MIME, resumable=True)
        gdrive.service().files().update(fileId=doc_id, media_body=media, supportsAllDrives=True).execute()


def apply_house_style(ref: str, *, dry_run: bool = False, lists: bool = True) -> StyleResult:
    """Bring a Google Doc into house style (see the module docstring).

    The formatting pass is one revision-checked batch and formatting only: no text is added, removed or moved, so
    comments and suggestions stay where they are. With ``lists`` (the default), bullets and numbers that are not
    SKY are recolored first by a Word round trip (:func:`_recolor_list_markers`), but only when
    :func:`round_trip_blockers` finds nothing it would lose; otherwise the result's ``notes`` say why they were
    left. With ``dry_run=True`` nothing changes and the result says what would.
    """
    from lib.data import gdoc, gdrive

    doc = gdoc.get_document(ref)
    counts: Counter[str] = Counter()
    notes: list[str] = []
    n_lists = off_color_lists(doc) if lists else 0
    if n_lists:
        blockers = round_trip_blockers(doc, len(gdoc.comments(ref)), _tab_count(ref))
        if blockers:
            notes.append(
                f"{n_lists} list(s) keep their bullet color: recoloring re-imports the Doc, which would lose "
                f"{', '.join(blockers)}. Color them by hand (select the list, then text color {BULLET_COLOR})."
            )
        else:
            counts["list markers (Word round trip)"] = n_lists
            if not dry_run:
                _recolor_list_markers(ref, doc)
                doc = gdoc.get_document(ref)
    plan = house_style_requests(doc, template_named_styles())
    counts.update(plan.counts)
    if plan.requests and not dry_run:
        gdoc._apply(gdrive.file_id_from(ref), doc["revisionId"], plan.requests)
    return StyleResult(bool(counts) and not dry_run, dict(counts), doc["revisionId"], tuple(notes))


_TABLE_STYLE = re.compile(r'<w:style\b[^>]*\bw:styleId="Table"[^>]*>.*?</w:style>', re.S)


def plain_tables_for_google(path_docx: str | Path) -> Path:
    """Strip the formatting from the Word "Table" style of a ``.docx`` (in place) before Google imports it.

    Google keeps an imported Word table style as a hidden baseline: the cells render in its font and rules, but the
    Docs API reports them as unset, and its first-row rule can drop bold from row labels. With a plain table style,
    :func:`apply_house_style` sets every table property explicitly, so the Doc reads back as it renders.
    """
    path = Path(path_docx)
    with zipfile.ZipFile(path) as src:
        items = [(item, src.read(item.filename)) for item in src.infolist()]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as dst:
        for item, data in items:
            if item.filename == "word/styles.xml":
                xml = data.decode("utf-8")
                m = _TABLE_STYLE.search(xml)
                if m:
                    plain = m.group(0)
                    for part in (r"<w:pPr>.*?</w:pPr>", r"<w:rPr>.*?</w:rPr>", r"<w:tblBorders>.*?</w:tblBorders>"):
                        plain = re.sub(part, "", plain, flags=re.S)
                    plain = re.sub(r"<w:tblStylePr\b.*?</w:tblStylePr>", "", plain, flags=re.S)
                    xml = xml.replace(m.group(0), plain)
                data = xml.encode("utf-8")
            dst.writestr(item, data)
    return path


_LIST_LEVEL = re.compile(r"<w:lvl\b.*?</w:lvl>", re.S)


def _color_level(level: str, color: str) -> str:
    """One ``<w:lvl>`` with its marker colored: into its ``<w:rPr>`` if it has one, else a new one at the end."""
    level = re.sub(r"<w:color\b[^>]*/>", "", level)
    tag = f'<w:color w:val="{color}"/>'
    if "</w:rPr>" in level:
        return level.replace("</w:rPr>", tag + "</w:rPr>", 1)
    return level.replace("</w:lvl>", f"<w:rPr>{tag}</w:rPr></w:lvl>")


def color_list_markers(path_docx: str | Path) -> Path:
    """Give every bullet and list number in a ``.docx`` the house :data:`BULLET_COLOR` (in place).

    The Docs API cannot change list formatting, but Google's importer keeps the marker color a Word list level
    carries, so :func:`lib.data.gdrive.create_doc` sets it here, before the upload. Pandoc writes its own
    ``numbering.xml`` (the reference doc's lists are not used), which is why this patches the output, not the model.
    """
    path = Path(path_docx)
    color = BULLET_COLOR.lstrip("#")
    with zipfile.ZipFile(path) as src:
        items = [(item, src.read(item.filename)) for item in src.infolist()]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as dst:
        for item, data in items:
            if item.filename == "word/numbering.xml":
                data = _LIST_LEVEL.sub(lambda m: _color_level(m.group(0), color), data.decode("utf-8")).encode("utf-8")
            dst.writestr(item, data)
    return path


_YAML_TITLE = re.compile(r"\A---\s*\n(?:.*\n)*?title:\s*[\"']?(.+?)[\"']?\s*\n(?:.*\n)*?---\s*\n")
_FENCE = re.compile(r"^\s*(```|~~~)")


def markdown_title(text: str) -> str | None:
    """A Markdown document's title: the YAML ``title:``, else the first ``#`` heading, without inline markup."""
    match = _YAML_TITLE.match(text)
    if match:
        title = match.group(1)
    else:
        in_fence, title = False, None
        for line in text.splitlines():
            if _FENCE.match(line):
                in_fence = not in_fence
            elif not in_fence and line.startswith("# "):
                title = line[2:]
                break
        if title is None:
            return None
    title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title)  # links keep their text
    title = re.sub(r"\s*\{[^}]*\}\s*$", "", title)  # pandoc attributes such as {#id}
    return re.sub(r"[*_`]", "", title).strip() or None


def fill_footer_title(path_docx: str | Path, title: str) -> Path:
    """Put ``title`` in place of :data:`FOOTER_TITLE_PLACEHOLDER` in a ``.docx``'s footers (in place)."""
    path = Path(path_docx)
    placeholder, value = (xml_escape(s).encode("utf-8") for s in (FOOTER_TITLE_PLACEHOLDER, title))
    with zipfile.ZipFile(path) as src:
        items = [(item, src.read(item.filename)) for item in src.infolist()]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as dst:
        for item, data in items:
            if re.fullmatch(r"word/footer\d*\.xml", item.filename):
                data = data.replace(placeholder, value)
            dst.writestr(item, data)
    return path


def restyle_docx(path_in: str | Path, path_out: str | Path) -> Path:
    """Put an existing Word file into house style by a round trip through Google Docs.

    The file is uploaded as a temporary Google Doc in My Drive, :func:`apply_house_style` runs on it, it is exported
    back to ``path_out`` as ``.docx``, and the temporary Doc is trashed. Tracked changes, comments and Word-only
    features do not survive the trip: use it for drafts, never for a filed document.
    """
    from lib.data import gdrive

    src, out = Path(path_in), Path(path_out)
    if not src.is_file():
        raise FileNotFoundError(src)
    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp) / f"zz-restyle-{src.stem}.docx"
        staged.write_bytes(src.read_bytes())
        temp_doc = gdrive.upload_file(staged, "root", convert_to="doc")
    try:
        apply_house_style(temp_doc.id)
        return gdrive.download(temp_doc.id, out, format="docx")
    finally:
        gdrive.service().files().update(fileId=temp_doc.id, body={"trashed": True}, supportsAllDrives=True).execute()


def _print_style_result(result: StyleResult) -> None:
    if not result.total:
        print(f"ALREADY IN HOUSE STYLE  nothing to change  [revision {result.revision}]")
    else:
        label = "CHANGED" if result.applied else "DRY RUN (nothing changed)"
        print(f"{label}  {result.total} change(s)  [revision {result.revision}]")
        for kind, n in sorted(result.counts.items()):
            print(f"  {n:4d}  {kind}")
    for note in result.notes:
        print(f"NOTE  {note}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apply Switchbox house style to a Google Doc or a Word file.")
    sub = parser.add_subparsers(dest="command", required=True)
    app = sub.add_parser("apply", help="bring a Google Doc into house style (formatting only, keeps comments)")
    app.add_argument("doc", help="Doc URL or ID")
    app.add_argument("--dry-run", action="store_true", help="show what would change and change nothing")
    app.add_argument(
        "--no-lists", action="store_true", help="leave bullet colors alone (skip the Word round trip that sets them)"
    )
    dx = sub.add_parser("docx", help="put a Word file into house style (round trip through Google Docs)")
    dx.add_argument("path_in", type=Path)
    dx.add_argument("path_out", type=Path)
    args = parser.parse_args(argv)

    from lib.data import gdoc

    try:
        if args.command == "apply":
            _print_style_result(apply_house_style(args.doc, dry_run=args.dry_run, lists=not args.no_lists))
        else:
            print(f"OK  {restyle_docx(args.path_in, args.path_out)}")
    except gdoc.DocError as exc:
        print(f"FAILED\n{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
