"""Test that every shipped pack has the same structure: its files, its pack.yaml's order, its extra and its workflow."""

import tomllib
from pathlib import Path

import pytest
import yaml

from veriphy.core import BUILTIN_PACKS, CROSS_DOMAIN
from veriphy.core._packs import pack_dir, pack_packages

ROOT = Path(__file__).resolve().parents[2]
ORDER = (
    'version',
    'name',
    'description',
    'kind',
    'install',
    'requires',
    'levels',
    'conventions',
    'tools',
    'primitives',
    'scopes',
    'steps',
    'workflows',
    'commands',
)
AGENT_STEPS = ('record-claims', 'record-statement')
# packs whose extra installs passagemath, which `all` leaves out so it never shadows a SageMath distribution
SAGE_PACKS = ('math', 'number-theory', 'group-theory', 'graph-theory')
PACKS = [pack for pack in BUILTIN_PACKS if pack != 'core']


def _declared(pack: str) -> dict[str, object]:
    """Return a shipped pack's pack.yaml."""
    return yaml.safe_load((pack_dir(pack_packages()[pack]) / 'pack.yaml').read_text())


def _extras() -> dict[str, list[str]]:
    """Return the extras of pyproject.toml."""
    project = tomllib.loads((ROOT / 'pyproject.toml').read_text())['project']
    return project['optional-dependencies']


@pytest.mark.parametrize('pack', PACKS)
def test_every_pack_holds_the_standard_files(pack: str) -> None:
    """Find the package, its pack.yaml, its primitives, its skill, its docs page and its examples' claims."""
    directory = pack_dir(pack_packages()[pack])
    expected = [
        directory / '__init__.py',
        directory / 'pack.yaml',
        directory / 'primitives' / '__init__.py',
        directory / 'agents' / 'skills' / pack / 'SKILL.md',
        ROOT / 'docs' / 'packs' / f'{pack.replace("-", "_")}.md',
        ROOT / 'docs' / 'examples' / pack / 'claims.md',
    ]
    assert [str(path.relative_to(ROOT)) for path in expected if not path.is_file()] == []


@pytest.mark.parametrize('pack', PACKS)
def test_every_pack_file_keeps_the_standard_order(pack: str) -> None:
    """Hold the top-level keys in the standard order, with a one-line description, a kind and an install."""
    declared = _declared(pack)
    keys = list(declared)
    assert keys == [key for key in ORDER if key in keys]
    assert {'description', 'kind', 'install'} <= set(keys)
    assert declared['kind'] == ('cross-domain' if pack in CROSS_DOMAIN else 'domain')
    assert '\n' not in str(declared['description'])


@pytest.mark.parametrize('pack', PACKS)
def test_every_pack_has_an_extra_installing_its_modules(pack: str) -> None:
    """Name an extra of pyproject.toml, which `all` installs unless the pack needs SageMath."""
    install = _declared(pack)['install']
    assert isinstance(install, dict)
    extras = _extras()
    assert install['extra'] in extras
    assert install['modules']
    within_all = any(install['extra'] in line for line in extras['all'])
    assert within_all == (pack not in SAGE_PACKS)


@pytest.mark.parametrize('pack', PACKS)
def test_every_pack_has_a_check_workflow(pack: str) -> None:
    """Declare `check-<pack>`, which starts with the agent step that records what the agent wrote."""
    workflows = _declared(pack).get('workflows')
    assert isinstance(workflows, dict)
    entries = workflows.get(f'check-{pack}')
    assert isinstance(entries, list)
    first = entries[0] if isinstance(entries[0], str) else next(iter(entries[0]))
    assert first in AGENT_STEPS
