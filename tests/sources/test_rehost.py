"""``sources-rehost-pdfs``: choose Drive-hosted PDFs (not workbooks), move them once, write nothing on a dry run."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from lib.sources import documentcloud, extra, frontmatter, ingest, labels, rehost, shortlinks, zotero
from tests.sources.conftest import World, remote_commits, remote_links, use_repo_env

DRIVE = "https://drive.google.com/file/d/{}/view"
WRITES = ("set_url", "attach_link", "set_extra_fields", "attach_file", "dc_start_upload")


SIZES: dict[str, int] = {}  # Drive file id -> bytes


@pytest.fixture(autouse=True)
def _repo_env(monkeypatch: pytest.MonkeyPatch, repo: Path) -> None:
    use_repo_env(monkeypatch, repo)
    SIZES.clear()
    monkeypatch.setattr(rehost, "drive_size", lambda file_id: SIZES.get(file_id))


def add_source(
    world: World,
    citekey: str,
    filename: str = "order.pdf",
    content_type: str = "application/pdf",
    title: str = labels.LEGACY_ORIGINAL_TITLE,
    **extra_lines: str,
) -> str:
    """A Zotero item as Drive-era ingest left it: stored file, original-source link, Drive link."""
    lines = [f"Citation Key: {citekey}", f"Google Drive ID: DRV-{citekey}"] + [
        f"{k}: {v}" for k, v in extra_lines.items()
    ]
    item = world.add_item(
        {
            "itemType": "document",
            "title": f"Title of {citekey}",
            "creators": [{"creatorType": "author", "name": "Massachusetts Department of Public Utilities"}],
            "collections": ["COL_MA"],
            "extra": "\n".join(lines),
            "url": f"https://pub.switch.box/{citekey}",
            "tags": [{"tag": "processed"}],
        }
    )
    key = world._new_key()
    world.children[item].append(
        {
            "key": key,
            "itemType": "attachment",
            "linkMode": "imported_file",
            "md5": f"md5-{citekey}",
            "filename": filename,
            "title": filename,
            "contentType": content_type,
        }
    )
    world.files[key] = b"%PDF-1.4 " + citekey.encode()
    world.children[item].append(
        {
            "key": world._new_key(),
            "itemType": "attachment",
            "linkMode": "linked_url",
            "url": f"https://example.org/{citekey}.pdf",
            "title": title,
        }
    )
    return item


def point(keys_to_urls: dict[str, str]) -> None:
    batch = shortlinks.Batch()
    for key, url in keys_to_urls.items():
        batch.add(key, url)
    batch.publish()


@pytest.fixture
def library(world: World) -> World:
    add_source(world, "madpu_Order_2025")
    add_source(world, "madpu_Second_2025", "second.pdf")
    add_source(
        world, "madpu_Model_2025", "model.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    add_source(world, "madpu_Zip_2025", "data.zip", "application/zip")
    point(
        {
            "madpu_Order_2025": DRIVE.format("a"),
            "madpu_Second_2025": DRIVE.format("b"),
            "madpu_Model_2025": DRIVE.format("c"),
            "madpu_Zip_2025": DRIVE.format("d"),
            "madpu_Ghost_2025": DRIVE.format("e"),  # no Zotero item
            "madpu_OnDC_2025": "https://www.documentcloud.org/documents/5-x",
        }
    )
    return world


def counts(sel: rehost.Selection) -> dict[str, int]:
    return dict(sel.counts())


def test_selects_pdfs_and_sorts_the_rest(library: World) -> None:
    sel = rehost.select(library.library(), shortlinks.load_links(shortlinks.ensure_clone()))
    assert [c.citekey for c in sel.candidates] == ["madpu_Order_2025", "madpu_Second_2025"]
    assert counts(sel) == {"pdf": 2, "workbook": 1, "other file": 1, "no Zotero item": 1}
    assert sel.drive_links == 5 and sel.on_documentcloud == 1
    first = sel.candidates[0]
    assert first.source_url == "https://example.org/madpu_Order_2025.pdf" and first.projects == ["ma_hp_rates"]


def test_pdf_beside_a_workbook_is_left_for_a_person(library: World) -> None:
    item = add_source(library, "madpu_Both_2025")
    library.children[item].append(
        {"key": "X1", "itemType": "attachment", "linkMode": "imported_file", "filename": "m.xlsx", "contentType": "x/y"}
    )
    point({"madpu_Both_2025": DRIVE.format("f")})
    sel = rehost.select(library.library(), shortlinks.load_links(shortlinks.ensure_clone()))
    assert "madpu_Both_2025" in sel.others[rehost.OTHER_FILE]


def test_a_pdf_with_a_doi_stays_on_drive(library: World) -> None:
    item = add_source(library, "smith_JournalArticle_2024")
    library.items[item]["data"]["DOI"] = "10.1016/j.enpol.2024.000001"
    point({"smith_JournalArticle_2024": DRIVE.format("g")})
    sel = rehost.select(library.library(), shortlinks.load_links(shortlinks.ensure_clone()))
    assert "smith_JournalArticle_2024" in sel.others[rehost.HAS_DOI]
    assert "smith_JournalArticle_2024" not in [c.citekey for c in sel.candidates]


def test_dry_run_writes_nothing(library: World, pub_remote: Path, tmp_path: Path) -> None:
    before = remote_commits(pub_remote)
    sel, results = rehost.run(apply=False)
    assert results == [] and len(sel.candidates) == 2
    assert not any(library.calls[name] for name in WRITES)
    assert library.dc == {}
    assert remote_commits(pub_remote) == before


def test_apply_moves_the_pdfs_and_repoints_only_those(library: World, pub_remote: Path, tmp_path: Path) -> None:
    _sel, results = rehost.run(apply=True, pause_seconds=0, sleep=lambda _: None, emit=lambda _: None)
    assert [r.ok for r in results] == [True, True]
    links = remote_links(pub_remote, tmp_path)
    for key in ("madpu_Order_2025", "madpu_Second_2025"):
        assert links[key].startswith("https://www.documentcloud.org/documents/")
    # Workbook and other-file links stay on Drive; so does everything else.
    assert links["madpu_Model_2025"] == DRIVE.format("c") and links["madpu_Zip_2025"] == DRIVE.format("d")
    item = library.items[next(k for k, v in library.items.items() if "madpu_Order_2025" in v["data"]["extra"])]
    data = item["data"]
    assert extra.get(data["extra"], zotero.DOCUMENTCLOUD_ID) is not None
    assert extra.get(data["extra"], extra.DRIVE_ID) == "DRV-madpu_Order_2025"  # the Drive copy is untouched
    assert (
        extra.get(
            data["extra"],
            extra.WAYBACK_URL,
        )
        is not None
    )
    titles = {c["title"] for c in library.attachments_of(item["key"])}
    assert ingest.DOCUMENTCLOUD_TITLE in titles
    assert {"citekey": "madpu_Order_2025", "source_url": "https://example.org/madpu_Order_2025.pdf"}.items() <= {
        "citekey": library.dc[101]["citekey"],
        "source_url": library.dc[101]["source_url"],
    }.items()
    assert library.dc[101]["wayback_url"].startswith("https://web.archive.org/")
    assert data["tags"] == [{"tag": "processed"}]


def go(**kw: Any) -> tuple[rehost.Selection, list[rehost.Result]]:
    return rehost.run(apply=True, pause_seconds=0, sleep=lambda _: None, emit=lambda _: None, **kw)


def test_one_push_per_batch(library: World, pub_remote: Path) -> None:
    add_source(library, "madpu_Third_2025", "third.pdf")
    point({"madpu_Third_2025": DRIVE.format("g")})
    before = remote_commits(pub_remote)
    go(batch_size=2)  # three PDFs: a batch of two and a batch of one
    assert remote_commits(pub_remote) == before + 2


def test_second_run_finds_nothing_to_do(library: World, pub_remote: Path) -> None:
    go()
    uploads, commits = library.calls["dc_start_upload"], remote_commits(pub_remote)
    sel, results = go()
    assert sel.candidates == [] and results == []
    assert library.calls["dc_start_upload"] == uploads and remote_commits(pub_remote) == commits


def test_a_document_already_on_documentcloud_is_not_uploaded_again(
    library: World, tmp_path: Path, pub_remote: Path
) -> None:
    library.dc[50] = {
        "citekey": "madpu_Order_2025",
        "status": "success",
        "source": "",
        "source_url": None,
        "wayback_url": None,
    }
    go()
    assert sorted(library.dc) == [50, 101]  # only the second PDF was uploaded
    assert remote_links(pub_remote, tmp_path)["madpu_Order_2025"].startswith(
        "https://www.documentcloud.org/documents/50-"
    )


def test_resumes_a_document_whose_id_was_recorded_but_not_finished(
    library: World, pub_remote: Path, tmp_path: Path
) -> None:
    item = next(k for k, v in library.items.items() if "madpu_Order_2025" in v["data"]["extra"])
    library.dc[60] = {
        "citekey": "madpu_Order_2025",
        "status": "success",
        "source": "",
        "source_url": None,
        "wayback_url": None,
    }
    zotero.set_extra_fields(item, {zotero.DOCUMENTCLOUD_ID: "60"})
    sel = rehost.select(library.library(), shortlinks.load_links(shortlinks.ensure_clone()))
    assert sel.candidates[0].citekey == "madpu_Order_2025" and sel.candidates[0].resume  # finished first
    go()
    assert 60 in library.dc and len(library.dc) == 2
    assert remote_links(pub_remote, tmp_path)["madpu_Order_2025"].endswith("60-madpu_Order_2025")


def test_one_failure_does_not_stop_the_rest_and_a_rerun_finishes_it(
    library: World, pub_remote: Path, tmp_path: Path
) -> None:
    library.fail_next("dc_wait")
    _, results = go()
    assert [r.ok for r in results] == [False, True]
    assert "injected failure" in (results[0].error or "")
    links = remote_links(pub_remote, tmp_path)
    assert links["madpu_Order_2025"] == DRIVE.format("a")  # not repointed
    assert links["madpu_Second_2025"].startswith("https://www.documentcloud.org/")
    uploads = library.calls["dc_start_upload"]
    _, again = go()
    assert [r.ok for r in again] == [True]
    assert library.calls["dc_start_upload"] == uploads  # found by its recorded ID, not uploaded twice
    assert remote_links(pub_remote, tmp_path)["madpu_Order_2025"].startswith("https://www.documentcloud.org/")


def test_limit_and_citekey_filters(library: World, pub_remote: Path, tmp_path: Path) -> None:
    _, results = go(limit=1)
    assert [r.citekey for r in results] == ["madpu_Order_2025"]
    _, results = go(citekeys=["madpu_Second_2025"])
    assert [r.citekey for r in results] == ["madpu_Second_2025"]


def test_extract_public_url_follows_the_move(library: World, repo: Path) -> None:
    path = repo / "context" / "sources" / "ma_hp_rates" / "madpu_Order_2025.md"
    frontmatter.write(path, {"citekey": "madpu_Order_2025", "public_url": DRIVE.format("a")}, "# Order\n")
    go()
    assert frontmatter.read(path)["public_url"].startswith("https://www.documentcloud.org/documents/")


def test_a_pdf_without_a_source_url_is_still_moved(library: World, pub_remote: Path, tmp_path: Path) -> None:
    item = add_source(library, "madpu_NoUrl_2025")
    library.children[item] = [c for c in library.children[item] if not labels.is_original_link(c["title"])]
    point({"madpu_NoUrl_2025": DRIVE.format("h")})
    _, results = go(citekeys=["madpu_NoUrl_2025"])
    assert results[0].ok and library.dc[101]["source_url"] is None
    assert library.calls["wayback"] == 0


def test_documentcloud_client_is_not_touched_on_a_dry_run(library: World, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(documentcloud, "client", lambda: pytest.fail("dry run must not call DocumentCloud"))
    rehost.run(apply=False)


def test_new_style_source_link_title_is_found_too(library: World) -> None:
    add_source(library, "madpu_NewTitle_2025", title="Downloaded from example.org")
    point({"madpu_NewTitle_2025": DRIVE.format("n")})
    sel = rehost.select(library.library(), shortlinks.load_links(shortlinks.ensure_clone()))
    cand = next(c for c in sel.candidates if c.citekey == "madpu_NewTitle_2025")
    assert cand.source_url == "https://example.org/madpu_NewTitle_2025.pdf"


def test_a_pdf_over_the_limit_stays_on_drive(library: World, pub_remote: Path, tmp_path: Path) -> None:
    SIZES["a"] = rehost.MAX_PDF_BYTES + 1  # the Drive id in the madpu_Order_2025 link
    sel, results = go()
    assert sel.others[rehost.TOO_LARGE] == ["madpu_Order_2025"]
    assert [r.citekey for r in results] == ["madpu_Second_2025"]
    assert remote_links(pub_remote, tmp_path)["madpu_Order_2025"] == DRIVE.format("a")
    assert "too large for DocumentCloud: 1  (stays on Drive)" in rehost.report(sel)


def test_a_stale_documentcloud_id_is_cleared_and_the_pdf_uploaded_afresh(library: World) -> None:
    item = next(k for k, v in library.items.items() if "madpu_Order_2025" in v["data"]["extra"])
    zotero.set_extra_fields(item, {zotero.DOCUMENTCLOUD_ID: "999"})  # no such document in library.dc
    sel, _ = rehost.run(apply=False)
    assert "madpu_Order_2025" in sel.stale and not sel.candidates[0].resume
    assert extra.get(library.items[item]["data"]["extra"], zotero.DOCUMENTCLOUD_ID) == "999"  # dry run: untouched
    assert "would be cleared with --apply" in rehost.report(sel)
    sel, results = go()
    assert sel.cleared == ["madpu_Order_2025"] and all(r.ok for r in results)
    assert extra.get(library.items[item]["data"]["extra"], zotero.DOCUMENTCLOUD_ID) != "999"


def test_a_stale_id_on_a_too_large_pdf_is_cleared_and_it_stays_on_drive(library: World) -> None:
    item = next(k for k, v in library.items.items() if "madpu_Order_2025" in v["data"]["extra"])
    zotero.set_extra_fields(item, {zotero.DOCUMENTCLOUD_ID: "999"})
    SIZES["a"] = rehost.MAX_PDF_BYTES + 1
    sel, _ = go(citekeys=["madpu_Order_2025"])
    assert sel.others[rehost.TOO_LARGE] == ["madpu_Order_2025"] and sel.cleared == ["madpu_Order_2025"]
    assert extra.get(library.items[item]["data"]["extra"], zotero.DOCUMENTCLOUD_ID) is None
    assert library.dc == {}
