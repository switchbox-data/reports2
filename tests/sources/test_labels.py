"""Reader-facing provenance wording, and the one-time relabel of old titles and descriptions."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from lib.sources import labels, relabel
from tests.sources.conftest import World, use_repo_env
from tests.sources.test_rehost import add_source, point

WAYBACK = "https://web.archive.org/web/20261214232335/https://www.pjm.com/m27.pdf"
ORIGINAL = "https://www.pjm.com/m27.pdf"
NEW_HTML = (
    '<p>Downloaded from: <a href="https://www.pjm.com/m27.pdf">pjm.com</a></p>'
    f'<p>Backup copy: <a href="{WAYBACK}">Internet Archive, December 14, 2026</a></p>'
)
OLD_TEXT = f"Original: {ORIGINAL}\nArchived: {WAYBACK}"
TEST_HTML = (
    f'<p>Original: <a href="{ORIGINAL}">pjm.com</a></p>'
    f'<p>Archived: <a href="{WAYBACK}">Wayback Machine, December 14, 2026</a></p>'
)


def test_wording() -> None:
    assert labels.domain("https://www.pjm.com/a?b=1") == "pjm.com"
    assert labels.domain("https://docs.pjm.com/a") == "docs.pjm.com"
    assert labels.original_title(ORIGINAL) == "Downloaded from pjm.com"
    assert labels.backup_title(WAYBACK) == "Backup copy (Internet Archive, December 14, 2026)"
    assert labels.backup_title("https://web.archive.org/save/x") == "Backup copy (Internet Archive)"
    assert labels.backup_title("https://web.archive.org/web/20269999999999/x") == "Backup copy (Internet Archive)"


def test_description_html_escapes_and_drops_missing_parts() -> None:
    assert labels.description_html(None, None) == ""
    only = labels.description_html('https://a.org/x?a=1&b="2"', None)
    assert only == '<p>Downloaded from: <a href="https://a.org/x?a=1&amp;b=&quot;2&quot;">a.org</a></p>'
    assert labels.description_html(ORIGINAL, WAYBACK) == NEW_HTML


def test_predicates_accept_old_and_new_titles() -> None:
    for t in ("Original source", "Downloaded from pjm.com"):
        assert labels.is_original_link(t) and not labels.is_backup_link(t)
    for t in (
        "Wayback Machine capture",
        "Backup copy (Internet Archive, May 1, 2026)",
        "Backup copy (Internet Archive)",
    ):
        assert labels.is_backup_link(t) and not labels.is_original_link(t)
    assert not labels.is_original_link(None) and not labels.is_backup_link("Public copy (DocumentCloud)")


# --- relabel ------------------------------------------------------------------------------------------------


class Doc(SimpleNamespace):
    def save(self) -> None:
        self.saved = getattr(self, "saved", 0) + 1


@pytest.fixture
def docs() -> dict[int, Doc]:
    return {}


@pytest.fixture
def setup(world: World, repo: Path, docs: dict[int, Doc], monkeypatch: pytest.MonkeyPatch) -> World:
    use_repo_env(monkeypatch, repo)
    monkeypatch.setattr(relabel, "fetch_doc", lambda i: docs.get(i))
    monkeypatch.setattr(relabel, "fetch_docs", lambda ids: {i: docs[i] for i in ids if i in docs})
    return world


def add_doc(docs: dict[int, Doc], doc_id: int, citekey: str, description: str, user: int = 7, **data: Any) -> Doc:
    d = Doc(
        id=doc_id,
        user=user,
        organization=70,
        description=description,
        data={"citekey": [citekey], "source_url": [ORIGINAL], "wayback_url": [WAYBACK], **data},
    )
    docs[doc_id] = d
    return d


def source(world: World, citekey: str, doc_id: int) -> str:
    item = add_source(world, citekey, title="Wayback Machine capture")
    world.children[item][-1].update(url=WAYBACK)  # the attachment add_source made becomes the Wayback link
    world.children[item].append(
        {
            "key": world._new_key(),
            "itemType": "attachment",
            "linkMode": "linked_url",
            "url": ORIGINAL,
            "title": "Original source",
        }
    )
    point({citekey: f"https://www.documentcloud.org/documents/{doc_id}-{citekey}"})
    return item


def titles(world: World, item: str) -> set[str]:
    return {c["title"] for c in world.children[item] if c["linkMode"] == "linked_url"}


def test_dry_run_reports_and_writes_nothing(setup: World, docs: dict[int, Doc]) -> None:
    item = source(setup, "pjm_A_2025", 1)
    add_doc(docs, 1, "pjm_A_2025", OLD_TEXT)
    plan = relabel.build_plan()
    text = relabel.report(plan)
    assert "Zotero link titles to rename: 2" in text and "descriptions to rewrite: 1" in text
    assert "Downloaded from pjm.com" in text
    assert setup.calls["set_title"] == 0 and docs[1].description == OLD_TEXT
    assert "Original source" in titles(setup, item)


def test_apply_relabels_once(setup: World, docs: dict[int, Doc]) -> None:
    item = source(setup, "pjm_A_2025", 1)
    add_doc(docs, 1, "pjm_A_2025", OLD_TEXT)
    plan = relabel.build_plan()
    assert relabel.apply(plan, sleep=lambda _: None, emit=lambda _: None) == []
    assert docs[1].description == NEW_HTML and docs[1].saved == 1
    assert {"Downloaded from pjm.com", "Backup copy (Internet Archive, December 14, 2026)"} <= titles(setup, item)
    assert relabel.log_path().read_text().count("\n") == 3
    again = relabel.build_plan()
    assert not again.work and not again.skipped  # idempotent


def test_the_one_off_test_form_is_rewritten(setup: World, docs: dict[int, Doc]) -> None:
    source(setup, "pjm_A_2025", 1)
    add_doc(docs, 1, "pjm_A_2025", TEST_HTML)
    plan = relabel.build_plan()
    assert plan.descriptions[0][1].new == NEW_HTML


def test_other_descriptions_and_other_owners_are_left_alone(setup: World, docs: dict[int, Doc]) -> None:
    for i, key in enumerate(("pjm_B_2025", "pjm_C_2025", "pjm_D_2025", "pjm_F_2025", "pjm_G_2025"), start=2):
        source(setup, key, i)
    add_doc(docs, 5, "pjm_F_2025", "")  # the majority uploader is "us"
    add_doc(docs, 6, "pjm_G_2025", "")
    add_doc(docs, 2, "pjm_B_2025", "A hand-written note.\n\n" + OLD_TEXT)
    add_doc(docs, 3, "pjm_C_2025", OLD_TEXT, user=99).organization = 99  # someone else's upload
    add_doc(docs, 4, "pjm_D_2025", OLD_TEXT).data["citekey"] = ["other_Key_2025"]
    plan = relabel.build_plan()
    assert plan.descriptions == []
    assert {c for c, _ in plan.not_ours} == {"pjm_C_2025", "pjm_D_2025"}
    assert "pjm_B_2025" in [s[0] for s in plan.skipped]
    assert relabel.apply(plan, sleep=lambda _: None, emit=lambda _: None) == []
    assert docs[2].description.startswith("A hand-written")


def test_only_the_source_url_form(setup: World, docs: dict[int, Doc]) -> None:
    source(setup, "pjm_A_2025", 1)
    d = add_doc(docs, 1, "pjm_A_2025", f"Original: {ORIGINAL}")
    d.data.pop("wayback_url")
    plan = relabel.build_plan()
    assert plan.descriptions[0][1].new == f'<p>Downloaded from: <a href="{ORIGINAL}">pjm.com</a></p>'


def test_citekey_and_limit_filters(setup: World, docs: dict[int, Doc]) -> None:
    for i, key in enumerate(("pjm_A_2025", "pjm_B_2025"), start=1):
        source(setup, key, i)
        add_doc(docs, i, key, OLD_TEXT)
    assert list(relabel.build_plan(citekeys=["pjm_B_2025"]).work) == ["pjm_B_2025"]
    plan = relabel.build_plan()
    relabel.apply(plan, limit=1, sleep=lambda _: None, emit=lambda _: None)
    assert docs[1].description == NEW_HTML and docs[2].description == OLD_TEXT


def test_titles_other_than_the_old_ones_are_untouched(setup: World, docs: dict[int, Doc]) -> None:
    item = add_source(setup, "pjm_E_2025", title="Downloaded from pjm.com")
    plan = relabel.build_plan()
    assert not plan.work  # nothing to rename
    assert titles(setup, item) == {"Downloaded from pjm.com"}


def test_a_citekey_run_still_judges_ownership_against_everyone(setup: World, docs: dict[int, Doc]) -> None:
    for i, key in enumerate(("pjm_A_2025", "pjm_B_2025", "pjm_C_2025"), start=1):
        source(setup, key, i)
        add_doc(docs, i, key, OLD_TEXT)
    docs[3].user = docs[3].organization = 99
    plan = relabel.build_plan(citekeys=["pjm_C_2025"])
    assert plan.not_ours == [("pjm_C_2025", 3)] and plan.descriptions == []
