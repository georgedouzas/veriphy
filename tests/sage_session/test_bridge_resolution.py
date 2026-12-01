"""Test the order in which the Lean bridge finds the Sage session: VERIPHY_SAGE_CMD, veriphy-sage, then sage."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

LEAN = Path(__file__).resolve().parents[2] / 'src' / 'veriphy' / 'packs' / 'math' / 'lean'
PROGRAM = """import Veriphy.Bridge

#eval do
  let (exe, args) ← Veriphy.Bridge.Config.resolve {}
  IO.println s!"{exe} {args}"
"""
MODULE = 'veriphy.packs.math.primitives.sage'
SYSTEM = ('/usr/bin', '/bin')


def _resolve(tmp_path: Path, path: str, command: str | None = None) -> str:
    """Return the command line the bridge resolves, with `PATH` and `VERIPHY_SAGE_CMD` as given."""
    lake = shutil.which('lake')
    if lake is None or not (LEAN / '.lake' / 'build' / 'lib' / 'lean' / 'Veriphy' / 'Bridge.olean').exists():
        pytest.skip('needs the built Lean bridge (`lake build Veriphy.Bridge`)')
    source = tmp_path / 'Resolve.lean'
    source.write_text(PROGRAM)
    env = {k: v for k, v in os.environ.items() if k not in {'VERIPHY_SAGE_CMD', 'VERIPHY_SAGE_SESSION'}}
    env['PATH'] = path
    if command is not None:
        env['VERIPHY_SAGE_CMD'] = command
    result = subprocess.run(
        [lake, 'env', 'lean', str(source)],
        cwd=LEAN,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip()


def _toolchain(tmp_path: Path, *, script: bool) -> str:
    """Return a `PATH` with Lean's toolchain and system tools, and a stand-in `veriphy-sage` when `script` is true."""
    lake = shutil.which('lake')
    # Lake runs git, from the system's directories, which hold neither `sage` nor `veriphy-sage`
    directories = [*([str(Path(lake).parent)] if lake else []), *SYSTEM]
    if script:
        bin_dir = tmp_path / 'bin'
        bin_dir.mkdir()
        (bin_dir / 'veriphy-sage').write_text('#!/bin/sh\n')
        (bin_dir / 'veriphy-sage').chmod(0o755)
        directories.insert(0, str(bin_dir))
    return os.pathsep.join(directories)


def test_veriphy_sage_comes_before_sage(tmp_path: Path) -> None:
    """Start `veriphy-sage` with no arguments when it is on PATH and VERIPHY_SAGE_CMD is not set."""
    assert _resolve(tmp_path, _toolchain(tmp_path, script=True)) == 'veriphy-sage #[]'


def test_veriphy_sage_cmd_comes_first(tmp_path: Path) -> None:
    """Start VERIPHY_SAGE_CMD with the session module, even when `veriphy-sage` is on PATH."""
    path = _toolchain(tmp_path, script=True)
    assert _resolve(tmp_path, path, '/opt/sage/sage') == f'/opt/sage/sage #[-python, -m, {MODULE}]'


def test_sage_is_the_fallback(tmp_path: Path) -> None:
    """Start `sage -python -m …` when neither VERIPHY_SAGE_CMD nor `veriphy-sage` is there."""
    assert _resolve(tmp_path, _toolchain(tmp_path, script=False)) == f'sage #[-python, -m, {MODULE}]'
