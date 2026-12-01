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
