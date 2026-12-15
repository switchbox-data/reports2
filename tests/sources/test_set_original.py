"""sources-set-original: link, Wayback and DocumentCloud data for a URL found after ingest."""

from __future__ import annotations

from pathlib import Path

import pytest

from lib.sources import extra, labels, relabel, set_original, zotero
from tests.sources.conftest import World, use_repo_env
from tests.sources.test_labels import NEW_HTML, Doc
from tests.sources.test_rehost import add_source

URL = "https://www.pjm.com/m27.pdf"


@pytest.fixture
def docs(world: World, repo: Path, monkeypatch: pytest.MonkeyPatch) -> dict[int, Doc]:
    use_repo_env(monkeypatch, repo)
    d: dict[int, Doc] = {}
    monkeypatch.setattr(relabel, "fetch_doc", lambda i: d.get(i))
    return d


def bare_item(world: World, citekey: str = "pjm_M27_2025", dc_id: int | None = None) -> str:
    item = add_source(world, citekey)
    world.children[item] = [c for c in world.children[item] if not labels.is_original_link(c["title"])]
    if dc_id:
        zotero.set_extra_fields(item, {zotero.DOCUMENTCLOUD_ID: str(dc_id)})
    return item


def link_titles(world: World, item: str) -> set[str]:
    return {c["title"] for c in world.children[item] if c["linkMode"] == "linked_url"}


def test_dry_run_plans_and_writes_nothing(world: World, docs: dict[int, Doc]) -> None:
    item = bare_item(world, dc_id=5)
    docs[5] = Doc(id=5, description="", data={"citekey": ["pjm_M27_2025"]})
    out = set_original.set_original("pjm_M27_2025", URL)
    assert out.ok and len(out.actions) == 4
    assert world.calls["attach_link"] == 0 and world.calls["wayback"] == 0 and not hasattr(docs[5], "saved")
    assert "Downloaded from pjm.com" not in link_titles(world, item)


def test_apply_writes_everything_and_a_rerun_finds_nothing(world: World, docs: dict[int, Doc]) -> None:
    item = bare_item(world, dc_id=5)
    docs[5] = Doc(id=5, description="", data={"citekey": ["pjm_M27_2025"]})
    out = set_original.set_original("pjm_M27_2025", URL, apply=True, sleep=lambda _: None)
    assert out.ok, out.error
    wayback = extra.get(world.items[item]["data"]["extra"], extra.WAYBACK_URL)
    assert wayback == f"https://web.archive.org/web/20261028000000/{URL}"
    assert {"Downloaded from pjm.com", "Backup copy (Internet Archive, October 28, 2026)"} <= link_titles(world, item)
    assert docs[5].data["source_url"] == [URL] and docs[5].data["wayback_url"] == [wayback]
    assert docs[5].description == labels.description_html(URL, wayback) and docs[5].description != NEW_HTML
    again = set_original.set_original("pjm_M27_2025", URL, apply=True, sleep=lambda _: None)
    assert again.ok and again.actions == [] and docs[5].saved == 1


def test_refuses_a_different_existing_original(world: World, docs: dict[int, Doc]) -> None:
    item = bare_item(world)
    world.children[item].append(
        {
            "key": world._new_key(),
            "itemType": "attachment",
            "linkMode": "linked_url",
            "url": "https://a.org/x",
            "title": "Original source",
        }
    )
    out = set_original.set_original("pjm_M27_2025", URL, apply=True)
    assert not out.ok and "already has an original-source link" in (out.error or "")
    assert world.calls["wayback"] == 0
    same = set_original.set_original("pjm_M27_2025", "https://a.org/x", apply=True)
    assert same.ok


def test_failed_capture_is_a_note(world: World, docs: dict[int, Doc]) -> None:
    item = bare_item(world)
    world.wayback_blocked = True
    out = set_original.set_original("pjm_M27_2025", URL, apply=True)
    assert out.ok and any("Wayback" in n for n in out.notes)
    assert "Downloaded from pjm.com" in link_titles(world, item)
    assert extra.get(world.items[item]["data"]["extra"], extra.WAYBACK_URL) is None


def test_unrecognized_description_is_left_alone_but_data_keys_are_set(world: World, docs: dict[int, Doc]) -> None:
    bare_item(world, dc_id=5)
    docs[5] = Doc(id=5, description="A hand-written note.", data={"citekey": ["pjm_M27_2025"]})
    out = set_original.set_original("pjm_M27_2025", URL, apply=True, sleep=lambda _: None)
    assert docs[5].description == "A hand-written note." and docs[5].data["source_url"] == [URL]
    assert any("left alone" in n for n in out.notes)


def test_old_plain_description_is_rewritten(world: World, docs: dict[int, Doc]) -> None:
    bare_item(world, dc_id=5)
    docs[5] = Doc(id=5, description="Original: https://old.org/a", data={"citekey": ["pjm_M27_2025"]})
    set_original.set_original("pjm_M27_2025", URL, apply=True, sleep=lambda _: None)
    assert docs[5].description.startswith(f'<p>Downloaded from: <a href="{URL}">')


def test_unknown_citekey_fails_cleanly(world: World, docs: dict[int, Doc]) -> None:
    out = set_original.set_original("nope_X_2025", URL, apply=True)
    assert not out.ok and "no Zotero item" in (out.error or "")


def test_log_records_applied_changes(world: World, docs: dict[int, Doc]) -> None:
    bare_item(world)
    set_original.set_original("pjm_M27_2025", URL, apply=True)
    assert set_original.log_path().read_text().count("\n") == 1
