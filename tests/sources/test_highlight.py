"""Highlighting a passage on DocumentCloud: boxes from word positions, note reuse, refusals, link format.

The fixtures are DocumentCloud's own position JSON (``get_page_position_json``) for two pages, so nothing here
touches the network: PDF p. 14 of the Velez CT direct testimony (doc 28990671; lines 12-15 are "A. Cost causation
is a foundational principle ... be charged as though it does.") and PDF p. 20 of Lahtinen's 1997 scanned
testimony (doc 28990549; lines 3-9 begin "A. Plant related generation costs ...").
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from lib.sources import cli, highlight

FIXTURES = Path(__file__).parent / "fixtures"
VELEZ = json.loads((FIXTURES / "velez_28990671_p14.json").read_text())
LAHTINEN = json.loads((FIXTURES / "lahtinen_28990549_p20.json").read_text())
KEY = "velez_Docket260510Direct_2026"
SNAPSHOT = {
    KEY: "https://www.documentcloud.org/documents/28990671-docket-26-05-10-direct-testimony-of-juan-pablo-velez/"
}
QUOTE = "Cost causation is a foundational principle of sound rate design"


def text_of(words: list[dict], box: highlight.Box) -> str:
    return " ".join(
        w["text"] for w in words if box.x1 <= w["x1"] and w["x2"] <= box.x2 and box.y1 <= w["y1"] and w["y2"] <= box.y2
    )


def mutate(words: list[dict], changes: dict[str, str | None], column_x: float = 0.2) -> list[dict]:
    """Garble margin numbers as OCR does: rename some (``"12"`` to ``"2"``), drop others (None)."""
    out = []
    for w in copy.deepcopy(words):
        if w["x1"] < column_x and w["text"] in changes:
            if changes[w["text"]] is None:
                continue
            w["text"] = changes[w["text"]]
        out.append(w)
    return out


def test_lines_box_text_layer():
    box, share = highlight.compute_box(VELEZ, highlight.Target(KEY, 14, "12:12–15", lines=(12, 15)))
    text = text_of(VELEZ, box)
    assert share is None
    assert text.startswith("A. Cost causation is a foundational principle")
    assert text.endswith("be charged as though it does.")
    assert "Figure" not in text  # the caption at the top of the page is not in the box
    assert not text.split()[0].isdigit()  # margin numbers stay out of the box


def test_lines_box_scan_ocr():
    box, _ = highlight.compute_box(LAHTINEN, highlight.Target("lahtinen", 20, "3:3–9", lines=(3, 9)))
    text = text_of(LAHTINEN, box)
    assert text.startswith("A. Plant related generation costs")
    assert text.endswith("production plant costs are")


@pytest.mark.parametrize(
    ("words", "lines", "changes"),
    [
        (VELEZ, (12, 15), {"12": "2", "17": "7", "14": None}),
        (VELEZ, (12, 15), {"12": None, "13": "I3", "15": None}),
        (LAHTINEN, (3, 9), {"7": None, "17": "7", "3": "8"}),
    ],
)
def test_garbled_margin_numbers_still_resolve(words, lines, changes):
    clean, _ = highlight.compute_box(words, highlight.Target("k", 1, "x", lines=lines))
    garbled = mutate(words, changes)
    assert len(garbled) <= len(words)
    box, _ = highlight.compute_box(garbled, highlight.Target("k", 1, "x", lines=lines))
    assert box.iou(clean) > 0.95


LINES_12_13 = (
    "A. Cost causation is a foundational principle of sound rate design: a utility's costs should be borne by the "
    "customers on whose behalf the costs are incurred.[^7] In other words, if a customer's"
)
LINES_14_15 = (
    "usage causes a cost, that customer should be charged for it — and if it does not, they should not be charged "
    "as though it does."
)


def test_lines_box_is_checked_against_the_extract():
    box = highlight.box_for_lines(VELEZ, 12, 13)
    recall, precision = highlight.check_lines_box(VELEZ, box, LINES_12_13)
    assert recall == 1.0 and precision == 1.0
    # A box that slipped to the next lines no longer matches the extract's text for the cited ones.
    with pytest.raises(highlight.Refused, match="does not match these lines"):
        highlight.check_lines_box(VELEZ, highlight.box_for_lines(VELEZ, 14, 15), LINES_12_13)
    target = highlight.Target(KEY, 14, "12:14–15", lines=(14, 15), expect=LINES_12_13)
    with pytest.raises(highlight.Refused, match="--quote instead"):
        highlight.compute_box(VELEZ, target)


def test_no_margin_numbers_is_refused():
    body = [w for w in VELEZ if w["x1"] > 0.2]
    with pytest.raises(highlight.Refused, match="no margin line numbers"):
        highlight.box_for_lines(body, 12, 15)


def test_quote_mode_tolerates_a_mangled_word():
    words = copy.deepcopy(VELEZ)
    for w in words:
        if w["text"] == "foundational":
            w["text"] = "foundationa1"
    box, share = highlight.box_for_quote(words, QUOTE)
    assert share == pytest.approx(9 / 10)
    assert text_of(words, box).startswith("Cost causation is a foundationa1")  # the mangled word is inside the box
    clean, clean_share = highlight.box_for_quote(VELEZ, QUOTE)
    assert clean_share == 1.0
    assert box.iou(clean) > 0.9


def test_quote_box_leaves_out_margin_numbers():
    box, _ = highlight.box_for_quote(
        VELEZ, "A. Cost causation is a foundational principle of sound rate design: a utility's costs"
    )
    assert box.x1 > 0.1
    assert not any(
        w["text"].isdigit() and w["x1"] < 0.12 for w in VELEZ if box.x1 <= w["x1"] and box.y1 <= w["y1"] <= box.y2
    )


def test_weak_quote_is_refused():
    with pytest.raises(highlight.Refused, match=r"only .* of the quote's words match"):
        highlight.compute_box(
            VELEZ, highlight.Target(KEY, 14, "x", quote="Cost causation is a banana republic of unrelated words here")
        )
    with pytest.raises(highlight.Refused):
        highlight.box_for_quote(VELEZ, "zzzz qqqq")


# --- notes: reuse or create -----------------------------------------------------------------------------------


class FakeNotes:
    def __init__(self, existing):
        self.existing = list(existing)
        self.created: list[dict] = []

    def list(self):
        return iter(self.existing)

    def create(self, title, page_number, content="", access="private", x1=None, y1=None, x2=None, y2=None):
        note = SimpleNamespace(id=9001, title=title, page_number=page_number, access=access, x1=x1, y1=y1, x2=x2, y2=y2)
        self.created.append({"title": title, "page_number": page_number, "access": access, "content": content})
        return note


class FakeDoc:
    def __init__(self, words, existing=()):
        self.words = words
        self.notes = FakeNotes(existing)

    def get_page_position_json(self, page):
        self.asked = page
        return self.words


def note(box: highlight.Box, id=77, page_number=13, access="public"):
    return SimpleNamespace(id=id, page_number=page_number, access=access, x1=box.x1, y1=box.y1, x2=box.x2, y2=box.y2)


TARGET = highlight.Target(KEY, 14, "12:12–15", lines=(12, 15))


def test_creates_a_public_note_on_the_zero_based_page():
    doc = FakeDoc(VELEZ)
    result = highlight.highlight(doc, TARGET)
    assert doc.asked == 14  # position JSON is 1-based
    assert result.created and result.note_id == 9001
    assert doc.notes.created == [{"title": "12:12–15", "page_number": 13, "access": "public", "content": ""}]
    assert result.link == f"[12:12–15](https://pub.switch.box/{KEY}#p14/a9001)"


def test_title_option():
    doc = FakeDoc(VELEZ)
    highlight.highlight(doc, TARGET, title="Cost causation")
    assert doc.notes.created[0]["title"] == "Cost causation"


def test_reuses_an_overlapping_note():
    box, _ = highlight.compute_box(VELEZ, TARGET)
    nudged = highlight.Box(box.x1 + 0.003, box.y1 + 0.002, box.x2 - 0.004, box.y2)
    doc = FakeDoc(VELEZ, [note(nudged, id=2838700)])
    result = highlight.highlight(doc, TARGET)
    assert not result.created and result.note_id == 2838700
    assert doc.notes.created == []
    assert result.link == f"[12:12–15](https://pub.switch.box/{KEY}#p14/a2838700)"


@pytest.mark.parametrize(
    "other",
    [
        {"page_number": 12},  # same box, another page
        {"access": "private"},  # readers couldn't open it
        {"shift": 0.05},  # a different passage
    ],
)
def test_does_not_reuse_other_notes(other):
    box, _ = highlight.compute_box(VELEZ, TARGET)
    moved = highlight.Box(box.x1, box.y1 + other.get("shift", 0), box.x2, box.y2 + other.get("shift", 0))
    existing = note(moved, **{k: v for k, v in other.items() if k != "shift"})
    doc = FakeDoc(VELEZ, [existing])
    assert highlight.highlight(doc, TARGET).created


def test_dry_run_writes_nothing():
    doc = FakeDoc(VELEZ)
    result = highlight.highlight(doc, TARGET, dry_run=True)
    assert result.note_id is None and doc.notes.created == []
    assert result.link == f"[12:12–15](https://pub.switch.box/{KEY}#p14)"


def test_refusal_carries_the_page_for_the_fallback_link():
    with pytest.raises(highlight.Refused) as e:
        highlight.highlight(FakeDoc([w for w in VELEZ if w["x1"] > 0.2]), TARGET)
    assert e.value.page == 14


# --- resolving the request from an extract ----------------------------------------------------------------------

EXTRACT = """---
citekey: velez_Docket260510Direct_2026
citation_scheme: page_line
---

[PDF p. 14 | printed p. 12]

{12} A. Cost causation is a foundational principle of sound rate design: a utility's costs
{13} should be reflected in rates.

[PDF p. 15 | printed p. 13]

{1} Next page begins here with a different sentence entirely.
"""


def test_lines_resolve_printed_page_to_pdf_page():
    t = highlight.resolve_lines(EXTRACT, KEY, "12:12-15")
    assert (t.pdf_page, t.lines, t.label) == (14, (12, 15), "12:12–15")
    assert highlight.resolve_lines(EXTRACT, KEY, "12:13").label == "12:13"


@pytest.mark.parametrize(
    ("spec", "reason", "page"),
    [
        ("12:12-13:3", "crosses a page break", 14),
        ("99:1-2", "not in the extract's page markers", None),
        ("twelve", "--lines wants", None),
        ("12:9-3", "backwards", None),
    ],
)
def test_lines_refusals(spec, reason, page):
    with pytest.raises(highlight.Refused, match=reason) as e:
        highlight.resolve_lines(EXTRACT, KEY, spec)
    assert e.value.page == page


def test_range_across_pages_is_one_target_per_page():
    first, second = highlight.resolve_line_targets(EXTRACT, KEY, "12:12-13:3")
    assert (first.pdf_page, first.lines, first.label) == (14, (12, 13), "12:12–13:3")
    assert (second.pdf_page, second.lines, second.label) == (15, (1, 3), "13:1–3")
    assert [t.label for t in highlight.resolve_line_targets(EXTRACT, KEY, "12:12-15")] == ["12:12–15"]


REPEATED = """---
citekey: dauphinais_Docket260510Rebuttal_2026
citation_scheme: page_line
---

[PDF p. 3 | printed p. 1]

{1} Testimony page one.

[PDF p. 4 | printed p. 2]

{1} Testimony page two.

[PDF p. 9 | printed p. 1]

{1} Attachment page one, numbered again from 1.

[PDF p. 10 | printed p. 2]

{1} Attachment page two.
"""


def test_pdf_page_names_a_printed_page_the_filing_repeats():
    with pytest.raises(highlight.Refused, match="several PDF pages"):
        highlight.resolve_line_targets(REPEATED, "d", "1:1")
    assert highlight.resolve_line_targets(REPEATED, "d", "1:1", pdf_page=9)[0].pdf_page == 9
    assert [t.pdf_page for t in highlight.resolve_line_targets(REPEATED, "d", "1:1-2:1", pdf_page=3)] == [3, 4]
    with pytest.raises(highlight.Refused, match="prints page 2, not 1"):
        highlight.resolve_line_targets(REPEATED, "d", "1:1", pdf_page=4)


def test_quote_resolves_page_and_lines():
    t = highlight.resolve_quote(EXTRACT, KEY, "foundational principle of sound rate design")
    assert (t.pdf_page, t.label) == (14, "12:12")
    assert highlight.resolve_quote(EXTRACT, KEY, "design: a utility's costs should be reflected").label == "12:12–13"


def test_quote_across_pages_or_missing_is_refused():
    with pytest.raises(highlight.Refused, match="crosses a page break") as e:
        highlight.resolve_quote(EXTRACT, KEY, "should be reflected in rates. Next page begins here")
    assert e.value.page == 14
    with pytest.raises(highlight.Refused, match="not found"):
        highlight.resolve_quote(EXTRACT, KEY, "no such words")


def test_non_testimony_label_is_the_page():
    text = (
        "---\ncitekey: dc_Order_2024\n---\n\n[PDF p. 5 | printed p. 283]\n\nThe Commission finds that rates are just.\n"
    )
    t = highlight.resolve_quote(text, "dc_Order_2024", "Commission finds that rates are just")
    assert (t.pdf_page, t.label) == (5, "283")
    assert highlight.default_title("283") == "p. 283"


def test_documentcloud_id_and_snapshot_entry():
    assert highlight.documentcloud_id(SNAPSHOT[KEY]) == 28990671
    assert highlight.documentcloud_id("https://drive.google.com/file/d/1/view") is None
    assert highlight.snapshot_entry(KEY, SNAPSHOT) == (SNAPSHOT[KEY], 28990671)
    assert highlight.snapshot_entry("drive_Thing_2020", SNAPSHOT) is None


def test_cite_page_link_only_for_documentcloud_sources():
    hit = cli.pagelines.cite(EXTRACT, "foundational principle")[0]
    assert highlight.cite_page_link(EXTRACT, hit, KEY, SNAPSHOT) == f"[12](https://pub.switch.box/{KEY}#p14)"
    assert highlight.cite_page_link(EXTRACT, hit, KEY, {}) is None
    plain = "---\ncitekey: dc_Order_2024\n---\n\n[PDF p. 5 | printed p. 283]\n\nThe Commission finds.\n"
    hit = cli.pagelines.cite(plain, "Commission finds")[0]
    assert highlight.cite_page_link(plain, hit, "dc_Order_2024", {"dc_Order_2024": SNAPSHOT[KEY]}) == (
        "[p. 283](https://pub.switch.box/dc_Order_2024#p5)"
    )


# --- the command -----------------------------------------------------------------------------------------------


def run_cli(monkeypatch, tmp_path, capsys, args, doc=None, snapshot=SNAPSHOT):
    path = tmp_path / "extract.md"
    path.write_text(EXTRACT, encoding="utf-8")
    monkeypatch.setattr(highlight, "load_snapshot", lambda *a, **k: snapshot)
    fake = SimpleNamespace(documents=SimpleNamespace(get=lambda doc_id: doc))
    monkeypatch.setattr("lib.sources.documentcloud.client", lambda: fake)
    code = cli.main(["highlight", str(path), *args])
    out = capsys.readouterr()
    return code, out.out, out.err


def test_command_prints_the_linked_pinpoint(monkeypatch, tmp_path, capsys):
    doc = FakeDoc(VELEZ)
    code, out, _ = run_cli(monkeypatch, tmp_path, capsys, ["--lines", "12:12-15"], doc)
    assert code == 0
    assert out.strip() == f"[12:12–15](https://pub.switch.box/{KEY}#p14/a9001)"


def test_command_refuses_with_the_page_link(monkeypatch, tmp_path, capsys):
    code, out, err = run_cli(monkeypatch, tmp_path, capsys, ["--lines", "12:12-15"], FakeDoc([]))
    assert code == 1 and out == ""
    assert "no word positions" in err
    assert f"[PDF p. 14](https://pub.switch.box/{KEY}#p14)" in err


def test_command_boxes_every_page_of_a_range_and_links_the_first(monkeypatch, tmp_path, capsys):
    # The fake document serves one page's words for every page, so the text check cannot pass on page 15.
    monkeypatch.setattr(highlight, "check_lines_box", lambda *a: (1.0, 1.0))
    doc = FakeDoc(VELEZ)
    code, out, err = run_cli(monkeypatch, tmp_path, capsys, ["--lines", "12:12-13:3"], doc)
    assert code == 0
    assert [n["page_number"] for n in doc.notes.created] == [13, 14]  # PDF pp. 14 and 15, counted from 0
    assert [n["title"] for n in doc.notes.created] == ["12:12–13:3", "13:1–3"]
    assert out.strip() == f"[12:12–13:3](https://pub.switch.box/{KEY}#p14/a9001)"
    assert err.count("created note") == 2


def test_command_refuses_a_source_not_on_documentcloud(monkeypatch, tmp_path, capsys):
    code, out, err = run_cli(monkeypatch, tmp_path, capsys, ["--lines", "12:12-15"], FakeDoc(VELEZ), snapshot={})
    assert code == 1 and out == ""
    assert "not on DocumentCloud" in err


def test_command_dry_run(monkeypatch, tmp_path, capsys):
    doc = FakeDoc(VELEZ)
    code, out, _ = run_cli(monkeypatch, tmp_path, capsys, ["--quote", QUOTE, "--dry-run"], doc)
    assert code == 0 and doc.notes.created == []
    assert out.startswith("dry run: would create a note")
