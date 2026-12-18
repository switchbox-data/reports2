#!/usr/bin/env python3
"""Build the Switchbox house-style Word model file (Pandoc "reference doc") for documents and memos.

The styles come from **Switchbox Document Template** (Admin shared drive; see :mod:`lib.data.house_style`):

* Body text, Title, Subtitle and Heading 1-6 are copied from the template's named styles, read live: font, size,
  bold/italic, color, space above/below and line spacing. Weights of 600 and up become bold (Word cannot pick a font
  weight without the exact font files); lighter weights use the regular face.
* Pandoc's own paragraph styles (Body Text, First Paragraph, Compact) take Normal's look; Compact (tight lists) has
  the template's 6 pt list spacing.
* What the template shows but a named style cannot hold comes from the house constants: links (MIDNIGHT lighter,
  underlined), footnote numbers (CARROT, bold Plex), the "Caption Lead" character style (CARROT, applied by
  ``filters/switchbox_doc.lua`` to "Table 1:" / "Figure 1:"), the "Source" paragraph style (Plex 8, grey), footnote text (Plex 8 pt, grey #999999 like Source lines, 4 pt apart), Heading 5 captions at 10 pt
  (:data:`lib.data.house_style.NAMED_STYLE_OVERRIDES`) and the Table style (Plex 9, 2.25 pt rule above the header, 0.5 pt rules below it and between rows, no vertical rules).
* The footer on every page, as in the template's: under a 0.5 pt grey rule, the Sky "conjoined" logo
  (``switchbox_logo_conjoined_sky.png``), the document title (bold Plex 9, grey; a placeholder that
  :func:`lib.data.gdrive.create_doc` fills in) and the page number (Plex 9, grey), centered against each other in a
  three-cell table. Unlike the template, page 1 has the footer too: a document made from Markdown has no cover logo.

Fonts are named, not embedded: Word users need Lora and IBM Plex Sans installed (free, from Google Fonts). Google Docs
has both, and :func:`lib.data.house_style.apply_house_style` finishes the job there.

Not for filings: expert testimony and interrogatory responses keep their own reference docs in this folder.

Run via (needs the Google login, to read the template)::

    just doc-style-build      # or: uv run python -m lib.just.templates.build_switchbox_doc

This writes ``switchbox_doc.docx`` next to this script; commit the result.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from lib.data import house_style as hs
from lib.just.templates.build_expert_testimony import _pandoc_cmd

HERE = Path(__file__).parent
OUTPUT = hs.REFERENCE_DOCX

# Word style IDs pandoc uses, for each Google named style.
WORD_STYLE_FOR = {
    "TITLE": ("Title", "Title"),
    "SUBTITLE": ("Subtitle", "Subtitle"),
    **{f"HEADING_{i}": (f"Heading{i}", f"heading {i}") for i in range(1, 7)},
}


def _hex(color: dict[str, Any] | None) -> str | None:
    """``#RRGGBB`` (without ``#``) for a Docs API OptionalColor, or None when unset."""
    if not color or "color" not in color:
        return None
    c = color["color"].get("rgbColor", {})
    return "".join(f"{round(c.get(k, 0) * 255):02X}" for k in ("red", "green", "blue"))


def _fonts(family: str) -> str:
    return f'<w:rFonts w:ascii="{family}" w:hAnsi="{family}" w:eastAsia="{family}" w:cs="{family}"/>'


def _rpr(text_style: dict[str, Any]) -> str:
    """Word run properties (in schema order) for a Docs API text style."""
    out = []
    family = text_style.get("weightedFontFamily", {})
    if family.get("fontFamily"):
        out.append(_fonts(family["fontFamily"]))
    bold = text_style.get("bold")
    if family.get("weight", 400) >= 600:
        bold = True
    if bold is not None:
        out.append("<w:b/><w:bCs/>" if bold else '<w:b w:val="0"/><w:bCs w:val="0"/>')
    italic = text_style.get("italic")
    if italic is not None:
        out.append("<w:i/><w:iCs/>" if italic else '<w:i w:val="0"/><w:iCs w:val="0"/>')
    color = _hex(text_style.get("foregroundColor"))
    if color:
        out.append(f'<w:color w:val="{color}"/>')
    size = text_style.get("fontSize", {}).get("magnitude")
    if size:
        half = round(size * 2)
        out.append(f'<w:sz w:val="{half}"/><w:szCs w:val="{half}"/>')
    return "".join(out)


def _ppr(paragraph_style: dict[str, Any], *, heading_level: int | None = None) -> str:
    """Word paragraph properties (in schema order) for a Docs API paragraph style."""
    out = []
    if paragraph_style.get("keepWithNext"):
        out.append("<w:keepNext/><w:keepLines/>")
    attrs = []
    if "spaceAbove" in paragraph_style:
        attrs.append(f'w:before="{round(paragraph_style["spaceAbove"].get("magnitude", 0) * 20)}"')
    if "spaceBelow" in paragraph_style:
        attrs.append(f'w:after="{round(paragraph_style["spaceBelow"].get("magnitude", 0) * 20)}"')
    if "lineSpacing" in paragraph_style:
        attrs.append(f'w:line="{round(paragraph_style["lineSpacing"] * 2.4)}" w:lineRule="auto"')
    if attrs:
        out.append(f"<w:spacing {' '.join(attrs)}/>")
    align = {"CENTER": "center", "END": "right", "JUSTIFIED": "both"}.get(paragraph_style.get("alignment", ""))
    if align:
        out.append(f'<w:jc w:val="{align}"/>')
    if heading_level is not None:
        out.append(f'<w:outlineLvl w:val="{heading_level - 1}"/>')
    return "".join(out)


def _style(
    style_id: str,
    name: str,
    *,
    kind: str = "paragraph",
    based_on: str | None = "Normal",
    next_style: str | None = None,
    ppr: str = "",
    rpr: str = "",
    extra: str = "",
    custom: bool = False,
    default: bool = False,
) -> str:
    attrs = f'w:type="{kind}"' + (' w:default="1"' if default else "") + (' w:customStyle="1"' if custom else "")
    parts = [f'<w:name w:val="{name}"/>']
    if based_on:
        parts.append(f'<w:basedOn w:val="{based_on}"/>')
    if next_style:
        parts.append(f'<w:next w:val="{next_style}"/>')
    parts.append("<w:qFormat/>")
    if ppr:
        parts.append(f"<w:pPr>{ppr}</w:pPr>")
    if rpr:
        parts.append(f"<w:rPr>{rpr}</w:rPr>")
    return f'<w:style {attrs} w:styleId="{style_id}">{"".join(parts)}{extra}</w:style>'


def house_styles(named: dict[str, dict[str, Any]]) -> dict[str, str]:
    """Word ``<w:style>`` elements keyed by style ID, built from the template's named styles and the house constants."""
    named = hs.with_house_overrides(named)
    normal = named["NORMAL_TEXT"]
    normal_ppr = _ppr(normal.get("paragraphStyle", {}))
    sans = _fonts(hs.SANS)
    grey = hs.GREY_RULE.lstrip("#")
    styles = {
        "Normal": _style(
            "Normal", "Normal", based_on=None, default=True, ppr=normal_ppr, rpr=_rpr(normal["textStyle"])
        ),
        # Pandoc's body styles: plain Normal. Compact is a tight list item: the template's 6 pt list spacing.
        "BodyText": _style("BodyText", "Body Text"),
        "FirstParagraph": _style(
            "FirstParagraph", "First Paragraph", based_on="BodyText", next_style="BodyText", custom=True
        ),
        "Compact": _style(
            "Compact",
            "Compact",
            based_on="BodyText",
            custom=True,
            ppr=f'<w:spacing w:before="0" w:after="{hs.LIST_ITEM_SPACE_BELOW * 20}"/>',
        ),
        "Hyperlink": _style(
            "Hyperlink",
            "Hyperlink",
            kind="character",
            based_on=None,
            rpr=f'<w:color w:val="{hs.MIDNIGHT_LIGHT.lstrip("#")}"/><w:u w:val="single"/>',
        ),
        "FootnoteReference": _style(
            "FootnoteReference",
            "Footnote Reference",
            kind="character",
            based_on=None,
            rpr=f'{sans}<w:b/><w:bCs/><w:color w:val="{hs.CARROT.lstrip("#")}"/><w:vertAlign w:val="superscript"/>',
        ),
        "CaptionLead": _style(
            "CaptionLead",
            "Caption Lead",
            kind="character",
            based_on=None,
            custom=True,
            rpr=f'<w:color w:val="{hs.CARROT.lstrip("#")}"/>',
        ),
        "FootnoteText": _style(
            "FootnoteText",
            "Footnote Text",
            custom=True,
            ppr=f'<w:spacing w:before="0" w:after="{hs.FOOTNOTE_SPACE_BELOW * 20}" w:line="240" w:lineRule="auto"/>',
            rpr=f'{sans}<w:color w:val="{hs.FOOTNOTE_COLOR.lstrip("#")}"/><w:sz w:val="{hs.FOOTNOTE_FONT_SIZE * 2}"/>'
            f'<w:szCs w:val="{hs.FOOTNOTE_FONT_SIZE * 2}"/>',
        ),
        "Source": _style(
            "Source",
            "Source",
            custom=True,
            ppr='<w:spacing w:before="60" w:after="240"/>',
            rpr=f'{sans}<w:b w:val="0"/><w:color w:val="{grey}"/><w:sz w:val="{hs.SOURCE_FONT_SIZE * 2}"/>'
            f'<w:szCs w:val="{hs.SOURCE_FONT_SIZE * 2}"/>',
        ),
    }
    for kind, (style_id, name) in WORD_STYLE_FOR.items():
        s = named.get(kind)
        if not s:
            continue
        level = int(kind.rsplit("_", 1)[1]) if kind.startswith("HEADING_") else None
        styles[style_id] = _style(
            style_id,
            name,
            next_style="BodyText",
            ppr=_ppr(s.get("paragraphStyle", {}), heading_level=level),
            rpr=_rpr(s.get("textStyle", {})),
        )
    # Table: Plex 9, single-spaced cells, 2.25 pt black rule above the header, 0.5 pt black rule below it, 0.5 pt
    # grey rules between body rows and at the bottom, no vertical rules. Word sizes borders in eighths of a point.
    pad = round(hs.TABLE_CELL_PADDING * 20)
    top, rule = round(hs.TABLE_HEADER_TOP_RULE * 8), round(hs.TABLE_RULE * 8)
    styles["Table"] = (
        '<w:style w:type="table" w:default="1" w:styleId="Table"><w:name w:val="Table"/><w:basedOn w:val="TableNormal"/>'
        "<w:qFormat/>"
        '<w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
        f'<w:rPr>{sans}<w:sz w:val="{hs.TABLE_FONT_SIZE * 2}"/><w:szCs w:val="{hs.TABLE_FONT_SIZE * 2}"/></w:rPr>'
        '<w:tblPr><w:tblInd w:w="0" w:type="dxa"/>'
        f'<w:tblBorders><w:top w:val="single" w:sz="{top}" w:space="0" w:color="000000"/>'
        f'<w:bottom w:val="single" w:sz="{rule}" w:space="0" w:color="{grey}"/>'
        f'<w:insideH w:val="single" w:sz="{rule}" w:space="0" w:color="{grey}"/></w:tblBorders>'
        f'<w:tblCellMar><w:top w:w="{pad}" w:type="dxa"/><w:left w:w="{pad}" w:type="dxa"/>'
        f'<w:bottom w:w="{pad}" w:type="dxa"/><w:right w:w="{pad}" w:type="dxa"/></w:tblCellMar></w:tblPr>'
        '<w:tblStylePr w:type="firstRow"><w:rPr><w:b w:val="0"/><w:bCs w:val="0"/></w:rPr>'
        f'<w:tcPr><w:tcBorders><w:bottom w:val="single" w:sz="{rule}" w:space="0" w:color="000000"/></w:tcBorders>'
        '<w:vAlign w:val="bottom"/></w:tcPr></w:tblStylePr>'
        "</w:style>"
    )
    return styles


_STYLE_RE = r'<w:style\b[^>]*\bw:styleId="{id}"[^>]*>.*?</w:style>'


def patch_styles_xml(xml: str, styles: dict[str, str]) -> str:
    """Replace (or add) each style in pandoc's ``styles.xml``; give the document defaults the body font."""
    for style_id, element in styles.items():
        pattern = re.compile(_STYLE_RE.format(id=re.escape(style_id)), re.S)
        if pattern.search(xml):
            xml = pattern.sub(lambda _m, e=element: e, xml, count=1)
        else:
            xml = xml.replace("</w:styles>", element + "</w:styles>")
    # Theme fonts would otherwise leak into any style that names them (pandoc's defaults use minorHAnsi/majorHAnsi).
    xml = re.sub(r"<w:rFonts [^>]*Theme=[^>]*/>", _fonts("Lora"), xml, count=1)
    return xml


def patch_theme_xml(xml: str) -> str:
    """Point the theme's heading and body fonts at IBM Plex Sans and Lora."""
    xml = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*', rf"\g<1>{hs.SANS}", xml)
    return re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*', r"\g<1>Lora", xml)


# Footer, as in the template's: under a 0.5 pt grey rule, the Sky "conjoined" logo (Brand Identity › Canonical Assets ›
# Conjoined › SVG › conjoined-sky.svg, rendered to PNG at 3x because Google Docs cannot show SVG), the document title
# (:data:`lib.data.house_style.FOOTER_TITLE_PLACEHOLDER`, which ``create_doc`` fills in) and the page number, in a
# three-cell table with the cells centered vertically. A table, not tab stops, because only a table cell centers text
# against the logo: in a line of text an image sits on the baseline. Pandoc copies the reference doc's footer into
# every document it writes, and Google's importer keeps the table, the rule, the image and the page-number field.
LOGO_PNG = HERE / "switchbox_logo_conjoined_sky.png"
LOGO_WIDTH_EMU = 914_400  # 1 inch
LOGO_HEIGHT_EMU = LOGO_WIDTH_EMU * 120 // 340  # the SVG's 340 x 120 view box
FOOTER_REL_ID = "rIdSbFooter"
FOOTER_FONT_HALF_POINTS = 18  # 9 pt
FOOTER_COLUMNS_DXA = (1680, 7170, 510)  # the template's 84 / 358.5 / 25.5 pt, a 6.5 in text width
FOOTER_RULE_EIGHTHS = 4  # 0.5 pt
FOOTER_PADDING_TOP_DXA = 80  # 4 pt between the rule and the footer's contents

_W_NS = (
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"'
)
_NO_BORDER = "".join(f'<w:{side} w:val="nil"/>' for side in ("top", "left", "bottom", "right", "insideH", "insideV"))
_TIGHT = '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'


def _footer_rpr(*, bold: bool = False) -> str:
    return (
        f'<w:rPr>{_fonts(hs.SANS)}{"<w:b/><w:bCs/>" if bold else ""}<w:color w:val="{hs.GREY_RULE.lstrip("#")}"/>'
        f'<w:sz w:val="{FOOTER_FONT_HALF_POINTS}"/><w:szCs w:val="{FOOTER_FONT_HALF_POINTS}"/></w:rPr>'
    )


_FOOTER_RPR = _footer_rpr()


def _footer_run(text: str, *, bold: bool = False) -> str:
    return f'<w:r>{_footer_rpr(bold=bold)}<w:t xml:space="preserve">{text}</w:t></w:r>'


def _fld_char(kind: str) -> str:
    return f'<w:r>{_FOOTER_RPR}<w:fldChar w:fldCharType="{kind}"/></w:r>'


def _footer_field(instr: str) -> str:
    """A page-number field in Word's long form, with the footer font on every run (Google ignores a short field's)."""
    instr_run = f'<w:r>{_FOOTER_RPR}<w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
    return _fld_char("begin") + instr_run + _fld_char("separate") + _footer_run("1") + _fld_char("end")


def footer_xml() -> str:
    """The footer part: logo, title placeholder and page number under a grey rule, in a table with centered cells."""
    logo = (
        "<w:r><w:drawing><wp:inline>"
        f'<wp:extent cx="{LOGO_WIDTH_EMU}" cy="{LOGO_HEIGHT_EMU}"/><wp:docPr id="9001" name="Switchbox logo"/>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
        '<pic:nvPicPr><pic:cNvPr id="9001" name="switchbox_logo.png"/><pic:cNvPicPr/></pic:nvPicPr>'
        '<pic:blipFill><a:blip r:embed="rIdSbLogo"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{LOGO_WIDTH_EMU}" cy="{LOGO_HEIGHT_EMU}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>"
    )
    rule = f'<w:top w:val="single" w:sz="{FOOTER_RULE_EIGHTHS}" w:space="0" w:color="{hs.FOOTER_RULE.lstrip("#")}"/>'

    def cell(width: int, paragraph: str) -> str:
        return (
            f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/><w:tcBorders>{rule}</w:tcBorders>'
            f'<w:tcMar><w:top w:w="{FOOTER_PADDING_TOP_DXA}" w:type="dxa"/></w:tcMar><w:vAlign w:val="center"/>'
            f"</w:tcPr>{paragraph}</w:tc>"
        )

    logo_w, title_w, page_w = FOOTER_COLUMNS_DXA
    title = f"<w:p><w:pPr>{_TIGHT}{_footer_rpr(bold=True)}</w:pPr>{_footer_run(hs.FOOTER_TITLE_PLACEHOLDER, bold=True)}</w:p>"
    page = f'<w:p><w:pPr>{_TIGHT}<w:jc w:val="right"/>{_FOOTER_RPR}</w:pPr>{_footer_field("PAGE")}</w:p>'
    # Google opens a footer with a paragraph before any table; supply a 1 pt one, or it adds a full-size empty line.
    tiny = f'<w:p><w:pPr>{_TIGHT}<w:rPr><w:sz w:val="2"/></w:rPr></w:pPr></w:p>'
    return (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {_W_NS}>{tiny}'
        f'<w:tbl><w:tblPr><w:tblW w:w="{sum(FOOTER_COLUMNS_DXA)}" w:type="dxa"/>'
        f'<w:tblBorders>{_NO_BORDER}</w:tblBorders><w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr>'
        "<w:tblGrid>"
        + "".join(f'<w:gridCol w:w="{w}"/>' for w in FOOTER_COLUMNS_DXA)
        + "</w:tblGrid><w:tr>"
        + cell(logo_w, f"<w:p><w:pPr>{_TIGHT}</w:pPr>{logo}</w:p>")
        + cell(title_w, title)
        + cell(page_w, page)
        + "</w:tr></w:tbl>"
        # Word needs a paragraph after a table; keep it 1 pt so it adds no height.
        f"{tiny}</w:ftr>"
    )


FOOTER_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rIdSbLogo" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
    'Target="media/switchbox_logo.png"/></Relationships>'
)


def patch_for_footer(filename: str, xml: str) -> str:
    """Wire the footer part into document.xml, its relationships and the content types; other parts unchanged."""
    if filename == "word/document.xml":
        return xml.replace("<w:sectPr>", f'<w:sectPr><w:footerReference w:type="default" r:id="{FOOTER_REL_ID}"/>', 1)
    if filename == "word/_rels/document.xml.rels":
        rel = (
            f'<Relationship Id="{FOOTER_REL_ID}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
        )
        return xml.replace("</Relationships>", rel + "</Relationships>")
    if filename == "[Content_Types].xml":
        extra = (
            '<Override PartName="/word/footer1.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
        )
        if 'Extension="png"' not in xml:
            extra = '<Default Extension="png" ContentType="image/png"/>' + extra
        return xml.replace("</Types>", extra + "</Types>")
    return xml


def build(output: Path = OUTPUT, named: dict[str, dict[str, Any]] | None = None) -> Path:
    """Build the reference doc by patching Pandoc's default one with the house styles and the logo footer."""
    named = named or hs.template_named_styles()
    tmp = Path(tempfile.mkdtemp(prefix="switchbox_doc_ref_"))
    base = tmp / "_pandoc_default.docx"
    with base.open("wb") as fh:
        subprocess.run([*_pandoc_cmd(), "--print-default-data-file", "reference.docx"], check=True, stdout=fh)
    styles = house_styles(named)
    with zipfile.ZipFile(base) as src, zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "word/styles.xml":
                dst.writestr(item, patch_styles_xml(data.decode("utf-8"), styles))
            elif item.filename == "word/theme/theme1.xml":
                dst.writestr(item, patch_theme_xml(data.decode("utf-8")))
            elif item.filename in ("word/document.xml", "word/_rels/document.xml.rels", "[Content_Types].xml"):
                dst.writestr(item, patch_for_footer(item.filename, data.decode("utf-8")))
            else:
                dst.writestr(item, data)
        dst.writestr("word/footer1.xml", footer_xml())
        dst.writestr("word/_rels/footer1.xml.rels", FOOTER_RELS)
        dst.write(LOGO_PNG, "word/media/switchbox_logo.png")
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"✅ Wrote {output} ({output.stat().st_size:,} bytes) from {hs.TEMPLATE_URL}")
    return output


if __name__ == "__main__":
    try:
        build()
    except subprocess.CalledProcessError as exc:  # pragma: no cover - cli only
        print(f"💥 pandoc failed: {exc}", file=sys.stderr)
        sys.exit(1)
