"""Test the skills: their commands exist, the research templates load, and the plugin finds every skill."""

import json
import re
import tempfile
from pathlib import Path

import pytest
import yaml

from veriphy.__main__ import LAYERS, LEAN_VERBS
from veriphy.agents import content_dir
from veriphy.core import BUILTIN_PACKS
from veriphy.packs.ontology.claims import COMMANDS, load_graph
from veriphy.steps import load_steps

ROOT = Path(__file__).resolve().parents[2]


def _all_steps() -> set[str]:
    """Return the steps the documents may name: every shipped pack's, and those of the example workspaces' own packs."""
    packs = ', '.join(p for p in BUILTIN_PACKS if p != 'core')
    examples = ROOT / 'docs' / 'examples'
    own = {step for path in examples.glob('*/packs/*/pack.yaml') for step in yaml.safe_load(path.read_text())['steps']}
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'veriphy.yaml').write_text(f'version: 1\npacks: [{packs}]\n')
        return {*load_steps(), *load_steps(Path(tmp)), *own}


STEPS = _all_steps()

SKILLS = sorted(
    p for p in (ROOT / 'src' / 'veriphy' / 'packs').glob('**/agents/skills/*/SKILL.md') if '.lake' not in p.parts
)
PROMPTS = content_dir('ontology')
DOCUMENTS = [
    *sorted((PROMPTS / 'skills' / 'research').glob('*.md')),
    ROOT / 'docs' / 'overview' / 'user_guide.md',
    ROOT / 'README.md',
    # every pack's skills
    *SKILLS,
]
TEMPLATES = sorted(p for p in (PROMPTS / 'skills' / 'research').glob('*.md') if p.name != 'SKILL.md')


@pytest.mark.parametrize('document', DOCUMENTS, ids=lambda p: str(p.relative_to(ROOT)))
def test_research_documents_name_real_commands(document: Path) -> None:
    """Name only commands `veriphy layers claims` has: the core's `list`, and the ontology pack's."""
    commands = set(re.findall(r'veriphy layers claims (?:--root \S+ )?([a-z]+)', document.read_text()))
    assert commands <= {*COMMANDS, 'list'}


@pytest.mark.parametrize(
    'document',
    [*DOCUMENTS, content_dir('math') / 'skills' / 'prove' / 'SKILL.md'],
    ids=lambda p: str(p.relative_to(ROOT)),
)
def test_documents_name_real_steps(document: Path) -> None:
    """Name only the groups, steps and Lean verbs `veriphy` has."""
    text = document.read_text()
    groups = set(re.findall(r'(?<![#\w.-])veriphy (?:--root \S+ )?([a-z]+)', text))
    assert groups <= {'layers', 'config', 'pack', 'help', *LEAN_VERBS}
    assert set(re.findall(r'(?<![#\w.-])veriphy layers ([a-z]+)', text)) <= set(LAYERS)
    assert set(re.findall(r'(?<![#\w.-])veriphy layers step ([a-z][a-z-]*)', text)) <= {*STEPS, 'list', 'records'}


@pytest.mark.parametrize(
    ('pack', 'playbook'),
    [('math', 'skills/prove/SKILL.md'), ('ontology', 'skills/research/triage.md')],
)
def test_playbooks_run_the_meaning_step(pack: str, playbook: str) -> None:
    """Have the formalization step and the triage run the meaning check, and cite its record."""
    text = (content_dir(pack) / playbook).read_text()
    assert 'veriphy layers step sample <file> <declaration> --informal' in text
    assert '.veriphy/runs/meaning/' in text or "record's path" in text or 'path of the record' in text


@pytest.mark.parametrize('document', TEMPLATES, ids=lambda p: p.stem)
def test_research_templates_load(document: Path, tmp_path: Path) -> None:
    """Load each Turtle template as an agent file of a workspace."""
    blocks = re.findall(r'```turtle\n(.*?)\n```', document.read_text(), re.DOTALL)
    (tmp_path / 'lakefile.toml').write_text('')
    (tmp_path / 'veriphy.yaml').write_text('version: 1\npacks: [math, ontology]\n')
    sources = tmp_path / '.veriphy' / 'graph' / 'sources'
    sources.mkdir(parents=True)
    for index, block in enumerate(blocks):
        (sources / f'chapter9-{index}.agent.ttl').write_text(block + '\n')
    assert load_graph(tmp_path).assertions


def test_research_templates_exist() -> None:
    """Find the research templates in the installed package, so the tests above never run on nothing."""
    assert [p.stem for p in TEMPLATES] == ['extraction', 'triage']


@pytest.mark.parametrize('skill', SKILLS, ids=lambda p: p.parent.name)
def test_each_skill_has_the_skill_layout_and_the_plugin_finds_it(skill: Path) -> None:
    """Keep each skill in `agents/skills/<name>/SKILL.md`, with a name and a description, where the plugin looks."""
    manifest = json.loads((ROOT / '.claude-plugin' / 'plugin.json').read_text())
    assert f'./{skill.parent.parent.relative_to(ROOT)}' in manifest['skills']
    text = skill.read_text()
    assert text.startswith(f'---\nname: {skill.parent.name}\ndescription: ')
    assert '\n---\n' in text
    assert '<prompts>' not in text
    assert 'VERIPHY_HOME' not in text


def test_the_check_skill_drives_any_pack() -> None:
    """Ship the generic check skill in the framework pack, listed by the plugin, routing claims to the packs' skills."""
    skills = ROOT / 'src' / 'veriphy' / 'packs' / 'core' / 'agents' / 'skills'
    manifest = json.loads((ROOT / '.claude-plugin' / 'plugin.json').read_text())
    assert f'./{skills.relative_to(ROOT)}' in manifest['skills']
    text = (skills / 'check' / 'SKILL.md').read_text()
    assert text.startswith('---\nname: check\n')
    for command in (
        'veriphy pack list',
        'veriphy layers workflow next check-<pack>',
        'veriphy layers agents show',
    ):
        assert command in text


# the sections of every skill, in order: the workspace, the method, one per layer it uses, and its rules
SKILL_SECTIONS = [
    'Workspace',
    'Method',
    'Layer 3: the workflow',
    'Layer 1: the steps',
    'Layer 0: the primitives',
    'Layer 2: the claims',
    'Rules',
]


@pytest.mark.parametrize('skill', SKILLS, ids=lambda p: p.parent.name)
def test_every_skill_has_the_standard_sections(skill: Path) -> None:
    """Give every skill its workspace, its method, a section for each layer it uses through the CLI, and its rules."""
    text = re.sub(r'^```.*?^```', '', skill.read_text(), flags=re.MULTILINE | re.DOTALL)
    assert re.findall(r'^## (.*)$', text, re.MULTILINE) == SKILL_SECTIONS
