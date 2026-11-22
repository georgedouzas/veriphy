"""Test `claims list`: each claim the records name, with the highest level they grant, and the steps' `--claim`."""

from pathlib import Path

import pytest

from veriphy.__main__ import main
from veriphy.claims import list_claims
from veriphy.steps import Record, RecordStore, load_steps


def _record(root: Path, step: str, digest: str, claim: str, level: str | None) -> None:
    """Write a record of a step that names a claim and grants a level."""
    fields = {'step': step, 'kind': 'check', 'digest': digest * 64, 'config': 'c' * 64, 'status': 'agrees'}
    RecordStore(root).write(Record.from_json({**fields, 'inputs': {'claim': claim}, 'level': level}))


def test_list_keeps_the_highest_level_of_each_claim(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Rank a claim's levels by the workspace's order, and print each claim with its level, class and records."""
    (tmp_path / 'veriphy.yaml').write_text('version: 1\npacks: [statistics]\n')
    _record(tmp_path, 'robustness', 'a', 'trust-education', 'robust')
    _record(tmp_path, 'reproduce', 'b', 'trust-education', 'reproduced')
    _record(tmp_path, 'check-mean', 'd', 'mean-score', None)
    rows = list_claims(tmp_path)
    assert [(r.claim, r.shown_level, r.records) for r in rows] == [
        ('mean-score', 'none', 1),
        ('trust-education', 'robust (reproduction)', 2),
    ]
    main(['--root', str(tmp_path), 'layers', 'claims', 'list'])
    assert capsys.readouterr().out == 'mean-score\tnone\t1\ntrust-education\trobust (reproduction)\t2\n'


def test_list_says_when_no_record_names_a_claim(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Say how to name a claim when no record does."""
    main(['--root', str(tmp_path), 'layers', 'claims', 'list'])
    assert 'give a step --claim <name>' in capsys.readouterr().out


def test_every_step_takes_a_claim(tmp_path: Path) -> None:
    """Give every step `--claim`, the framework's agent steps and the ontology pack's Python steps included."""
    (tmp_path / 'veriphy.yaml').write_text('version: 1\npacks: [ontology]\n')
    steps = load_steps(tmp_path)
    assert all(any(a.name == 'claim' for a in step.arguments) for step in steps.values())


def test_the_ontology_pack_mounts_its_commands_in_the_claims_layer(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """List the graph's commands under `veriphy layers claims` with the ontology pack, and only `list` without it."""
    for packs, expected in (('[]', {'list'}), ('[ontology]', {'list', 'levels', 'clashes', 'impact', 'checker'})):
        (tmp_path / 'veriphy.yaml').write_text(f'version: 1\npacks: {packs}\n')
        main(['--root', str(tmp_path), 'layers', 'claims', '--help'])
        listed = capsys.readouterr().out.split('Commands:')[1]
        names = {line.split()[0] for line in listed.splitlines() if line.startswith('  ')}
        assert expected <= names
        assert names <= expected or packs == '[ontology]'
