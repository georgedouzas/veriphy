"""Test that the layers' list commands say why they list nothing."""

from pathlib import Path

import pytest

from veriphy.__main__ import main

NO_PACK = 'Select a pack first with `veriphy pack add <pack>`.'


@pytest.mark.parametrize(
    ('command', 'message'),
    [
        (['primitive', 'list'], f'{NO_PACK}\n'),
        (['workflow', 'list'], f'{NO_PACK}\n'),
        (['step', 'records'], 'No step has run yet.\n'),
        (['claims', 'list'], 'No claim has a record yet.\n'),
    ],
)
@pytest.mark.parametrize('workspace', [None, 'version: 1\n'])
def test_an_empty_list_says_why(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: list[str],
    message: str,
    workspace: str | None,
) -> None:
    """Print one line saying what is missing and what to run, with or without `veriphy.yaml`."""
    if workspace is not None:
        (tmp_path / 'veriphy.yaml').write_text(workspace)
    main(['--root', str(tmp_path), 'layers', *command])
    assert capsys.readouterr().out == message


def test_a_pack_without_skills_says_so(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Say that a pack of the project's own has no skills, instead of printing nothing."""
    (tmp_path / 'sums').mkdir()
    (tmp_path / 'sums' / 'pack.yaml').write_text('version: 1\nname: sums\nrequires: [core]\n')
    (tmp_path / 'veriphy.yaml').write_text('version: 1\npacks: [./sums]\n')
    main(['--root', str(tmp_path), 'layers', 'agents', 'list', '--pack', 'sums'])
    assert capsys.readouterr().out == "The pack 'sums' has no skills.\n"
