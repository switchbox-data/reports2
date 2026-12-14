"""Projects: the shared name of a report folder (or memo), a Zotero subcollection and a source folder.

A source belongs to a project, and the project name is the same in all three places. A report project is a
folder in ``reports/``, a subcollection of Zotero's Reports collection and ``context/sources/<name>/``. A memo
project is named after its memo file (``context/memos/2026-12-09_doe_water_heater_standard.md`` gives
``2026-12-09_doe_water_heater_standard``), a subcollection of Zotero's top-level Memos collection and
``context/sources/memos/<name>/``. ``list_projects`` is the union of folder names in ``reports/`` (excluding
``templates``), memo files, and project subcollections in Zotero, plus ``context/sources/`` folders that match
one of those or are clearly a planned report.
``general_reference`` (textbooks and manuals that serve no single report) is an ordinary project with a Zotero
collection and a source folder but no report folder. ``ensure_project`` creates the Zotero subcollection and the
source folder, and only when a card sets ``new_project``.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from lib.sources import env

# A memo project's name is its memo file's name: a date, then a snake_case slug.
MEMO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9]+(?:_[a-z0-9]+)*$")
MEMOS_SOURCES = "memos"  # context/sources/memos/<memo>/

PLANNED = frozenset({"il_hp_rates", "me_hp_rates", "nj_hp_rates", "pa_hp_rates"})


@dataclass(frozen=True)
class Project:
    """A project and where it exists today."""

    name: str
    report_folder: bool
    zotero_collection: bool
    source_folder: bool
    planned: bool = False
    memo: bool = False

    @property
    def complete(self) -> bool:
        return self.zotero_collection and self.source_folder


def _dirs(path: Path, skip: Iterable[str] = ()) -> set[str]:
    if not path.is_dir():
        return set()
    return {p.name for p in path.iterdir() if p.is_dir() and not p.name.startswith((".", "_")) and p.name not in skip}


def is_memo(name: str) -> bool:
    """Whether ``name`` is a memo project (named after its memo file) rather than a report project."""
    return bool(MEMO_RE.match(name))


def list_projects(
    reports_dir: Path | None = None,
    sources_dir: Path | None = None,
    zotero_projects: Iterable[str] | None = None,
    memos_dir: Path | None = None,
) -> list[Project]:
    """Projects known to the repo or Zotero, with where each exists. ``zotero_projects`` are collection names.

    For a memo project, ``report_folder`` means its memo file exists.
    """
    sources_root = sources_dir or env.SOURCES_DIR
    reports = _dirs(reports_dir or env.REPORTS_DIR, skip=("templates", "docs"))
    memos_path = memos_dir or env.MEMOS_DIR
    memos = {p.stem for p in memos_path.glob("*.md") if is_memo(p.stem)} if memos_path.is_dir() else set()
    sources = _dirs(sources_root, skip=(MEMOS_SOURCES,)) | _dirs(sources_root / MEMOS_SOURCES)
    zotero = set(zotero_projects or ())
    names = reports | memos | zotero | {n for n in sources if n in PLANNED}
    names |= {n for n in sources if n in reports or n in zotero}
    # A nested project (``parent/child``) has its source folder at ``context/sources/parent/child/``.
    sources |= {n for n in zotero if "/" in n and ((sources_dir or env.SOURCES_DIR) / n).is_dir()}
    return [
        Project(
            n,
            n in reports or n in memos,
            n in zotero,
            n in sources,
            planned=n in PLANNED and n not in reports and n not in zotero,
            memo=is_memo(n),
        )
        for n in sorted(names)
    ]


def root(name: str) -> str:
    """The top-level project of a nested project (``ct_hp_rates/grid_data`` -> ``ct_hp_rates``); DocumentCloud
    projects and public Drive folders are kept per top-level project."""
    return name.split("/", 1)[0]


def source_folder(name: str, sources_dir: Path | None = None) -> Path:
    """``context/sources/<name>/`` (``parent/child`` nests), or ``context/sources/memos/<name>/`` for a memo project."""
    root = sources_dir or env.SOURCES_DIR
    return root / MEMOS_SOURCES / name if is_memo(name) else root / name


def ensure_project(
    name: str,
    sources_dir: Path | None = None,
    create_collection: Callable[[str], str] | None = None,
) -> dict[str, str]:
    """Create the Zotero subcollection and the source folder for a new project (both are idempotent)."""
    if create_collection is None:
        from lib.sources import zotero

        create_collection = zotero.create_project_collection
    key = create_collection(name)
    folder = source_folder(name, sources_dir)
    folder.mkdir(parents=True, exist_ok=True)
    return {"zotero_collection": key, "folder": str(folder)}
