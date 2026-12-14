"""Tests for lib.just.render (single-file render, error handling, litter cleanup)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from lib.just import render


def _fake_quarto(returncode: int):
    """Return a subprocess.run stand-in that mimics Quarto writing next to the source."""

    def run(cmd, **_kwargs):
        if cmd[:2] == ["quarto", "render"]:
            qmd = Path(cmd[2])
            qmd.with_suffix(".html").write_text("<html>ok</html>")
            (qmd.parent / f"{qmd.stem}_files").mkdir(exist_ok=True)
            (qmd.parent / f"{qmd.stem}.quarto_ipynb").write_text("{}")
            (qmd.parent / f"{qmd.stem}.quarto_ipynb_7").write_text("{}")
        return SimpleNamespace(returncode=returncode)

    return run


@pytest.fixture
def report_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / "doc.qmd").write_text("# hi\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(render, "INLINE_SVGS", tmp_path / "missing_inline_svgs.py")
    return tmp_path


def test_render_single_moves_output_to_docs_and_removes_litter(
    report_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(subprocess, "run", _fake_quarto(0))

    dest = render.render_single(Path("doc.qmd"))

    assert dest == Path("docs/doc.html")
    assert dest.read_text() == "<html>ok</html>"
    assert not Path("doc.html").exists()
    assert not Path("doc_files").exists()
    assert list(report_dir.glob("doc.quarto_ipynb*")) == []


def test_render_single_failure_raises_and_removes_litter(report_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(subprocess, "run", _fake_quarto(1))

    with pytest.raises(render.RenderError):
        render.render_single(Path("doc.qmd"))

    assert list(report_dir.glob("doc.quarto_ipynb*")) == []


def test_main_exits_1_on_render_failure(
    report_dir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(subprocess, "run", _fake_quarto(1))
    monkeypatch.setattr("sys.argv", ["render", "doc.qmd"])

    with pytest.raises(SystemExit) as exc:
        render.main()

    assert exc.value.code == 1
    assert "Quarto render failed" in capsys.readouterr().err


def test_render_single_forwards_fig_format(report_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (report_dir / "_quarto.yml").write_text("format:\n  html:\n    fig-format: svg\n")
    seen: list[list[str]] = []
    fake = _fake_quarto(0)

    def run(cmd, **kwargs):
        seen.append(list(cmd))
        return fake(cmd, **kwargs)

    monkeypatch.setattr(subprocess, "run", run)

    render.render_single(Path("doc.qmd"))

    assert seen[0] == ["quarto", "render", "doc.qmd", "-M", "fig-format:svg"]


def test_render_single_keeps_output_quarto_wrote_straight_into_docs(
    report_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Project files (in ``project.render``) are written to docs/ directly by Quarto."""

    def run(cmd, **_kwargs):
        docs = Path("docs")
        docs.mkdir(exist_ok=True)
        (docs / "doc.html").write_text("<html>direct</html>")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(subprocess, "run", run)

    dest = render.render_single(Path("doc.qmd"))

    assert dest.read_text() == "<html>direct</html>"


def test_execute_daemon_flag_only_when_requested(report_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[list[str]] = []
    fake = _fake_quarto(0)

    def run(cmd, **kwargs):
        seen.append(list(cmd))
        return fake(cmd, **kwargs)

    monkeypatch.setattr(subprocess, "run", run)

    render.render_single(Path("doc.qmd"))
    render.render_single(Path("doc.qmd"), execute_daemon=600)

    assert "--execute-daemon" not in seen[0]
    assert seen[1][3:5] == ["--execute-daemon", "600"]
