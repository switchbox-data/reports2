"""Tests for lib.just.install_extension (vsix packaging and install decisions)."""

from __future__ import annotations

import json
import os
import subprocess
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from lib.just import install_extension as ie


def _ext(tmp_path: Path, version: str = "1.2.3") -> Path:
    ext = tmp_path / "ext"
    ext.mkdir()
    (ext / "package.json").write_text(
        json.dumps({"name": "demo", "publisher": "acme", "version": version, "displayName": "Demo & Co"})
    )
    (ext / "extension.js").write_text("exports.activate = () => {};")
    (ext / "old.vsix").write_text("must not be packed")
    return ext


def test_build_vsix_layout_and_manifest(tmp_path: Path) -> None:
    out = ie.build_vsix(_ext(tmp_path), tmp_path)

    assert out.name == "demo-1.2.3.vsix"
    with zipfile.ZipFile(out) as z:
        names = set(z.namelist())
        assert {
            "[Content_Types].xml",
            "extension.vsixmanifest",
            "extension/package.json",
            "extension/extension.js",
        } <= names
        assert not any(n.endswith(".vsix") for n in names)
        manifest = z.read("extension.vsixmanifest").decode()
    assert 'Id="demo"' in manifest
    assert 'Version="1.2.3"' in manifest
    assert 'Publisher="acme"' in manifest
    assert "Demo &amp; Co" in manifest  # XML-escaped


def test_repo_extension_packages_cleanly(tmp_path: Path) -> None:
    out = ie.build_vsix(ie.EXTENSION_DIR, tmp_path)

    with zipfile.ZipFile(out) as z:
        assert "extension/extension.js" in z.namelist()
        pkg = json.loads(z.read("extension/package.json"))
    assert ie.extension_id(pkg) == "switchbox.sb-quarto"
    assert {c["command"] for c in pkg["contributes"]["commands"]} >= {
        "sbQuarto.previewDocument",
        "sbQuarto.previewProject",
        "sbQuarto.stop",
    }


def test_installed_version_parses_list_output(monkeypatch: pytest.MonkeyPatch) -> None:
    out = "ms-python.python@2026.1.0\nswitchbox.sb-quarto@0.1.0\n"
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: SimpleNamespace(stdout=out, returncode=0))

    assert ie.installed_version("positron", "switchbox.sb-quarto") == "0.1.0"
    assert ie.installed_version("positron", "other.thing") is None


def test_find_cli_prefers_newest_server_binary_over_path_shim(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    old = tmp_path / ".positron-server/bin/aaa/bin/positron-server"
    new = tmp_path / ".positron-server/bin/bbb/bin/positron-server"
    for path, mtime in ((old, 1_000), (new, 2_000)):
        path.parent.mkdir(parents=True)
        path.write_text("#!/bin/sh\n")
        os.utime(path, (mtime, mtime))
    monkeypatch.setattr(ie.Path, "home", lambda: tmp_path)
    # The `positron` shim on PATH inside a Positron terminal needs IPC; it must lose to the server binary
    monkeypatch.setattr(ie.shutil, "which", lambda _name: "/x/remote-cli/positron")

    assert ie.find_positron_cli() == str(new)


def test_find_cli_falls_back_to_positron_on_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ie.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(ie.shutil, "which", lambda _name: "/usr/local/bin/positron")

    assert ie.find_positron_cli() == "/usr/local/bin/positron"


def test_find_cli_none_when_positron_never_connected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ie.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(ie.shutil, "which", lambda _name: None)

    assert ie.find_positron_cli() is None


def test_main_skips_when_current_version_installed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pkg = ie.read_package()
    monkeypatch.setattr(ie, "find_positron_cli", lambda: "positron")
    monkeypatch.setattr(ie, "installed_version", lambda *_: pkg["version"])
    calls: list[list[str]] = []
    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: calls.append(cmd) or SimpleNamespace(returncode=0))

    assert ie.main([]) == 0
    assert calls == []
    assert "already installed" in capsys.readouterr().out


def test_main_never_fails_when_no_cli(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(ie, "find_positron_cli", lambda: None)

    assert ie.main([]) == 0
    assert "No Positron CLI" in capsys.readouterr().out
    assert list(tmp_path.glob("sb-quarto-*.vsix"))


def test_main_reports_failure_when_cli_exits_zero_but_nothing_installed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(ie, "find_positron_cli", lambda: "positron")
    monkeypatch.setattr(ie, "installed_version", lambda *_: None)
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0))

    assert ie.main([]) == 0
    captured = capsys.readouterr()
    assert "did not take effect" in captured.err
    assert "Installed" not in captured.out
