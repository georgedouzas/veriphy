"""Test the prompts command: the installed playbooks, recipes, templates and assets, shown and copied."""

from pathlib import Path

import pytest

from veriphy.__main__ import main as veriphy_main
from veriphy.agents import content_dir, entries


def main(argv: list[str]) -> None:
    """Run `veriphy layers agents` with the arguments."""
    veriphy_main(['layers', 'agents', *argv])


def _run(capsys: pytest.CaptureFixture[str], *argv: str) -> str:
    """Run the command and return what it printed."""
    main(list(argv))
    return capsys.readouterr().out


def _workspace(tmp_path: Path) -> Path:
    """Return a Lean workspace root."""
    (tmp_path / 'lakefile.toml').write_text('')
    (tmp_path / 'veriphy.yaml').write_text('version: 1\npacks: [math]\n')
    return tmp_path


def test_path_prints_the_content_directory(capsys: pytest.CaptureFixture[str]) -> None:
    """Print the directory that holds the math pack's skills."""
    assert Path(_run(capsys, 'path', '--pack', 'math').strip()) == content_dir()
    assert (content_dir() / 'skills' / 'prove' / 'SKILL.md').is_file()


def test_list_names_every_kind(capsys: pytest.CaptureFixture[str]) -> None:
    """List playbooks, recipes, templates, library recipes and assets, one per line."""
    names = _run(capsys, 'list', '--pack', 'math').splitlines()
    for name in (
        'skills/math/SKILL.md',
        'skills/prove/SKILL.md',
        'skills/certify/recipes/farkas.md',
        'skills/certify/recipes/templates/farkas.sage',
        'skills/certify/recipes/physlib/templates/lorentz_algebra.sage',
        'assets/VeriphyAssets/FusionData.lean',
    ):
        assert name in names
    assert names == sorted(names)


@pytest.mark.parametrize('name', ['recipes/sos', 'recipes/sos.md'])
def test_show_takes_the_extension_or_not(capsys: pytest.CaptureFixture[str], name: str) -> None:
    """Print the SOS recipe, named with or without its extension."""
    assert (
        _run(capsys, 'show', name, '--pack', 'math')
        == (content_dir() / 'skills' / 'certify' / 'recipes' / 'sos.md').read_text()
    )


def test_show_unknown_names_the_closest(capsys: pytest.CaptureFixture[str]) -> None:
    """Exit with status 1 for an unknown name, and name the closest entries."""
    with pytest.raises(SystemExit) as raised:
        main(['show', 'recipes/sozz', '--pack', 'math'])
    assert raised.value.code == 1
    assert 'Closest: skills/certify/recipes/sos.md' in capsys.readouterr().err


def test_copy_a_template_into_the_workspace(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Copy a template into `.veriphy/certificates/`, found from a subdirectory, and print where it went."""
    root = _workspace(tmp_path)
    (root / 'Sub').mkdir()
    target = root / '.veriphy' / 'certificates' / 'farkas.sage'
    copied = _run(capsys, 'copy', 'recipes/templates/farkas', '--pack', 'math', '--root', str(root / 'Sub'))
    assert Path(copied.strip()) == target
    assert target.read_text() == entries()['skills/certify/recipes/templates/farkas.sage'].read_text()


def test_copy_an_asset_into_the_workspace(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Copy an asset into `.veriphy/lean/VeriphyAssets/`."""
    root = _workspace(tmp_path)
    _run(capsys, 'copy', 'assets/VeriphyAssets/FusionData', '--pack', 'math', '--root', str(root))
    assert (root / '.veriphy' / 'lean' / 'VeriphyAssets' / 'FusionData.lean').is_file()


def test_copy_refuses_to_overwrite(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Leave an existing script unchanged, name it, and exit with status 1."""
    root = _workspace(tmp_path)
    target = root / '.veriphy' / 'certificates' / 'sos.sage'
    target.parent.mkdir(parents=True)
    target.write_text('mine\n')
    with pytest.raises(SystemExit) as raised:
        main(['copy', 'recipes/templates/sos', '--pack', 'math', '--root', str(root)])
    assert raised.value.code == 1
    assert str(target) in capsys.readouterr().err
    assert target.read_text() == 'mine\n'


def test_copy_refuses_a_playbook(tmp_path: Path) -> None:
    """Refuse to copy a recipe, which is read in place."""
    with pytest.raises(SystemExit) as raised:
        main(['copy', 'recipes/sos', '--pack', 'math', '--root', str(_workspace(tmp_path))])
    assert raised.value.code == 1
    assert not (tmp_path / '.veriphy').exists()


def test_assets_come_from_the_math_packs_lean_sources() -> None:
    """Find the assets in the math pack's Lean sources, where Lake builds them."""
    asset = entries()['assets/VeriphyAssets/FusionData.lean']
    assert asset.is_file()
    assert asset.parts[-5:-2] == ('math', 'lean', 'assets')


def test_list_and_show_take_a_pack(capsys: pytest.CaptureFixture[str]) -> None:
    """List and show only the named pack's playbooks."""
    assert _run(capsys, 'list', '--pack', 'statistics') == 'skills/reproduce/SKILL.md\nskills/statistics/SKILL.md\n'
    assert _run(capsys, 'show', 'statistics', '--pack', 'statistics').startswith('---\nname: statistics\n')
    assert _run(capsys, 'show', 'reproduce', '--pack', 'statistics').startswith('---\nname: reproduce\n')


def test_without_a_pack_the_workspaces_packs_are_searched(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """List every selected pack's files with their pack, and find a name among them without --pack."""
    root = tmp_path
    (root / 'veriphy.yaml').write_text('version: 1\npacks: [math, ontology]\n')
    veriphy_main(['--root', str(root), 'layers', 'agents', 'list'])
    rows = capsys.readouterr().out.splitlines()
    assert {'math\tskills/prove/SKILL.md', 'ontology\tskills/research/triage.md', 'core\tskills/check/SKILL.md'} <= set(
        rows,
    )
    veriphy_main(['--root', str(root), 'layers', 'agents', 'show', 'recipes/sos'])
    assert capsys.readouterr().out == (content_dir() / 'skills' / 'certify' / 'recipes' / 'sos.md').read_text()


def test_path_needs_a_pack() -> None:
    """Refuse `agents path` without `--pack`, since no pack is a default."""
    with pytest.raises(SystemExit) as raised:
        main(['path'])
    assert raised.value.code == 2
