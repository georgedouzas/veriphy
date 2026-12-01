"""Test selecting packs from the command line: `veriphy pack available`, `pack add` and `pack remove`."""

from pathlib import Path

import pytest

from veriphy.__main__ import main
from veriphy.core import available_packs, selected_packs


def _run(root: Path, *arguments: str) -> int:
    """Run `veriphy --root <root> pack …` and return its exit status."""
    try:
        main(['--root', str(root), 'pack', *arguments])
    except SystemExit as exc:
        return int(exc.code or 0)
    return 0


def test_available_lists_every_pack_but_core(capsys: pytest.CaptureFixture[str]) -> None:
    """List each pack with its kind and whether it is installed, the framework pack left out."""
    main(['pack', 'available'])
    rows = {line.split('\t')[0]: line.split('\t')[1:] for line in capsys.readouterr().out.splitlines()}
    assert 'core' not in rows
    assert rows['ontology'][0] == 'cross-domain'
    assert rows['statistics'][0] == 'domain'
    assert all(state == 'installed' or state.startswith("pip install 'veriphy[") for _, state in rows.values())
    assert [pack.name for pack in available_packs()] == list(rows)


def test_add_creates_the_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Create `veriphy.yaml` with the pack, and print the selected packs."""
    assert _run(tmp_path, 'add', 'statistics') == 0
    assert (tmp_path / 'veriphy.yaml').read_text() == 'version: 1\npacks: [statistics]\n'
    assert [line.split('\t')[0] for line in capsys.readouterr().out.splitlines()] == ['core', 'statistics']


def test_add_and_remove_keep_the_other_keys(tmp_path: Path) -> None:
    """Rewrite only the `packs` entry, a block list included, and keep comments and other keys."""
    path = tmp_path / 'veriphy.yaml'
    path.write_text('version: 1\n# my packs\npacks:\n  - statistics\nlevels: {}\n')
    assert _run(tmp_path, 'add', 'ontology', 'statistics') == 0
    assert path.read_text() == 'version: 1\n# my packs\npacks: [statistics, ontology]\nlevels: {}\n'
    assert _run(tmp_path, 'remove', 'statistics') == 0
    assert selected_packs(tmp_path) == ['ontology']


def test_add_without_a_packs_key_appends_it(tmp_path: Path) -> None:
    """Append `packs` to a file that has none."""
    (tmp_path / 'veriphy.yaml').write_text('version: 1\n')
    assert _run(tmp_path, 'add', 'ontology') == 0
    assert (tmp_path / 'veriphy.yaml').read_text() == 'version: 1\npacks: [ontology]\n'


@pytest.mark.parametrize(
    ('arguments', 'message'),
    [
        (('add', 'nosuch'), "There is no pack named 'nosuch'."),
        (('remove', 'ontology'), "The pack 'ontology' is not selected."),
    ],
)
def test_a_refused_change_leaves_the_file(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    arguments: tuple[str, ...],
    message: str,
) -> None:
    """Exit with status 1, name the problem, and leave `veriphy.yaml` as it was."""
    path = tmp_path / 'veriphy.yaml'
    path.write_text('version: 1\npacks: [statistics]\n')
    assert _run(tmp_path, *arguments) == 1
    assert message in capsys.readouterr().err
    assert path.read_text() == 'version: 1\npacks: [statistics]\n'


def test_a_refused_add_creates_no_file(tmp_path: Path) -> None:
    """Leave no `veriphy.yaml` behind when the first pack added is refused."""
    assert _run(tmp_path, 'add', 'nosuch') == 1
    assert not (tmp_path / 'veriphy.yaml').exists()


def test_a_pack_that_is_not_installed_names_its_extra(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Refuse a pack whose modules are missing, naming the extra that installs them."""
    monkeypatch.setattr('veriphy.core._config._importable', lambda module: module != 'scipy')
    assert _run(tmp_path, 'add', 'statistics') == 1
    assert "pip install 'veriphy[statistics]'" in capsys.readouterr().err
    assert not (tmp_path / 'veriphy.yaml').exists()
