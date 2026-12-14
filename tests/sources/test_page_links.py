"""Page links: the DocumentCloud snapshot, and ``page_links.lua`` turning a cited page into a link to that PDF page."""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from lib.sources import env, frontmatter, page_links, pagelines, shortlinks

LUA = env.REPO_ROOT / "lib" / "quarto_extensions" / "page_links" / "page_links.lua"
CSL = env.REPO_ROOT / "reports" / "chicago-author-date-switchbox.csl"
needs_quarto = pytest.mark.skipif(shutil.which("quarto") is None, reason="quarto not installed")

DC = "https://www.documentcloud.org/documents/{}-x/"
SNAPSHOT = {
    "dc_Order_2024": DC.format(1),
    "dc_Slides_2026": DC.format(2),
    "dc_NoExtract_2025": DC.format(3),
}
EXTRACTS = {
    # Roman front matter, then printed page 1 on PDF page 19, a gap, an appendix page label, and an appendix
    # whose numbering restarts, so "1" is printed on two PDF pages.
    "order.md": """---
citekey: dc_Order_2024
citation_scheme: page
---

[PDF p. 1]

Cover.

[PDF p. 2 | printed p. ii]

[PDF p. 12 | printed p. xii]

[PDF p. 19 | printed p. 1]

[PDF pp. 20-71 not transcribed: the middle]

[PDF p. 72 | printed p. 54]

[PDF p. 73 | printed p. 55]

[PDF p. 80 | printed p. A-3]

[PDF p. 90 | printed p. 1]
""",
    "nested/slides.md": """---
citekey: "dc_Slides_2026"
---

[PDF p. 1]

[PDF p. 2 | printed p. 2]

[PDF p. 14 | printed p. 14]
""",
    # Hosted on Drive: an extract alone does not make a page link.
    "decision.md": """---
citekey: drive_Decision_2018
---

[PDF p. 25 | printed p. 22]
""",
}
KEYS = [*SNAPSHOT, "drive_Decision_2018"]


def bibliography(keys) -> str:
    entries = "".join(
        f"  - id: {key}\n    author:\n      - family: Org {i}\n    issued: 2024\n    title: Title {i}\n    type: report\n"
        for i, key in enumerate(keys)
    )
    return "references:\n" + entries


def run(tmp_path: Path, body: str, to: str = "html", meta: str = "", use_filter: bool = True) -> tuple[str, str]:
    """Render ``body`` with citeproc (and the filter); ``(output, stderr)``. Docx output is its document.xml."""
    sources = tmp_path / "sources"
    for name, text in EXTRACTS.items():
        (sources / name).parent.mkdir(parents=True, exist_ok=True)
        (sources / name).write_text(text, encoding="utf-8")
    (tmp_path / "snapshot.json").write_text(json.dumps(SNAPSHOT), encoding="utf-8")
    (tmp_path / "refs.yaml").write_text(bibliography(KEYS), encoding="utf-8")
    header = (
        f"---\npage-links-snapshot: snapshot.json\npage-links-sources: [sources]\nlink-citations: true\n{meta}---\n\n"
    )
    (tmp_path / "doc.md").write_text(header + body + "\n", encoding="utf-8")
    out = tmp_path / f"out.{to}"
    # Filters run in command-line order; Quarto, too, runs every filter before citeproc.
    cmd = ["quarto", "pandoc", "doc.md", *(["--lua-filter", str(LUA)] if use_filter else [])]
    cmd += ["--citeproc", "--bibliography", "refs.yaml", "--csl", str(CSL)]
    result = subprocess.run(
        [*cmd, "-t", to, "--wrap=none", "-o", out.name], cwd=tmp_path, capture_output=True, text=True, check=True
    )
    if to == "docx":
        with zipfile.ZipFile(out) as z:
            return z.read("word/document.xml").decode(), result.stderr
    return out.read_text(encoding="utf-8"), result.stderr


def page_links_in(out: str) -> list[tuple[str, str]]:
    """``(link text, href)`` of every page link."""
    return [
        (html.unescape(text), href)
        for href, text in re.findall(r'<a href="([^"]+)" class="page-link"[^>]*>([^<]*)</a>', out)
    ]


def visible_text(out: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", out.split('<div id="refs"')[0]))


def link(key: str, page: int) -> str:
    return f"https://pub.switch.box/{key}#document/p{page}"


@needs_quarto
def test_printed_pages_map_to_pdf_pages(tmp_path):
    out, _ = run(
        tmp_path,
        "A [@dc_Order_2024, p. 55]. B [@dc_Order_2024, p. xii]. C [@dc_Order_2024, p. XII]. "
        "D [@dc_Order_2024, p. A-3]. E [@dc_Slides_2026, p. 14].",
    )
    assert page_links_in(out) == [
        ("55", link("dc_Order_2024", 73)),
        ("xii", link("dc_Order_2024", 12)),
        ("XII", link("dc_Order_2024", 12)),
        ("A–3", link("dc_Order_2024", 80)),  # citeproc sets the hyphen as a dash
        ("14", link("dc_Slides_2026", 14)),
    ]


@needs_quarto
def test_ranges_and_lists_link_their_first_page_and_pdf_pages_need_no_mapping(tmp_path):
    out, _ = run(
        tmp_path,
        "A [@dc_Order_2024, pp. 54-55]. B [@dc_Order_2024, pp. 54–55, emphasis added]. C [@dc_Order_2024, pp. 54, 55]. "
        "D [@dc_Order_2024, PDF p. 30]. E @dc_Order_2024 [p. 55]. F [see -@dc_Order_2024, p. 55].",
    )
    assert page_links_in(out) == [
        ("54–55", link("dc_Order_2024", 72)),
        ("54–55", link("dc_Order_2024", 72)),
        ("54", link("dc_Order_2024", 72)),
        ("PDF p. 30", link("dc_Order_2024", 30)),
        ("55", link("dc_Order_2024", 73)),
        ("55", link("dc_Order_2024", 73)),
    ]


@needs_quarto
def test_only_documentcloud_sources_get_page_links(tmp_path):
    out, stderr = run(
        tmp_path, "A [@drive_Decision_2018, p. 22]. B [@dc_Order_2024, p. 55; @drive_Decision_2018, p. 22]."
    )
    assert page_links_in(out) == [("55", link("dc_Order_2024", 73))]
    assert "drive_Decision_2018" not in stderr


@needs_quarto
def test_no_link_and_a_warning_when_the_pdf_page_is_unknown(tmp_path):
    out, stderr = run(
        tmp_path,
        "A [@dc_NoExtract_2025, p. 4]. B [@dc_Order_2024, p. 30]. C [@dc_Order_2024, p. 1]. D [@dc_Order_2024].",
    )
    assert page_links_in(out) == []
    assert "[@dc_NoExtract_2025, p. 4]: no extract with this citekey" in stderr
    assert "[@dc_Order_2024, p. 30]: the extract has no page printed 30" in stderr  # in the gap: never guessed
    assert "[@dc_Order_2024, p. 1]: more than one PDF page prints 1" in stderr
    assert stderr.count("no page link") == 3


BODY = (
    "A [@dc_Order_2024, p. 55]. B [see @dc_Order_2024, pp. 54-55, emphasis added; @drive_Decision_2018, p. 22]. "
    "C @dc_Slides_2026 [p. 14] says. D [-@dc_Order_2024, p. xii]. E [@dc_Order_2024, PDF p. 30]. "
    "F [@dc_Order_2024, pp. 54, 55]. G [@dc_NoExtract_2025, p. 4]."
)


@needs_quarto
def test_the_citations_read_exactly_as_before(tmp_path):
    with_links, _ = run(tmp_path, BODY)
    without, _ = run(tmp_path, BODY, use_filter=False)
    assert len(page_links_in(with_links)) == 6
    assert visible_text(with_links) == visible_text(without)


@needs_quarto
@pytest.mark.parametrize("to", ["docx", "icml"])
def test_word_and_icml_are_untouched(tmp_path, to):
    assert run(tmp_path, BODY, to=to)[0] == run(tmp_path, BODY, to=to, use_filter=False)[0]


@needs_quarto
def test_metadata_turns_it_off(tmp_path):
    out, _ = run(tmp_path, BODY, meta="page-links: false\n")
    assert page_links_in(out) == []


@needs_quarto
def test_real_extracts_map_as_the_python_parser_reads_them(tmp_path):
    """The filter reads the committed extracts' markers as ``pagelines.parse_extract`` does."""
    snapshot = json.loads(page_links.SNAPSHOT.read_text(encoding="utf-8"))
    expected: dict[str, dict[str, int | None]] = {}
    for path in sorted(env.SOURCES_DIR.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        key = str(frontmatter.parse(text).get("citekey"))
        if key not in snapshot:
            continue
        labels = expected.setdefault(key, {})
        for m in pagelines.parse_extract(text).markers:
            label = (m.printed or "").lower()
            if m.omitted or not re.fullmatch(r"\d+|[ivxlcdm]+", label):
                continue
            labels[label] = m.first if labels.get(label, m.first) == m.first else None
    if not expected:
        pytest.skip("no committed extract of a DocumentCloud source")
    cites = [(key, label) for key, labels in expected.items() for label in list(labels)[:40]]
    (tmp_path / "refs.yaml").write_text(bibliography(expected), encoding="utf-8")
    (tmp_path / "doc.md").write_text(
        "---\nlink-citations: true\n---\n\n" + "\n\n".join(f"[@{k}, p. {label}]" for k, label in cites) + "\n",
        encoding="utf-8",
    )
    cmd = ["quarto", "pandoc", "doc.md", "--lua-filter", str(LUA), "--citeproc", "--bibliography", "refs.yaml"]
    out = subprocess.run(
        [*cmd, "--csl", str(CSL), "-t", "html", "--wrap=none"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    want = [(label, link(k, page)) for k, label in cites if (page := expected[k][label]) is not None]
    assert page_links_in(out) == want


def test_is_documentcloud():
    assert page_links.is_documentcloud("https://www.documentcloud.org/documents/28988951-rsp-project-list/")
    assert page_links.is_documentcloud("https://www.documentcloud.org/documents/26016907-e3-near-term")
    assert not page_links.is_documentcloud("https://drive.google.com/file/d/1XKb/view")
    assert not page_links.is_documentcloud("https://www.documentcloud.org/app?q=x")
    assert not page_links.is_documentcloud("https://documentcloud.org.evil.example/documents/1-x/")


def test_snapshot_keeps_only_documentcloud_links_from_pub(pub_remote, tmp_path):
    batch = shortlinks.Batch()
    batch.add("dc_2026", DC.format(9))
    batch.add("drive_2026", "https://drive.google.com/file/d/abc/view")
    batch.publish()
    path = tmp_path / "documentcloud_links.json"
    assert page_links.refresh_snapshot(path).startswith("Wrote documentcloud_links.json (1 DocumentCloud sources)")
    assert json.loads(path.read_text()) == {"dc_2026": DC.format(9)}
    assert page_links.refresh_snapshot(path).startswith("Up to date:")


def test_committed_snapshot_is_documentcloud_only_and_sorted():
    links = json.loads(page_links.SNAPSHOT.read_text(encoding="utf-8"))
    assert links and all(page_links.is_documentcloud(u) for u in links.values())
    assert list(links) == sorted(links)
