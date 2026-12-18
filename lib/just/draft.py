#!/usr/bin/env python3
"""Render a Quarto report to DOCX for content review.

Handles the full pipeline that ``just draft`` needs:

1. For non-article files in a Manuscript project (anything other than
   ``index.qmd`` when ``_quarto.yml`` exists), temporarily moves the
   project config so Quarto treats the file as standalone.
2. Purges the freeze cache and rendered notebook outputs so embedded
   notebooks re-execute with raster settings (PNG figures, GT-as-image).
3. Sets ``SWITCHBOX_GT_AS_IMAGE=1`` so ``display_gt`` and
   ``theme_switchbox`` produce high-res PNGs instead of HTML/SVG.
4. Runs ``quarto render`` with ``--to docx``, ``fig-dpi:300``, and
   ``fig-format:png`` for print-quality output.

Expert testimony uses the same pipeline with ``testimony=True`` (called by
``just testimony`` via ``lib/just/testimony.py``): one of the testimony Word
layouts (``lib/just/templates``; ``testimony.format`` picks ``md`` or ``ct``)
with a generated cover page and per-page line numbers. The ``testimony:``
frontmatter is validated first, so a missing field stops the render with a
plain-English message.

Usage (from a report directory)::

    uv run python -m lib.just.draft                       # index.qmd
    uv run python -m lib.just.draft expert_testimony.qmd  # specific file
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections.abc import Generator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape, unescape

from lib.just.quarto_env import quarto_env
from lib.just.testimony import Testimony, TestimonyError, parse_file, print_problems

# Word model files for expert testimony, one per layout (Times New Roman 12 pt,
# double-spaced, per-page line numbers). Built by templates/build_expert_testimony.py.
TESTIMONY_TEMPLATES: dict[str, Path] = {
    "md": Path(__file__).parent / "templates" / "expert_testimony.docx",
    "ct": Path(__file__).parent / "templates" / "expert_testimony_ct.docx",
}
TESTIMONY_TEMPLATE = TESTIMONY_TEMPLATES["md"]
# Pandoc Lua filter for testimony-specific transforms (generated cover page,
# Q&A paragraphs, heading layout, table cell spacing).
TESTIMONY_LUA_FILTER = Path(__file__).parent / "templates" / "filters" / "testimony.lua"

# Tokens in the model file's header that hold the running-header text. The
# bracketed forms are the defaults baked into the on-disk template.
_HEADER_TOKENS = (
    (r"\[TESTIMONY TITLE\]|\{\{HEADER_LINE_1\}\}"),
    (r"\[PARTY\]|\{\{HEADER_LINE_2\}\}"),
    (r"\[CASE\]|\{\{HEADER_LINE_3\}\}"),
)


def _output_name(qmd_path: Path) -> str:
    """Generate a date-stamped DOCX filename from the source .qmd."""
    stem = qmd_path.stem if qmd_path.stem != "index" else "report_draft"
    return f"{stem}_{date.today():%Y%m%d}.docx"


@contextmanager
def _hide_quarto_yml() -> Generator[None]:
    """Temporarily move _quarto.yml out of the way, restoring on exit.

    Quarto Manuscript projects only produce DOCX for the main article
    (``index.qmd``).  For other files (e.g. ``expert_testimony.qmd``),
    the project config must be absent so Quarto renders standalone.
    """
    quarto_yml = Path("_quarto.yml")
    backup = Path("_quarto.yml.draft_bak")

    if not quarto_yml.exists():
        yield
        return

    quarto_yml.rename(backup)
    try:
        yield
    finally:
        if backup.exists():
            backup.rename(quarto_yml)


def _clear_notebook_cache() -> None:
    """Purge freeze cache and rendered notebook outputs.

    Ensures embedded notebooks re-execute with ``SWITCHBOX_GT_AS_IMAGE=1``
    active, producing high-res PNGs instead of reusing stale SVG/HTML
    outputs from a previous ``just render`` (HTML) build.
    """
    cleared = []

    freeze_root = Path(".quarto/_freeze")
    if freeze_root.is_dir():
        shutil.rmtree(freeze_root)
        cleared.append(str(freeze_root))

    nb_docs = Path("docs/notebooks")
    if nb_docs.is_dir():
        shutil.rmtree(nb_docs)
        cleared.append(str(nb_docs))

    if cleared:
        print(f"📄 Cleared cached outputs: {', '.join(cleared)}", flush=True)


def _fill_header(header_xml: str, lines: tuple[str, str, str]) -> str:
    """Substitute the three running-header lines (XML-escaped) into header1.xml."""
    for pattern, line in zip(_HEADER_TOKENS, lines, strict=True):
        text = escape(line)
        header_xml = re.sub(pattern, lambda _m: text, header_xml)  # noqa: B023 - used immediately
    return header_xml


def _materialize_testimony_template(testimony: Testimony) -> Path:
    """Return a temp copy of the model file with the running header filled in.

    The on-disk template ships with placeholder header text. This writes the
    witness / party / case lines for this filing into ``word/header1.xml`` of
    a temp copy, so the shared on-disk template is never mutated.
    """
    tmp_dir = Path(tempfile.mkdtemp(prefix="switchbox_testimony_"))
    tmp_path = tmp_dir / "expert_testimony.docx"

    with (
        zipfile.ZipFile(TESTIMONY_TEMPLATES[testimony.format]) as src,
        zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as dst,
    ):
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "word/header1.xml":
                data = _fill_header(data.decode("utf-8"), testimony.header_lines).encode("utf-8")
            dst.writestr(item, data)

    if testimony.format == "md":
        print(f"📜 Testimony header → {' | '.join(testimony.header_lines)}", flush=True)
    return tmp_path


# Text width of a testimony page in twips: 8.5" page less 1" margins each side.
TEXT_WIDTH_TWIPS = 12240 - 2 * 1440


def _widen_small_tables(docx_path: Path) -> None:
    """Stretch each table set in the small cell style to the full text width.

    Pandoc sizes a table's grid to about 5.5 inches whatever the Markdown
    widths say, and Word lays a fixed-layout table out on that grid. Only
    tables holding "Table Text Small" cells (a ``table-small`` div in the QMD)
    are scaled, and their column proportions are kept.
    """
    with zipfile.ZipFile(docx_path) as zin:
        names = zin.namelist()
        parts = {name: zin.read(name) for name in names}

    xml = parts["word/document.xml"].decode("utf-8")

    def widen(match: re.Match[str]) -> str:
        block = match.group(0)
        if "TableTextSmall" not in block:
            return block
        widths = [int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"', block)]
        total = sum(widths)
        if total == 0:
            return block
        scale = TEXT_WIDTH_TWIPS / total
        return re.sub(
            r'<w:gridCol w:w="(\d+)"',
            lambda m: f'<w:gridCol w:w="{round(int(m.group(1)) * scale)}"',
            block,
        )

    parts["word/document.xml"] = re.sub(r"<w:tbl>.*?</w:tbl>", widen, xml, flags=re.S).encode("utf-8")

    tmp_path = docx_path.with_suffix(".widen.docx")
    with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in names:
            zout.writestr(name, parts[name])
    tmp_path.replace(docx_path)


_TOC_ENTRY = re.compile(r'<w:hyperlink w:anchor="_TocSB(\d+)"[^>]*><w:r><w:t xml:space="preserve">(.*?)</w:t>')
_TOC_TOKEN = re.compile(r"\{\{TOC_PAGE_(\d+)\}\}")


def _normalize(text: str) -> str:
    """Collapse whitespace and straighten quotes, for matching titles in PDF text."""
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return " ".join(text.split())


def _toc_page_numbers(docx_path: Path, entries: dict[int, str]) -> dict[int, str]:
    """Body page number of each section title, from a LibreOffice layout of the file.

    The contents pages are the ones still showing ``{{TOC_PAGE_n}}``; body
    page 1 is the page after them. Returns ``{}`` if LibreOffice is missing or
    fails (Word fills the numbers in when it updates the field).
    """
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice is None:
        return {}
    from pypdf import PdfReader

    with tempfile.TemporaryDirectory(prefix="switchbox_toc_") as tmp:
        result = subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, str(docx_path)],
            capture_output=True,
            timeout=600,
        )
        pdf = Path(tmp) / f"{docx_path.stem}.pdf"
        if result.returncode != 0 or not pdf.exists():
            return {}
        pages = [_normalize(page.extract_text() or "") for page in PdfReader(pdf).pages]

    toc_pages = [i for i, text in enumerate(pages) if "{{TOC_PAGE_" in text]
    if not toc_pages:
        return {}
    body_start = toc_pages[-1] + 1
    numbers: dict[int, str] = {}
    search_from = body_start
    for n in sorted(entries):
        # Match the title's opening words: a long title wraps, and the line
        # numbers in the margin can land between its lines.
        probe = _normalize(entries[n])[:30]
        for i in range(search_from, len(pages)):
            if probe in pages[i]:
                numbers[n] = str(i - body_start + 1)
                search_from = i
                break
    return numbers


def _fill_table_of_contents(docx_path: Path) -> None:
    """Fill the ct contents page numbers and have Word refresh fields on open.

    The Lua filter writes the contents as a Word TOC field whose page numbers
    are ``{{TOC_PAGE_n}}`` placeholders. This lays the file out once with
    LibreOffice to find each section's page, writes those numbers in, and sets
    ``updateFields`` so Word recomputes the field with its own pagination when
    the file is opened.
    """
    with zipfile.ZipFile(docx_path) as zin:
        names = zin.namelist()
        parts = {name: zin.read(name) for name in names}
    xml = parts["word/document.xml"].decode("utf-8")
    if not _TOC_TOKEN.search(xml):
        return

    entries = {int(n): unescape(t, {"&quot;": '"'}) for n, t in _TOC_ENTRY.findall(xml)}
    numbers = _toc_page_numbers(docx_path, entries)
    if len(numbers) < len(entries):
        print(
            "⚠️  Could not place every section on a page (is LibreOffice installed?); "
            "Word fills in the missing contents page numbers when it updates the field.",
            flush=True,
        )
    xml = _TOC_TOKEN.sub(lambda m: numbers.get(int(m.group(1)), ""), xml)
    parts["word/document.xml"] = xml.encode("utf-8")

    settings = parts["word/settings.xml"].decode("utf-8")
    if "<w:updateFields" not in settings:
        # Schema order: updateFields comes before these elements.
        anchor = re.search(r"<w:(hdrShapeDefaults|footnotePr|endnotePr|compat|docVars|rsids)\b", settings)
        at = anchor.start() if anchor else settings.rindex("</w:settings>")
        settings = settings[:at] + '<w:updateFields w:val="true"/>' + settings[at:]
        parts["word/settings.xml"] = settings.encode("utf-8")

    tmp_path = docx_path.with_suffix(".toc.docx")
    with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in names:
            zout.writestr(name, parts[name])
    tmp_path.replace(docx_path)
    print(f"📑 Table of contents: {len(numbers)} of {len(entries)} sections placed", flush=True)


def draft(qmd_path: Path, *, testimony: bool = False) -> None:
    output_name = _output_name(qmd_path)
    is_non_article = qmd_path.name != "index.qmd"

    fields: Testimony | None = None
    if testimony:
        # Validate the `testimony:` frontmatter before doing any slow work.
        try:
            fields = parse_file(qmd_path)
        except TestimonyError as err:
            print_problems(err, qmd_path)
            sys.exit(2)

    print(f"📄 Drafting {qmd_path} → {output_name}", flush=True)

    reference_doc: Path | None = None
    if fields is not None:
        template = TESTIMONY_TEMPLATES[fields.format]
        if not template.exists():
            print(
                f"💥 Expert-testimony template not found: {template}",
                file=sys.stderr,
            )
            sys.exit(1)
        print(
            f"📜 Applying expert-testimony format ({fields.format}): {template}",
            flush=True,
        )
        reference_doc = _materialize_testimony_template(fields)

    _clear_notebook_cache()

    env = quarto_env(SWITCHBOX_GT_AS_IMAGE="1")
    cmd = [
        "quarto",
        "render",
        str(qmd_path),
        "--to",
        "docx",
        "-M",
        "fig-dpi:300",
        "-M",
        "fig-format:png",
        "--output",
        output_name,
    ]
    if reference_doc is not None:
        cmd += ["--reference-doc", str(reference_doc.resolve())]
    if fields is not None:
        # The Lua filter prints this on the cover (no zero-padded day).
        cmd += ["-M", f"testimony-date-long:{fields.date_long}", "-M", f"testimony-format:{fields.format}"]
        if TESTIMONY_LUA_FILTER.exists():
            cmd += ["--lua-filter", str(TESTIMONY_LUA_FILTER.resolve())]

    if is_non_article and Path("_quarto.yml").exists():
        with _hide_quarto_yml():
            result = subprocess.run(cmd, env=env)
    else:
        result = subprocess.run(cmd, env=env)

    if reference_doc is not None:
        # Clean up the temp reference doc (and its parent tmp dir).
        shutil.rmtree(reference_doc.parent, ignore_errors=True)

    if result.returncode != 0:
        print("💥 Quarto render failed!", file=sys.stderr)
        sys.exit(1)

    if fields is not None:
        _widen_small_tables(Path(output_name))
        if fields.format == "ct":
            _fill_table_of_contents(Path(output_name))

    print(f"✅ Draft complete: {output_name}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a Quarto report to DOCX for content review.")
    parser.add_argument(
        "qmd_path",
        nargs="?",
        default="index.qmd",
        help="Path to the .qmd file to render (default: index.qmd).",
    )
    args = parser.parse_args()

    qmd_path = Path(args.qmd_path)
    if not qmd_path.exists():
        print(f"File not found: {qmd_path}", file=sys.stderr)
        sys.exit(1)

    draft(qmd_path)


if __name__ == "__main__":
    main()
