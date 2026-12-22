"""Index rows for ingested sources: the global ``context/README.md`` table and a folder ``README.md`` table.

Rows are keyed by file path, so rerunning an ingest replaces its row rather than adding a second one. An existing
row is found anywhere in the README (any section or table), and a workbook stub ``x.md`` also matches an older
row naming ``x.xlsx``; only a file with no row gets a new one, in the sources section or first file table. A
folder that already has a one-row directory entry in the global table (``` `general_reference/bonbright_1960/` (directory) ```)
is covered by it and gets no per-file row; the folder's own README table, when it has one, still does.

The global index is kept without column padding. dprint pads every row of a table to its widest cell, which made
``context/README.md`` several times larger than its text and changed every row whenever one row grew, so dprint
skips that file (``dprint.json``) and each write here compacts its tables. ``resolve_conflict`` merges the file's
rows three ways when two branches have both added sources.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path

from lib.sources import env

GLOBAL_README = env.REPO_ROOT / "context" / "README.md"
SECTION = "## sources/"

_DIR_SUFFIX = re.compile(r"\s*\(directory\)\s*$")


WORKBOOK_SUFFIXES = (".xlsx", ".xlsm", ".xls")


def _cell_key(cell: str) -> str:
    return _DIR_SUFFIX.sub("", cell.strip()).strip("` ").strip()


def _names(key: str) -> set[str]:
    """``key`` and, for a workbook stub ``x.md``, the workbook ``x.xlsx`` an older row may name instead."""
    if not key.endswith(".md"):
        return {key}
    return {key} | {key[: -len(".md")] + s for s in WORKBOOK_SUFFIXES}


def _find_row(lines: Sequence[str], key: str, start: int = 0, end: int | None = None) -> int | None:
    names = _names(key)
    for i in range(start, len(lines) if end is None else end):
        if _is_row(lines[i]) and not _is_separator(lines[i]) and _cell_key(_split_row(lines[i])[0]) in names:
            return i
    return None


def _split_row(line: str) -> list[str]:
    inner = line.strip()[1:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", inner)]


def _is_row(line: str) -> bool:
    return line.lstrip().startswith("|") and line.rstrip().endswith("|")


def _is_separator(line: str) -> bool:
    return _is_row(line) and set(line.replace("|", "").replace(" ", "")) <= set("-:")


def _escape(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


def _row(cells: Sequence[str]) -> str:
    return "| " + " | ".join(_escape(c) for c in cells) + " |"


def compact_row(line: str) -> str:
    """A table row with its column padding removed (separators become ``---``); any other line unchanged."""
    if not _is_row(line):
        return line
    cells = _split_row(line)
    if _is_separator(line):
        cells = [
            (":" if c.startswith(":") else "") + "---" + (":" if len(c) > 1 and c.endswith(":") else "") for c in cells
        ]
    return "| " + " | ".join(cells) + " |"


def compact_tables(text: str) -> str:
    """``text`` with the padding removed from every table row, outside fenced code blocks."""
    out, fenced = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        out.append(line if fenced else compact_row(line))
    return "\n".join(out)


def _upsert(lines: list[str], start: int, end: int, key: str, row: str) -> bool:
    """Replace the row for ``key`` anywhere in ``lines``, or add it after the last row in ``lines[start:end]``."""
    found = _find_row(lines, key)
    if found is not None:
        if compact_row(lines[found]) == row:
            return False
        lines[found] = row
        return True
    last_row = next(
        (i for i in range(end - 1, start - 1, -1) if _is_row(lines[i]) and not _is_separator(lines[i])), None
    )
    if last_row is None:
        raise ValueError("no table found in the index section")
    lines.insert(last_row + 1, row)
    return True


def _section_bounds(lines: list[str], heading: str) -> tuple[int, int]:
    start = next(i for i, line in enumerate(lines) if line.strip() == heading)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return start, end


def covered_by_directory_row(rel_path: str, text: str) -> str | None:
    """The global directory row (``folder/ (directory)``) that already covers ``rel_path``, if any."""
    folder = rel_path.split("/", 1)[0] + "/" if "/" in rel_path else None
    if folder is None:
        return None
    start, end = _section_bounds(text.split("\n"), SECTION)
    for line in text.split("\n")[start:end]:
        if _is_row(line) and "(directory)" in line and _cell_key(_split_row(line)[0]) == folder:
            return folder
    return None


def has_global_row(rel_path: str, path: Path | None = None) -> bool:
    """Whether ``rel_path`` has a row in the global index, or a directory row covers it."""
    text = Path(path or GLOBAL_README).read_text(encoding="utf-8")
    return _find_row(text.split("\n"), rel_path) is not None or covered_by_directory_row(rel_path, text) is not None


def upsert_global_row(rel_path: str, description: str, path: Path | None = None) -> str:
    """Add or update the row for ``rel_path`` (relative to ``context/sources/``) in the global index.

    Returns ``"added"``, ``"updated"``, ``"unchanged"`` or ``"covered"`` (a directory row already covers it).
    """
    readme = Path(path) if path else GLOBAL_README
    text = readme.read_text(encoding="utf-8")
    if covered_by_directory_row(rel_path, text):
        return "covered"
    lines = text.split("\n")
    start, end = _section_bounds(lines, SECTION)
    existed = _find_row(lines, rel_path) is not None
    changed = _upsert(lines, start, end, rel_path, _row([rel_path, description]))
    new = compact_tables("\n".join(lines))
    if new != text:
        readme.write_text(new, encoding="utf-8")
    return "unchanged" if not changed else ("updated" if existed else "added")


def _is_body_row(lines: Sequence[str], i: int) -> bool:
    """A table row that is neither a separator nor a header (the row just above a separator)."""
    nxt = lines[i + 1] if i + 1 < len(lines) else ""
    return _is_row(lines[i]) and not _is_separator(lines[i]) and not _is_separator(nxt)


def _row_keys(lines: Sequence[str]) -> dict[str, str]:
    """Each body row's key (its first cell) mapped to the compacted row."""
    rows: dict[str, str] = {}
    for i, line in enumerate(lines):
        if _is_body_row(lines, i):
            rows.setdefault(_cell_key(_split_row(line)[0]), compact_row(line))
    return rows


def _skeleton(lines: Sequence[str]) -> list[str]:
    return [line for i, line in enumerate(lines) if not _is_body_row(lines, i)]


def resolve_conflict(base: str, ours: str, theirs: str) -> tuple[str, list[str]]:
    """Merge three versions of the global index row by row; returns the merged text and any warnings.

    A row is keyed by its first cell. Each side's additions are kept, a row changed on one side takes that side's
    text, a row changed on both sides takes ours, and a row one side deleted is dropped if the other left it alone.
    Padding differences do not count as changes. Prose (every non-row line) comes from the side that changed it;
    if both did, it comes from theirs and a warning says so.
    """
    b_lines, o_lines, t_lines = (compact_tables(x).split("\n") for x in (base, ours, theirs))
    b_rows, o_rows, t_rows = _row_keys(b_lines), _row_keys(o_lines), _row_keys(t_lines)
    warnings: list[str] = []
    if _skeleton(o_lines) != _skeleton(b_lines) and _skeleton(t_lines) == _skeleton(b_lines):
        result, other, other_rows = list(o_lines), t_lines, t_rows
    else:
        if _skeleton(o_lines) != _skeleton(b_lines):
            warnings.append("both sides changed text outside the tables; kept theirs, so check ours by hand")
        result, other, other_rows = list(t_lines), o_lines, o_rows

    def wanted(key: str) -> str | None:
        b, o, t = b_rows.get(key), o_rows.get(key), t_rows.get(key)
        if o == b:
            return t
        if t == b:
            return o
        return o if o is not None else t

    for key in set(b_rows) | set(o_rows) | set(t_rows):
        want, i = wanted(key), _find_row(result, key)
        if i is not None and want is None:
            del result[i]
        elif i is not None and want is not None and compact_row(result[i]) != want:
            result[i] = want
    previous: str | None = None
    for j, line in enumerate(other):
        if not _is_body_row(other, j):
            continue
        key = _cell_key(_split_row(line)[0])
        want = wanted(key) if key in other_rows else None
        if want is not None and _find_row(result, key) is None:
            anchor = _find_row(result, previous) if previous else None
            if anchor is None:
                start, end = _section_bounds(result, SECTION)
                anchor = next(i for i in range(end - 1, start - 1, -1) if _is_row(result[i]))
            result.insert(anchor + 1, want)
        if _find_row(result, key) is not None:
            previous = key
    return "\n".join(result), warnings


def upsert_folder_row(readme: Path, filename: str, cells: Sequence[str]) -> str:
    """Add or update the row for ``filename`` in a folder README's file table (the table headed ``File``).

    ``cells`` are the columns after the file name, in the table's own order; extra cells are folded into the last
    column and missing ones left empty.
    """
    readme = Path(readme)
    lines = readme.read_text(encoding="utf-8").split("\n")
    header = next(
        (i for i, line in enumerate(lines) if _is_row(line) and _cell_key(_split_row(line)[0]) == "File"), None
    )
    if header is None:
        raise ValueError(f"{readme} has no file table (a table whose first column is 'File')")
    width = len(_split_row(lines[header]))
    end = header + 1
    while end < len(lines) and _is_row(lines[end]):
        end += 1
    rest = list(cells)[: width - 1]
    if len(cells) > width - 1 and width > 1:
        rest[-1] = " ".join([rest[-1], *cells[width - 1 :]])
    rest += [""] * (width - 1 - len(rest))
    existed = _find_row(lines, filename) is not None
    changed = _upsert(lines, header, end, filename, _row([f"`{filename}`", *rest]))
    if changed:
        readme.write_text("\n".join(lines), encoding="utf-8")
    return "unchanged" if not changed else ("updated" if existed else "added")
