"""Switchbox house style: the Google Doc formatting pass, column widths, the Word reference doc and create_doc wiring."""

from __future__ import annotations

import re
import subprocess
import zipfile
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest

from lib.data import gdoc, gdrive
from lib.data import house_style as hs
from lib.just.templates import build_switchbox_doc as build

PLEX = {"fontFamily": "IBM Plex Sans", "weight": 400}

TEMPLATE: dict[str, dict[str, Any]] = {
    "NORMAL_TEXT": {
        "namedStyleType": "NORMAL_TEXT",
        "textStyle": {
            "weightedFontFamily": {"fontFamily": "Lora", "weight": 500},
            "fontSize": {"magnitude": 11, "unit": "PT"},
        },
        "paragraphStyle": {
            "namedStyleType": "NORMAL_TEXT",
            "spaceBelow": {"magnitude": 12, "unit": "PT"},
            "lineSpacing": 120,
        },
    },
    "HEADING_1": {
        "namedStyleType": "HEADING_1",
        "textStyle": {"weightedFontFamily": PLEX, "fontSize": {"magnitude": 24, "unit": "PT"}, "bold": True},
        "paragraphStyle": {"namedStyleType": "HEADING_1", "headingId": "h.x", "keepWithNext": True},
    },
    "HEADING_5": {
        "namedStyleType": "HEADING_5",
        "textStyle": {"weightedFontFamily": PLEX, "bold": True, "foregroundColor": hs.rgb("#999999")},
        "paragraphStyle": {"namedStyleType": "HEADING_5", "spaceAbove": {"magnitude": 6, "unit": "PT"}},
    },
}

# What a Doc in house style carries: the template plus the house overrides (Heading 5 at 10 pt).
HOUSE = hs.with_house_overrides(TEMPLATE)


def run(text, start, **style):
    return {"startIndex": start, "endIndex": start + len(text), "textRun": {"content": text, "textStyle": style}}


def para(runs, style="NORMAL_TEXT", **extra):
    return {
        "startIndex": runs[0]["startIndex"],
        "endIndex": runs[-1]["endIndex"],
        "paragraph": {"paragraphStyle": {"namedStyleType": style}, "elements": runs, **extra},
    }


def cell(text, start, **style):
    p = para([run(text + "\n", start, **style)])
    return {"startIndex": start - 1, "endIndex": start + len(text) + 1, "content": [p], "tableCellStyle": {}}


def table(start, rows, widths=None):
    cols = len(rows[0])
    props = [{"widthType": "FIXED_WIDTH", "width": {"magnitude": w, "unit": "PT"}} for w in widths] if widths else []
    return {
        "startIndex": start,
        "table": {
            "rows": len(rows),
            "columns": cols,
            "tableStyle": {"tableColumnProperties": props},
            "tableRows": [{"tableCells": cells} for cells in rows],
        },
    }


def doc_with(content, named=None, footnotes=None):
    return {
        "revisionId": "rev1",
        "namedStyles": {"styles": named if named is not None else []},
        "documentStyle": {
            "pageSize": {"width": {"magnitude": 612}},
            "marginLeft": {"magnitude": 72},
            "marginRight": {"magnitude": 72},
        },
        "body": {"content": content},
        "footnotes": footnotes or {},
    }


def kinds(plan):
    return dict(plan.counts)


def find(plan, key):
    return [r[key] for r in plan.requests if key in r]


# --- named styles ----------------------------------------------------------------------------------------------


def test_named_styles_are_copied_from_the_template_without_read_only_fields():
    plan = hs.house_style_requests(doc_with([]), TEMPLATE)
    named = {r["namedStyle"]["namedStyleType"]: r for r in find(plan, "updateNamedStyle")}
    assert set(named) == {"NORMAL_TEXT", "HEADING_1", "HEADING_5"}
    h1 = named["HEADING_1"]
    assert h1["fields"] == "namedStyleType,textStyle,paragraphStyle"
    assert h1["namedStyle"]["textStyle"]["weightedFontFamily"]["fontFamily"] == "IBM Plex Sans"
    assert "headingId" not in h1["namedStyle"]["paragraphStyle"]
    assert "namedStyleType" not in h1["namedStyle"]["paragraphStyle"]


def test_named_styles_already_matching_send_nothing_even_when_google_omits_false():
    current = [dict(s) for s in HOUSE.values()]
    # Google stores "bold: False" by leaving it out.
    current[0] = {**current[0], "textStyle": {k: v for k, v in current[0]["textStyle"].items() if k != "bold"}}
    plan = hs.house_style_requests(doc_with([], named=current), {**TEMPLATE})
    assert find(plan, "updateNamedStyle") == []


# --- paragraphs ------------------------------------------------------------------------------------------------


def test_links_caption_leads_and_source_lines_get_house_formatting():
    content = [
        para([run("Table 1: Peaks by feeder\n", 1)], "HEADING_5"),
        para([run("See ", 26), run("the map", 30, link={"url": "https://x"}), run(".\n", 37)]),
        para([run("Source: Eversource filing.\n", 39)]),
    ]
    plan = hs.house_style_requests(doc_with(content, named=list(HOUSE.values())), TEMPLATE)
    assert kinds(plan) == {"caption lead": 1, "link": 1, "source line": 1}
    lead, link, source = find(plan, "updateTextStyle")
    assert lead["range"] == {"startIndex": 1, "endIndex": 9}  # "Table 1:"
    assert lead["textStyle"] == {"foregroundColor": hs.rgb(hs.CARROT)}
    assert link["range"] == {"startIndex": 30, "endIndex": 37} and link["textStyle"]["underline"] is True
    assert source["textStyle"]["fontSize"]["magnitude"] == hs.SOURCE_FONT_SIZE
    assert source["textStyle"]["weightedFontFamily"]["fontFamily"] == "IBM Plex Sans"


def test_a_styled_source_line_with_a_link_sends_nothing():
    src = {"weightedFontFamily": PLEX, "fontSize": {"magnitude": hs.SOURCE_FONT_SIZE, "unit": "PT"}}
    grey = {**src, "foregroundColor": hs.rgb(hs.GREY_RULE)}
    link = {**src, "foregroundColor": hs.rgb(hs.MIDNIGHT_LIGHT), "underline": True, "link": {"url": "https://x"}}
    content = [para([run("Source: ", 1, **grey), run("filing", 9, **link), run(".\n", 15, **grey)])]
    assert hs.house_style_requests(doc_with(content, named=list(HOUSE.values())), TEMPLATE).requests == []


def test_a_heading_5_that_is_not_a_numbered_title_keeps_its_color():
    content = [para([run("Caption without a number\n", 1)], "HEADING_5")]
    plan = hs.house_style_requests(doc_with(content, named=list(HOUSE.values())), TEMPLATE)
    assert plan.requests == []


def test_one_off_fonts_in_body_text_are_cleared_so_the_named_style_shows():
    content = [para([run("Plain ", 1), run("Arial bit\n", 7, weightedFontFamily={"fontFamily": "Arial"})])]
    plan = hs.house_style_requests(doc_with(content, named=list(HOUSE.values())), TEMPLATE)
    (clear,) = find(plan, "updateTextStyle")
    assert clear == {
        "range": {"startIndex": 7, "endIndex": 17},
        "textStyle": {},
        "fields": "weightedFontFamily,fontSize",
    }


def test_a_bare_paragraph_mark_keeps_its_font():
    content = [para([run("Text", 1), run("\n", 5, weightedFontFamily=PLEX)])]
    assert hs.house_style_requests(doc_with(content, named=list(HOUSE.values())), TEMPLATE).requests == []


def test_list_items_get_6pt_and_the_last_item_12pt():
    bullet = {"bullet": {"listId": "L1"}}
    content = [
        para([run("One\n", 1)], **bullet),
        para([run("Two\n", 5)], **bullet),
        para([run("After\n", 9)]),
    ]
    plan = hs.house_style_requests(doc_with(content, named=list(HOUSE.values())), TEMPLATE)
    spacing = [r["paragraphStyle"]["spaceBelow"]["magnitude"] for r in find(plan, "updateParagraphStyle")]
    assert spacing == [hs.LIST_ITEM_SPACE_BELOW, hs.LIST_END_SPACE_BELOW]


def test_captions_are_10pt_through_heading_5():
    assert HOUSE["HEADING_5"]["textStyle"]["fontSize"]["magnitude"] == hs.CAPTION_FONT_SIZE == 10
    plan = hs.house_style_requests(doc_with([], named=list(TEMPLATE.values())), TEMPLATE)
    (named,) = find(plan, "updateNamedStyle")
    assert named["namedStyle"]["namedStyleType"] == "HEADING_5"
    assert named["namedStyle"]["textStyle"]["fontSize"]["magnitude"] == 10


def test_footnote_text_is_8pt_grey_and_compact():
    note = {"content": [para([run("A note ", 1), run("link", 8, link={"url": "https://x"}), run(".\n", 12)])]}
    plan = hs.house_style_requests(doc_with([], named=list(HOUSE.values()), footnotes={"f1": note}), TEMPLATE)
    text = [r for r in find(plan, "updateTextStyle") if "fontSize" in r["textStyle"]]
    assert len(text) == 3 and all(r["range"]["segmentId"] == "f1" for r in text)
    assert all(r["textStyle"]["fontSize"]["magnitude"] == hs.FOOTNOTE_FONT_SIZE == 8 for r in text)
    colors = [r["textStyle"]["foregroundColor"] for r in text]
    assert colors == [hs.rgb(hs.FOOTNOTE_COLOR), hs.rgb(hs.SKY), hs.rgb(hs.FOOTNOTE_COLOR)]  # links are SKY
    assert all(r["textStyle"]["weightedFontFamily"]["fontFamily"] == "IBM Plex Sans" for r in text)
    assert text[1]["textStyle"]["underline"] is False
    (spacing,) = find(plan, "updateParagraphStyle")
    assert spacing["range"]["segmentId"] == "f1"
    assert spacing["paragraphStyle"]["spaceBelow"]["magnitude"] == hs.FOOTNOTE_SPACE_BELOW
    assert spacing["paragraphStyle"]["lineSpacing"] == 100


def test_footnote_numbers_are_carrot_semibold():
    ref = {"startIndex": 6, "endIndex": 7, "footnoteReference": {"footnoteId": "f1", "textStyle": {}}}
    p = para([run("Text.", 1)])
    p["paragraph"]["elements"].append(ref)
    plan = hs.house_style_requests(doc_with([p], named=list(HOUSE.values())), TEMPLATE)
    (fn,) = find(plan, "updateTextStyle")
    assert fn["range"] == {"startIndex": 6, "endIndex": 7}
    assert fn["textStyle"]["weightedFontFamily"]["weight"] == hs.FOOTNOTE_REF_WEIGHT


# --- tables ----------------------------------------------------------------------------------------------------


def a_table():
    return table(
        10,
        [
            [cell("Field", 12), cell("Meaning", 19)],
            [cell("Rating", 29, bold=True), cell("How big the pipe is", 37)],
        ],
        widths=[100, 368],
    )


def test_tables_get_rules_plex_text_and_tight_spacing_and_row_labels_stay_bold():
    plan = hs.house_style_requests(doc_with([a_table()], named=list(HOUSE.values())), TEMPLATE)
    rules = find(plan, "updateTableCellStyle")
    assert [r["tableRange"]["tableCellLocation"]["rowIndex"] for r in rules] == [0, 1]
    header = rules[0]["tableCellStyle"]
    assert header["borderTop"]["width"]["magnitude"] == hs.TABLE_HEADER_TOP_RULE
    assert header["borderBottom"]["width"]["magnitude"] == hs.TABLE_RULE
    assert rules[1]["tableCellStyle"]["borderBottom"]["color"] == hs.rgb(hs.GREY_RULE)
    assert header["borderLeft"]["width"]["magnitude"] == 0
    texts = {r["range"]["startIndex"]: r["textStyle"] for r in find(plan, "updateTextStyle")}
    assert texts[12]["weightedFontFamily"]["weight"] == hs.TABLE_HEADER_WEIGHT and texts[12]["bold"] is False
    assert texts[29]["bold"] is True and texts[29]["fontSize"]["magnitude"] == hs.TABLE_FONT_SIZE
    assert texts[37]["bold"] is False
    assert all(r["paragraphStyle"]["spaceBelow"]["magnitude"] == 0 for r in find(plan, "updateParagraphStyle"))


def test_a_doc_already_in_house_style_gives_an_empty_plan():
    plan = hs.house_style_requests(doc_with([a_table()], named=list(HOUSE.values())), TEMPLATE)
    styled = doc_with([a_table()], named=list(HOUSE.values()))
    t = styled["body"]["content"][0]["table"]
    for ri, row in enumerate(t["tableRows"]):
        for c in row["tableCells"]:
            c["tableCellStyle"] = hs._cell_style(ri)
            p = c["content"][0]["paragraph"]
            p["paragraphStyle"].update({"spaceAbove": {"unit": "PT"}, "spaceBelow": {"unit": "PT"}, "lineSpacing": 100})
            r = p["elements"][0]["textRun"]
            r["textStyle"] = hs._table_run_style(r["textStyle"], header=ri == 0)
            if r["textStyle"]["bold"] is False:
                del r["textStyle"]["bold"]  # how Google returns it
    assert plan.requests  # the unstyled table needed work
    assert hs.house_style_requests(styled, TEMPLATE).requests == []


def test_column_widths_change_only_when_a_word_would_break():
    fits = a_table()["table"]
    assert hs.column_widths(fits, 468) is None
    narrow = table(
        10, [[cell("Substation", 12), cell("Residential", 24)], [cell("S-01", 37), cell("12,900", 43)]], widths=[30, 30]
    )
    widths = hs.column_widths(narrow["table"], 468)
    assert widths is not None and abs(sum(widths) - 468) < 1
    assert all(w >= len("Residential") * hs._CHAR_WIDTH for w in widths)


def test_column_widths_are_sent_as_fixed_widths():
    narrow = table(10, [[cell("Substation", 12), cell("Residential", 24)]], widths=[30, 30])
    plan = hs.house_style_requests(doc_with([narrow], named=list(HOUSE.values())), TEMPLATE)
    cols = find(plan, "updateTableColumnProperties")
    assert [c["columnIndices"] for c in cols] == [[0], [1]]
    assert cols[0]["tableColumnProperties"]["widthType"] == "FIXED_WIDTH"


# --- applying --------------------------------------------------------------------------------------------------


def test_apply_sends_one_revision_checked_batch_and_dry_run_sends_none(monkeypatch):
    doc = doc_with([para([run("Source: x\n", 1)])], named=list(HOUSE.values()))
    svc = MagicMock()
    svc.documents.return_value.get.return_value.execute.return_value = doc
    monkeypatch.setattr(gdoc, "docs_service", lambda: svc)
    monkeypatch.setattr(hs, "template_named_styles", lambda: TEMPLATE)
    dry = hs.apply_house_style("DOC1", dry_run=True)
    assert dry.counts == {"source line": 1} and not dry.applied
    svc.documents.return_value.batchUpdate.assert_not_called()
    done = hs.apply_house_style("DOC1")
    assert done.applied
    body = svc.documents.return_value.batchUpdate.call_args.kwargs["body"]
    assert body["writeControl"] == {"requiredRevisionId": "rev1"}


# --- list marker color (Word round trip) -----------------------------------------------------------------------


def a_list(*colors):
    levels = [{"textStyle": {"foregroundColor": hs.rgb(c)} if c else {}} for c in colors]
    return {"listProperties": {"nestingLevels": levels}}


def test_off_color_lists_counts_lists_with_any_level_not_sky():
    doc = doc_with([])
    doc["lists"] = {"a": a_list(hs.SKY, hs.SKY), "b": a_list(hs.SKY, None), "c": a_list("#000000")}
    assert hs.off_color_lists(doc) == 2


def test_round_trip_blockers_name_what_a_reimport_would_lose():
    clean = doc_with([para([run("Plain text\n", 1)])])
    assert hs.round_trip_blockers(clean, 0) == []
    chip = {"startIndex": 1, "endIndex": 2, "person": {"personProperties": {"email": "x@y.z"}}}
    suggested = {**run("new\n", 2), "suggestedInsertionIds": ["s1"]}
    risky = doc_with([para([chip, suggested])])
    assert hs.round_trip_blockers(risky, 2, n_tabs=3) == [
        "2 comment thread(s)",
        "3 tabs",
        "1 people chips",
        "1 suggested edits",
    ]


def test_doc_text_covers_body_tables_and_footnotes_with_whitespace_collapsed():
    doc = doc_with(
        [para([run("Intro  text\n", 1)]), table(20, [[cell("A", 22), cell("B", 25)]])],
        footnotes={"f1": {"content": [para([run(" A note.\n", 1)])]}},
    )
    assert hs.doc_text(doc) == "Intro text A B A note."


def _list_doc(monkeypatch, n_comments):
    doc = doc_with([], named=list(HOUSE.values()))
    doc["lists"] = {"a": a_list(None)}
    monkeypatch.setattr(gdoc, "get_document", lambda ref: doc)
    monkeypatch.setattr(gdoc, "comments", lambda ref: [object()] * n_comments)
    monkeypatch.setattr(hs, "_tab_count", lambda ref: 1)
    monkeypatch.setattr(hs, "template_named_styles", lambda: TEMPLATE)
    recolored: list[str] = []
    monkeypatch.setattr(hs, "_recolor_list_markers", lambda ref, d: recolored.append(ref))
    return recolored


def test_apply_recolors_off_color_lists_when_nothing_would_be_lost(monkeypatch):
    recolored = _list_doc(monkeypatch, n_comments=0)
    dry = hs.apply_house_style("DOC1", dry_run=True)
    assert dry.counts == {"list markers (Word round trip)": 1} and not dry.applied and recolored == []
    done = hs.apply_house_style("DOC1")
    assert done.applied and recolored == ["DOC1"] and done.notes == ()
    assert hs.apply_house_style("DOC1", lists=False).counts == {}


def test_apply_leaves_lists_and_says_why_when_the_doc_has_comments(monkeypatch):
    recolored = _list_doc(monkeypatch, n_comments=1)
    result = hs.apply_house_style("DOC1")
    assert recolored == [] and result.counts == {}
    assert len(result.notes) == 1 and "1 comment thread(s)" in result.notes[0]


# --- Word ------------------------------------------------------------------------------------------------------


def test_word_styles_come_from_the_template_and_the_house_constants():
    styles = build.house_styles(TEMPLATE)
    assert (
        'w:ascii="Lora"' in styles["Normal"]
        and 'w:after="240"' in styles["Normal"]
        and 'w:line="288"' in styles["Normal"]
    )
    assert 'w:ascii="IBM Plex Sans"' in styles["Heading1"] and "<w:b/>" in styles["Heading1"]
    assert 'w:val="999999"' in styles["Heading5"]
    assert 'w:val="0B6082"' in styles["Hyperlink"] and "<w:u " in styles["Hyperlink"]
    assert 'w:val="FC9706"' in styles["CaptionLead"] and 'w:val="FC9706"' in styles["FootnoteReference"]
    assert 'w:sz w:val="16"' in styles["Source"]  # 8 pt
    assert 'w:sz w:val="20"' in styles["Heading5"]  # captions 10 pt, the house override
    assert (
        'w:ascii="IBM Plex Sans"' in styles["FootnoteText"]
        and 'w:sz w:val="16"' in styles["FootnoteText"]
        and 'w:val="999999"' in styles["FootnoteText"]
    )
    assert 'w:sz="18"' in styles["Table"] and "insideH" in styles["Table"]


def test_patching_replaces_existing_styles_and_adds_new_ones():
    xml = (
        '<w:styles><w:docDefaults><w:rPr><w:rFonts w:asciiTheme="minorHAnsi"/></w:rPr></w:docDefaults>'
        '<w:style w:type="table" w:styleId="Table"><w:name w:val="Table"/></w:style></w:styles>'
    )
    out = build.patch_styles_xml(
        xml, {"Table": '<w:style w:styleId="Table">NEW</w:style>', "Source": '<w:style w:styleId="Source"/>'}
    )
    assert "NEW" in out and out.count('w:styleId="Table"') == 1 and 'w:styleId="Source"' in out
    assert 'w:ascii="Lora"' in out and "minorHAnsi" not in out


def test_committed_reference_doc_is_small_and_has_the_house_styles():
    assert hs.REFERENCE_DOCX.is_file() and hs.REFERENCE_DOCX.stat().st_size < 600_000
    with zipfile.ZipFile(hs.REFERENCE_DOCX) as z:
        styles = z.read("word/styles.xml").decode()
    for style_id in ("CaptionLead", "Source", "Hyperlink", "FootnoteReference", "Table"):
        assert f'w:styleId="{style_id}"' in styles
    assert "Lora" in styles and "IBM Plex Sans" in styles


def test_plain_tables_for_google_strips_the_table_style_formatting(tmp_path):
    path = tmp_path / "x.docx"
    path.write_bytes(hs.REFERENCE_DOCX.read_bytes())
    hs.plain_tables_for_google(path)
    with zipfile.ZipFile(path) as z:
        styles = z.read("word/styles.xml").decode()
    match = re.search(r'<w:style\b[^>]*w:styleId="Table".*?</w:style>', styles, re.S)
    assert match is not None
    table_style = match.group(0)
    assert "<w:rPr>" not in table_style and "tblBorders" not in table_style and "tblStylePr" not in table_style
    assert 'w:styleId="CaptionLead"' in styles  # everything else is untouched


def test_markdown_title_is_the_yaml_title_else_the_first_h1_outside_code():
    assert hs.markdown_title('---\ntitle: "Rate memo"\nauthor: X\n---\n# Other\n') == "Rate memo"
    assert hs.markdown_title("```\n# not this\n```\n## Intro\n# The *real* [title](https://x.org) {#t}\n") == (
        "The real title"
    )
    assert hs.markdown_title("## No top heading\n") is None


def test_reference_doc_footer_has_the_rule_logo_title_and_page_number_and_the_title_fills_in(tmp_path):
    with zipfile.ZipFile(hs.REFERENCE_DOCX) as z:
        footer = z.read("word/footer1.xml").decode()
        assert "word/media/switchbox_logo.png" in z.namelist()
    assert footer.count("<w:tc>") == 3 and footer.count(hs.FOOTER_RULE.lstrip("#")) == 3
    assert hs.FOOTER_TITLE_PLACEHOLDER in footer and " PAGE " in footer and "NUMPAGES" not in footer
    path = tmp_path / "x.docx"
    path.write_bytes(hs.REFERENCE_DOCX.read_bytes())
    hs.fill_footer_title(path, "Gas & electric rates")
    with zipfile.ZipFile(path) as z:
        footer = z.read("word/footer1.xml").decode()
    assert "Gas &amp; electric rates" in footer and hs.FOOTER_TITLE_PLACEHOLDER not in footer


def _house_footer(title_style: dict[str, Any], page_style: dict[str, Any], *, logo: bool = True) -> dict[str, Any]:
    def cell(*elements: dict[str, Any]) -> dict[str, Any]:
        return {"content": [{"paragraph": {"elements": list(elements)}}]}

    first = {"startIndex": 4, "endIndex": 5, "inlineObjectElement": {}} if logo else {"startIndex": 4, "endIndex": 5}
    table = {
        "columns": 3,
        "tableRows": [
            {
                "tableCells": [
                    cell(first),
                    cell(
                        {
                            "startIndex": 7,
                            "endIndex": 18,
                            "textRun": {"content": "Rate memo\n", "textStyle": title_style},
                        }
                    ),
                    cell(
                        {
                            "startIndex": 20,
                            "endIndex": 21,
                            "autoText": {"type": "PAGE_NUMBER", "textStyle": page_style},
                        },
                        {"startIndex": 21, "endIndex": 22, "textRun": {"content": "\n", "textStyle": {}}},
                    ),
                ]
            }
        ],
    }
    return {"footers": {"kix.f": {"content": [{"startIndex": 1, "endIndex": 23, "table": table}]}}}


def test_the_house_footer_gets_semibold_title_and_medium_page_number_and_other_footers_are_left_alone():
    imported = _house_footer({"bold": True, "weightedFontFamily": hs._font(400)}, {"weightedFontFamily": hs._font(400)})
    plan = hs.house_style_requests(imported, {})
    weights = [r["updateTextStyle"]["textStyle"]["weightedFontFamily"]["weight"] for r in plan.requests]
    assert plan.counts["footer"] == 2 and weights == [600, 500]
    assert all(r["updateTextStyle"]["range"]["segmentId"] == "kix.f" for r in plan.requests)
    done = _house_footer({"weightedFontFamily": hs._font(600)}, {"weightedFontFamily": hs._font(500)})
    assert hs.house_style_requests(done, {}).counts["footer"] == 0
    no_logo = _house_footer({"bold": True}, {}, logo=False)
    assert hs.house_style_requests(no_logo, {}).counts["footer"] == 0


# --- create_doc ------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("house", [True, False])
def test_create_doc_uses_the_house_reference_doc_and_formats_the_new_doc(monkeypatch, tmp_path, house):
    md = tmp_path / "Memo.md"
    md.write_text("# Memo\n")
    commands, styled = [], []

    def fake_run(cmd, **kw):
        commands.append(cmd)
        Path(cmd[cmd.index("-o") + 1]).write_bytes(hs.REFERENCE_DOCX.read_bytes())

    monkeypatch.setattr(gdrive.subprocess, "run", fake_run)
    monkeypatch.setattr(gdrive, "upload_file", lambda *a, **k: gdrive.DriveFile("DOC9", "Memo", mime=gdrive.DOC_MIME))
    monkeypatch.setattr(hs, "apply_house_style", lambda ref, **k: styled.append(ref))
    gdrive.create_doc(md, "FOLDER1", house_style=house)
    cmd = commands[0]
    assert ("--reference-doc" in cmd and str(hs.REFERENCE_DOCX) in cmd) is house
    assert ("--lua-filter" in cmd) is house
    assert styled == (["DOC9"] if house else [])


def test_doc_filter_removes_citation_keys_and_the_space_before_them(tmp_path):
    md = tmp_path / "memo.md"
    md.write_text("A claim.[^1]\n\n[^1]: DOE, *Final Rule*, at 37781 (May 6, 2024) [@doe_WaterHeaters_2024].\n")
    docx = tmp_path / "memo.docx"
    subprocess.run(
        [
            "quarto",
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "docx",
            "--lua-filter",
            str(hs.LUA_FILTER),
            "-o",
            str(docx),
            str(md),
        ],
        check=True,
        capture_output=True,
    )
    with zipfile.ZipFile(docx) as z:
        footnotes = z.read("word/footnotes.xml").decode()
    assert "doe_WaterHeaters_2024" not in footnotes
    assert "(May 6, 2024)." in footnotes


def test_list_markers_are_sky_in_the_docx_google_imports(tmp_path):
    numbering = (
        '<w:numbering><w:abstractNum><w:lvl w:ilvl="0"><w:numFmt w:val="bullet"/><w:pPr><w:ind/></w:pPr></w:lvl>'
        '<w:lvl w:ilvl="1"><w:pPr/><w:rPr><w:rFonts w:ascii="Symbol"/></w:rPr></w:lvl></w:abstractNum></w:numbering>'
    )
    path = tmp_path / "x.docx"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/numbering.xml", numbering)
        z.writestr("word/document.xml", "<w:document/>")
    hs.color_list_markers(path)
    hs.color_list_markers(path)  # idempotent
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/numbering.xml").decode()
        assert z.read("word/document.xml") == b"<w:document/>"
    sky = hs.BULLET_COLOR.lstrip("#")
    assert xml.count(f'<w:color w:val="{sky}"/>') == 2
    assert f'</w:pPr><w:rPr><w:color w:val="{sky}"/></w:rPr></w:lvl>' in xml
    assert f'<w:rFonts w:ascii="Symbol"/><w:color w:val="{sky}"/></w:rPr>' in xml


def test_a_one_column_table_is_a_callout():
    title = cell("Three terms", 3, bold=True)
    body = {
        "startIndex": 16,
        "endIndex": 30,
        "content": [para([run("A term\n", 17)], bullet={"listId": "L1"}), para([run("Closing.\n", 24)])],
        "tableCellStyle": {},
    }
    t = table(1, [[title], [body]])
    plan = hs.house_style_requests(doc_with([t], named=list(HOUSE.values())), TEMPLATE)
    cells = find(plan, "updateTableCellStyle")
    assert [c["tableCellStyle"]["backgroundColor"] for c in cells] == [
        hs.rgb(hs.CALLOUT_TITLE_FILL),
        hs.rgb(hs.CALLOUT_BODY_FILL),
    ]
    assert cells[0]["tableCellStyle"]["borderLeft"]["color"] == hs.rgb(hs.SKY)
    assert "table text" not in kinds(plan) and "table rules" not in kinds(plan)  # not styled as a data table
    (width,) = find(plan, "updateTableColumnProperties")
    assert width["tableColumnProperties"]["width"]["magnitude"] == 468
    titles = [r for r in find(plan, "updateTextStyle") if r["textStyle"].get("bold")]
    assert titles and titles[0]["range"]["startIndex"] == 3


def test_a_callout_ending_in_a_list_settles_in_one_pass():
    title = cell("Two kinds", 3)
    body = {
        "startIndex": 14,
        "endIndex": 30,
        "content": [para([run("Intro\n", 15)]), para([run("Last item\n", 21)], bullet={"listId": "L1"})],
        "tableCellStyle": {},
    }
    plan = hs.house_style_requests(doc_with([table(1, [[title], [body]])], named=list(HOUSE.values())), TEMPLATE)
    last = [r for r in find(plan, "updateParagraphStyle") if r["range"]["startIndex"] == 21]
    assert [r["paragraphStyle"]["spaceBelow"]["magnitude"] for r in last] == [0]  # one request, not 12 then 0


def test_text_after_a_callout_gets_room_above():
    t = table(1, [[cell("Title", 3)], [cell("Body", 10)]])
    after = para([run("After.\n", 20)])
    plan = hs.house_style_requests(doc_with([t, after], named=list(HOUSE.values())), TEMPLATE)
    assert any(
        r["range"]["startIndex"] == 20 and r["paragraphStyle"] == {"spaceAbove": {"magnitude": 12, "unit": "PT"}}
        for r in find(plan, "updateParagraphStyle")
    )


def test_the_number_at_the_head_of_a_footnote_matches_the_body_numbers():
    first = {"endIndex": 9, "textRun": {"content": " A note.\n", "textStyle": {}}}  # Google omits startIndex 0
    note = {"content": [{"startIndex": 0, "endIndex": 9, "paragraph": {"paragraphStyle": {}, "elements": [first]}}]}
    plan = hs.house_style_requests(doc_with([], named=list(HOUSE.values()), footnotes={"f1": note}), TEMPLATE)
    styles = {(r["range"]["startIndex"], r["range"]["endIndex"]): r["textStyle"] for r in find(plan, "updateTextStyle")}
    assert styles[(0, 1)]["foregroundColor"] == hs.rgb(hs.CARROT)
    assert styles[(0, 1)]["weightedFontFamily"]["weight"] == hs.FOOTNOTE_REF_WEIGHT
    assert styles[(1, 9)]["foregroundColor"] == hs.rgb(hs.FOOTNOTE_COLOR)
    # once split, a second pass sends nothing
    size = {"fontSize": {"magnitude": 8, "unit": "PT"}}
    number = {"startIndex": 0, "endIndex": 1, "textRun": {"content": " ", "textStyle": {**size, **styles[(0, 1)]}}}
    rest = {
        "startIndex": 1,
        "endIndex": 9,
        "textRun": {"content": "A note.\n", "textStyle": {**size, **styles[(1, 9)]}},
    }
    note["content"][0]["paragraph"]["elements"] = [number, rest]
    note["content"][0]["paragraph"]["paragraphStyle"] = {
        "spaceAbove": {"unit": "PT"},
        "spaceBelow": {"magnitude": hs.FOOTNOTE_SPACE_BELOW, "unit": "PT"},
        "lineSpacing": 100,
    }
    assert (
        hs.house_style_requests(doc_with([], named=list(HOUSE.values()), footnotes={"f1": note}), TEMPLATE).requests
        == []
    )
