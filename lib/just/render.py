#!/usr/bin/env python3
"""Render a Quarto report — full project or a single .qmd file.

Full-project mode (no arguments):
    Snapshots current docs/ to .diff/baseline/ before rendering, runs
    ``quarto render .``, and inlines SVG figures into the HTML.

Single-file mode (one argument):
    Runs ``quarto render <file>``, forwards fig-format from _quarto.yml
    via ``-M`` (Quarto does not inherit project-level format settings for
    single-file renders), moves the output into docs/, and inlines SVGs.
    No baseline snapshot is taken.

    Note on ``{{< embed >}}``: Quarto's embed pipeline re-executes
    embedded notebooks when no freeze cache exists.  If a freeze cache
    from a prior render exists and the notebook source hasn't changed,
    cached outputs are reused.  Either way, project-level settings
    (including ``fig-format``) are respected.

    The embed pipeline also maintains its own cache under
    ``.quarto/embed/``.  When rendering a file with ``{{< embed >}}``,
    this script clears the embed cache so the pipeline picks up fresh
    notebook outputs from the main freeze cache, avoiding stale data.

Usage (from a report directory):
    uv run python -m lib.just.render                  # full project
    uv run python -m lib.just.render foo.qmd          # single file
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

import yaml

from lib.just.quarto_env import quarto_env

BASELINE = Path(".diff/baseline")
INLINE_SVGS = Path("../.style/inline_svgs.py")


def _get_project_fig_format() -> str | None:
    """Read format.html.fig-format from _quarto.yml, if present."""
    quarto_yml = Path("_quarto.yml")
    if not quarto_yml.exists():
        return None
    with quarto_yml.open() as f:
        cfg = yaml.safe_load(f)
    try:
        return cfg["format"]["html"]["fig-format"]
    except (KeyError, TypeError):
        return None


def _move_to_docs(qmd_path: Path, docs: Path) -> Path:
    """Move rendered HTML and _files/ directory into docs/.

    Files that belong to the project's ``render`` list are written straight into
    ``docs/`` by Quarto (nothing next to the source), so only replace what is in
    ``docs/`` when there is output next to the source to move.

    Returns the destination HTML path.
    """
    src_html = qmd_path.with_suffix(".html")
    src_files = qmd_path.with_suffix("").parent / (qmd_path.with_suffix("").name + "_files")

    dest_html = docs / src_html
    dest_files = docs / src_files

    dest_html.parent.mkdir(parents=True, exist_ok=True)

    if src_html.exists():
        dest_html.unlink(missing_ok=True)
        shutil.move(str(src_html), str(dest_html))
    if src_files.exists():
        if dest_files.exists():
            shutil.rmtree(dest_files)
        shutil.move(str(src_files), str(dest_files))

    return dest_html


class RenderError(RuntimeError):
    """A render step failed. The CLI exits 1; ``lib.just.watch`` keeps running."""


def _inline_svgs() -> None:
    """Run SVG inlining on docs/. Raises RenderError on failure."""
    if not INLINE_SVGS.exists():
        return
    print("🖼️  Inlining SVGs into HTML...")
    result = subprocess.run([sys.executable, str(INLINE_SVGS), "docs"])
    if result.returncode != 0:
        raise RenderError("SVG inlining failed")


def _remove_litter(qmd_path: Path) -> None:
    """Delete Jupyter/Quarto temp files left next to the source by a render."""
    for stray in qmd_path.parent.glob(f"{qmd_path.stem}.quarto_ipynb*"):
        stray.unlink(missing_ok=True)


def _timing(start: float, quarto_secs: float) -> str:
    total = time.perf_counter() - start
    return f"⏱️  {total:.1f}s total (quarto {quarto_secs:.1f}s, other {total - quarto_secs:.1f}s)"


def _daemon_args(execute_daemon: int | None) -> list[str]:
    """Quarto flag to keep the Jupyter kernel warm between renders (``lib.just.watch``)."""
    return [] if execute_daemon is None else ["--execute-daemon", str(execute_daemon)]


def render_project(execute_daemon: int | None = None) -> Path:
    """Full-project render with baseline snapshot.

    ``execute_daemon`` keeps the kernel alive that many seconds between renders (what
    ``quarto preview`` does); the CLI leaves it off so ``just render`` is always cold.
    """
    start = time.perf_counter()
    docs = Path("docs")

    if docs.is_dir():
        print("📸 Snapshotting docs/ → .diff/baseline/")
        if BASELINE.exists():
            shutil.rmtree(BASELINE)
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(docs, BASELINE)

    print("📖 Rendering Quarto project...")
    env = quarto_env()
    if python := env.get("QUARTO_PYTHON"):
        print(f"🐍 QUARTO_PYTHON={python}")
    quarto_start = time.perf_counter()
    result = subprocess.run(["quarto", "render", ".", *_daemon_args(execute_daemon)], env=env)
    if result.returncode != 0:
        raise RenderError("Quarto render failed")
    quarto_secs = time.perf_counter() - quarto_start

    _inline_svgs()

    print(f"✅ Render complete! Output: {docs / 'index.html'}  {_timing(start, quarto_secs)}")
    return docs / "index.html"


def _has_embeds(qmd_path: Path) -> bool:
    """Check whether a .qmd file contains ``{{< embed >}}`` shortcodes."""
    try:
        return "{{< embed " in qmd_path.read_text(encoding="utf-8")
    except OSError:
        return False


def _snapshot_single(qmd_path: Path, docs: Path) -> None:
    """Copy this file's existing HTML output into the diff baseline.

    Full-project renders snapshot *all* of docs/; this does the same for
    a single file so that ``just render foo.qmd && just diff`` works.
    """
    rel_html = qmd_path.with_suffix(".html")
    existing_html = docs / rel_html
    if not existing_html.exists():
        return

    BASELINE.mkdir(parents=True, exist_ok=True)
    bl_html = BASELINE / rel_html
    bl_html.parent.mkdir(parents=True, exist_ok=True)
    print(f"📸 Snapshotting {existing_html} → {bl_html}")
    shutil.copy2(str(existing_html), str(bl_html))

    rel_files = qmd_path.with_suffix("").parent / (qmd_path.stem + "_files")
    existing_files = docs / rel_files
    if existing_files.is_dir():
        bl_files = BASELINE / rel_files
        if bl_files.exists():
            shutil.rmtree(bl_files)
        shutil.copytree(str(existing_files), str(bl_files))


def render_single(qmd_path: Path, execute_daemon: int | None = None) -> Path:
    """Single-file render with fig-format forwarding and move to docs/.

    ``execute_daemon`` keeps the kernel alive that many seconds between renders (what
    ``quarto preview`` does); the CLI leaves it off so ``just render`` is always cold.

    Returns the path of the HTML under docs/.
    """
    start = time.perf_counter()
    docs = Path("docs")
    has_embeds = _has_embeds(qmd_path)

    _snapshot_single(qmd_path, docs)

    if has_embeds:
        embed_dir = Path(".quarto/embed")
        if embed_dir.exists():
            print("🧹 Clearing embed cache to avoid stale notebook outputs...")
            shutil.rmtree(embed_dir)

    cmd: list[str] = ["quarto", "render", str(qmd_path), *_daemon_args(execute_daemon)]
    fig_format = _get_project_fig_format()
    if fig_format:
        cmd.extend(["-M", f"fig-format:{fig_format}"])

    print(f"📖 Rendering {qmd_path}...")
    quarto_start = time.perf_counter()
    result = subprocess.run(cmd, env=quarto_env())
    quarto_secs = time.perf_counter() - quarto_start
    if result.returncode != 0:
        _remove_litter(qmd_path)
        raise RenderError("Quarto render failed")

    dest_html = _move_to_docs(qmd_path, docs)
    print(f"📦 Moved output to {dest_html}")
    _remove_litter(qmd_path)

    _inline_svgs()

    print(f"✅ Render complete! Output: {dest_html}  {_timing(start, quarto_secs)}")
    return dest_html


def main() -> None:
    try:
        if len(sys.argv) > 1:
            render_single(Path(sys.argv[1]))
        else:
            render_project()
    except RenderError as err:
        print(f"💥 {err}!", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
