from __future__ import annotations

from lib.sources import projects


def test_projects_are_the_union_of_report_folders_zotero_and_source_folders(tmp_path):
    reports, sources = tmp_path / "reports", tmp_path / "sources"
    for name in ("ri_hp_rates", "templates", "docs", ".hidden"):
        (reports / name).mkdir(parents=True)
    for name in ("ri_hp_rates", "ma_hp_rates", "il_hp_rates", "general_reference", "random_notes"):
        (sources / name).mkdir(parents=True)
    (sources / "loose_extract.md").write_text("x")
    found = {
        p.name: p
        for p in projects.list_projects(
            reports, sources, ["ma_hp_rates", "ny_aeba", "general_reference"], tmp_path / "no_memos"
        )
    }
    assert set(found) == {
        "ri_hp_rates",
        "ma_hp_rates",
        "il_hp_rates",
        "ny_aeba",
        "general_reference",
    }  # no templates or loose folders and files
    assert found["general_reference"].complete and not found["general_reference"].report_folder
    assert (
        found["ri_hp_rates"].report_folder
        and found["ri_hp_rates"].source_folder
        and not found["ri_hp_rates"].zotero_collection
    )
    assert found["il_hp_rates"].planned and not found["il_hp_rates"].zotero_collection
    assert found["ny_aeba"].zotero_collection and not found["ny_aeba"].source_folder
    assert found["ma_hp_rates"].complete and not found["ny_aeba"].complete


def test_ensure_project_creates_collection_and_folder_once(tmp_path):
    created = []

    def create(name):
        created.append(name)
        return "COL1"

    out = projects.ensure_project("nj_hp_rates", tmp_path, create)
    assert out["zotero_collection"] == "COL1" and (tmp_path / "nj_hp_rates").is_dir()
    projects.ensure_project("nj_hp_rates", tmp_path, create)
    assert created == ["nj_hp_rates", "nj_hp_rates"]  # the collection helper itself is idempotent


def test_memo_projects_are_named_after_memo_files_and_keep_sources_under_memos(tmp_path):
    reports, sources, memos = tmp_path / "reports", tmp_path / "sources", tmp_path / "memos"
    reports.mkdir()
    memos.mkdir()
    (memos / "2026-12-09_doe_water_heater_standard.md").write_text("x")
    (memos / "README.md").write_text("x")
    (sources / "memos" / "2026-12-09_doe_water_heater_standard").mkdir(parents=True)
    found = {p.name: p for p in projects.list_projects(reports, sources, [], memos)}
    assert set(found) == {"2026-12-09_doe_water_heater_standard"}
    memo = found["2026-12-09_doe_water_heater_standard"]
    assert memo.memo and memo.report_folder and memo.source_folder and not memo.zotero_collection
    assert projects.source_folder(memo.name, sources) == sources / "memos" / memo.name
    assert projects.source_folder("ma_hp_rates", sources) == sources / "ma_hp_rates"


def test_is_memo_needs_the_date_prefix():
    assert projects.is_memo("2026-12-09_doe_water_heater_standard")
    assert not projects.is_memo("ma_hp_rates")
    assert not projects.is_memo("2026-12-09")
    assert not projects.is_memo("2026-12-09_Doe")


def test_nested_project_has_a_nested_source_folder(tmp_path):
    reports, sources = tmp_path / "reports", tmp_path / "sources"
    (reports / "ct_hp_rates").mkdir(parents=True)
    (sources / "ct_hp_rates" / "grid_data").mkdir(parents=True)
    found = {p.name: p for p in projects.list_projects(reports, sources, ["ct_hp_rates", "ct_hp_rates/grid_data"])}
    assert found["ct_hp_rates/grid_data"].complete
    assert projects.source_folder("ct_hp_rates/grid_data", sources) == sources / "ct_hp_rates" / "grid_data"
    assert projects.root("ct_hp_rates/grid_data") == "ct_hp_rates" and projects.root("ct_hp_rates") == "ct_hp_rates"
