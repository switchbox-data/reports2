#!/usr/bin/env python3
"""Package ``tools/sb-quarto`` as a .vsix and install it into Positron.

    uv run python -m lib.just.install_extension            # build + install if needed
    uv run python -m lib.just.install_extension --build-only

Run by ``just install`` (via ``just install-editor-extension``). A .vsix is a zip with a
small XML manifest, so this needs neither node nor ``vsce``. The install never fails the
caller: when no Positron CLI is reachable it prints the manual command and exits 0.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections.abc import Mapping
from pathlib import Path
from xml.sax.saxutils import escape

EXTENSION_DIR = Path(__file__).resolve().parents[2] / "tools" / "sb-quarto"

CONTENT_TYPES = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".json" ContentType="application/json"/>
  <Default Extension=".js" ContentType="application/javascript"/>
  <Default Extension=".md" ContentType="text/markdown"/>
  <Default Extension=".vsixmanifest" ContentType="text/xml"/>
</Types>
"""

MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id="{name}" Version="{version}" Publisher="{publisher}"/>
    <DisplayName>{display_name}</DisplayName>
    <Description xml:space="preserve">{description}</Description>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code"/>
  </Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
  </Assets>
</PackageManifest>
"""


def read_package(ext_dir: Path = EXTENSION_DIR) -> dict[str, str]:
    return json.loads((ext_dir / "package.json").read_text(encoding="utf-8"))


def extension_id(pkg: dict[str, str]) -> str:
    return f"{pkg['publisher']}.{pkg['name']}"


def build_vsix(ext_dir: Path, out_dir: Path) -> Path:
    """Zip ``ext_dir`` into ``<out_dir>/<name>-<version>.vsix`` and return its path."""
    pkg = read_package(ext_dir)
    out = out_dir / f"{pkg['name']}-{pkg['version']}.vsix"
    manifest = MANIFEST.format(
        name=escape(pkg["name"]),
        version=escape(pkg["version"]),
        publisher=escape(pkg["publisher"]),
        display_name=escape(pkg.get("displayName", pkg["name"])),
        description=escape(pkg.get("description", "")),
    )
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("extension.vsixmanifest", manifest)
        for path in sorted(ext_dir.rglob("*")):
            if path.is_file() and path.suffix != ".vsix":
                z.write(path, f"extension/{path.relative_to(ext_dir).as_posix()}")
    return out


def find_positron_cli(env: Mapping[str, str] | None = None) -> str | None:
    """Return a Positron CLI that can install extensions into the running editor.

    ``positron`` on PATH is used as-is. On a remote host (SSH/EC2) the CLI lives in the
    server install and only works from a Positron terminal, which sets VSCODE_IPC_HOOK_CLI.
    """
    env = os.environ if env is None else env
    if (found := shutil.which("positron")) is not None:
        return found
    candidates = glob.glob(str(Path.home() / ".positron-server/bin/*/bin/remote-cli/positron"))
    if candidates and env.get("VSCODE_IPC_HOOK_CLI"):
        return max(candidates, key=lambda p: Path(p).stat().st_mtime)
    return None


def installed_version(cli: str, ext_id: str) -> str | None:
    result = subprocess.run([cli, "--list-extensions", "--show-versions"], capture_output=True, text=True)
    for line in result.stdout.splitlines():
        name, _, version = line.strip().partition("@")
        if name.lower() == ext_id.lower():
            return version
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--build-only", action="store_true", help="only write the .vsix and print its path")
    args = parser.parse_args(argv)

    pkg = read_package()
    ext_id = extension_id(pkg)

    with tempfile.TemporaryDirectory() as tmp:
        vsix = build_vsix(EXTENSION_DIR, Path(tmp))
        if args.build_only:
            kept = Path.cwd() / vsix.name
            shutil.copy2(vsix, kept)
            print(kept)
            return 0

        cli = find_positron_cli()
        manual = f"positron --install-extension {vsix.name} --force   (run from a Positron terminal)"
        if cli is None:
            kept = Path.cwd() / vsix.name
            shutil.copy2(vsix, kept)
            print(
                f"⚠️  No Positron CLI reachable (run this from a Positron terminal). Built {kept}; install with:\n    {manual}"
            )
            return 0

        if installed_version(cli, ext_id) == pkg["version"]:
            print(f"✅ {ext_id} {pkg['version']} already installed")
            return 0

        result = subprocess.run([cli, "--install-extension", str(vsix), "--force"])
        if result.returncode != 0:
            print(f"⚠️  Install failed (exit {result.returncode}); try manually: {manual}", file=sys.stderr)
            return 0
        print(f"✅ Installed {ext_id} {pkg['version']}. Reload the window if the commands don't appear.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
