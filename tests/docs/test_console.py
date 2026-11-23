"""Test that the documentation's console sessions print what the CLI prints, and that it uses every command."""

import importlib.util
import re
import shutil
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import click
import pytest

from tests.docs.sessions import ROOT, make_workspace, matches, read_commands, run_command
from veriphy.__main__ import veriphy
from veriphy.core import BUILTIN_PACKS
from veriphy.packs.ontology.claims import find_checker
from veriphy.steps._registry import step_packs

DOCS = ROOT / 'docs'
PAGES = [DOCS / 'overview' / name for name in ('getting_started.md', 'tutorial.md', 'user_guide.md', 'skills.md')]
STEP_GROUP = 'veriphy layers step'
GENERIC = {f'{STEP_GROUP} list', f'{STEP_GROUP} records'}
INSTALL = ('pip ', 'sage -pip ')
TUTORIAL = DOCS / 'overview' / 'tutorial.md'
MATH = DOCS / 'packs' / 'math_guide.md'
# commands whose use needs files only the math pack ships, so the math guide shows them
MATH_ONLY = {'veriphy layers agents copy'}
# pages whose sessions need a Lean project, or are guides with no session of their own
UNRUN = {'math', 'math_components', 'math_guide', 'index'}
# pages whose sessions run their code under SageMath
SAGE = {'number_theory', 'group_theory', 'graph_theory'}
SAGE_SESSION = ROOT / 'src' / 'veriphy' / 'packs' / 'math' / 'primitives' / 'sage' / '__main__.py'
PACK_PAGES = sorted(p for p in (DOCS / 'packs').glob('*.md') if p.stem not in UNRUN)
# the hand-written part of every pack's page: a title, an introduction, and its examples
HEADINGS = ['## Examples']


def _generator() -> ModuleType:
    """Return the docs' pack page generator, imported from its path."""
    spec = importlib.util.spec_from_file_location('generate_packs', DOCS / 'generate_packs.py')
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _pack_page(pack: str) -> Path:
    """Return a pack's hand-written page."""
    return DOCS / 'packs' / f'{pack.replace("-", "_")}.md'


def _checker_ready() -> bool:
    """Return whether `oo-horn` is set up, which the claim graph's sessions need."""
    path = find_checker().path
    return path is not None and path.is_file()


def _check_page(page: Path, workspace: Path) -> None:
    """Run a page's commands in order in a workspace, and match each output with the page's."""
    for command in read_commands(page):
        if command.text.startswith(INSTALL):
            continue
        actual = run_command(command, workspace).replace(str(workspace.resolve()), '…')
        assert matches(command.expected, actual), f'{page.name}:{command.line}: $ {command.text}\n{actual}'


@pytest.mark.parametrize('page', PAGES, ids=lambda page: page.stem)
def test_console_sessions_print_what_the_cli_prints(page: Path, tmp_path: Path) -> None:
    """Run an overview page's commands in order in the example study, and match each output with the page's."""
    if not _checker_ready():
        pytest.skip('oo-horn is not built: veriphy layers claims checker build')
    _check_page(page, make_workspace(tmp_path))


@pytest.mark.parametrize('page', PACK_PAGES, ids=lambda page: page.stem)
def test_pack_pages_print_what_the_cli_prints(page: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Run a pack page's commands in a workspace that selects the pack and holds its examples."""
    if page.stem in SAGE:
        if shutil.which('sage') is None:
            pytest.skip('the page runs its code under SageMath')
        # Sage's own Python runs the subfields' functions, from this tree
        monkeypatch.setenv('VERIPHY_SAGE_SESSION', str(SAGE_SESSION))
        monkeypatch.setenv('PYTHONPATH', str(ROOT / 'src'))
    if '$ veriphy layers step reason' in page.read_text() and not _checker_ready():
        pytest.skip('oo-horn is not built: veriphy layers claims checker build')
    pack = page.stem.replace('_', '-')
    _check_page(page, make_workspace(tmp_path, pack, select=True))


def _paths(command: click.Command, ctx: click.Context, prefix: str) -> Iterator[str]:
    """Yield the command paths below a command, each as it is typed."""
    if not isinstance(command, click.Group):
        yield prefix
        return
    for name in command.list_commands(ctx):
        child = command.get_command(ctx, name)
        if child is not None:
            yield from _paths(child, click.Context(child, parent=ctx, info_name=name), f'{prefix} {name}')


def _commands(packs: list[str], workspace: Path) -> set[str]:
    """Return every command path of a workspace that selects the packs."""
    (workspace / 'veriphy.yaml').write_text(f'version: 1\npacks: [{", ".join(packs)}]\n')
    ctx = click.Context(veriphy, info_name='veriphy')
    ctx.params['root'] = workspace
    declared = {f'{STEP_GROUP} {name}' for name in step_packs(workspace)}
    # a step another test registers in code belongs to no pack, so no page documents it
    return {p for p in _paths(veriphy, ctx, 'veriphy') if not p.startswith(f'{STEP_GROUP} ') or p in declared | GENERIC}


def test_tutorial_uses_every_command(tmp_path: Path) -> None:
    """Find every command of a workspace without the math pack in the tutorial, or on the math page."""
    tutorial, math = TUTORIAL.read_text(), MATH.read_text()
    missing = [c for c in sorted(_commands(['social-science'], tmp_path)) if c not in tutorial]
    assert [c for c in missing if c not in MATH_ONLY] == []
    assert [c for c in MATH_ONLY if c not in math] == []


@pytest.mark.parametrize('pack', BUILTIN_PACKS)
def test_pack_commands_appear_in_the_docs(pack: str, tmp_path: Path) -> None:
    """Find every step and program a shipped pack adds on the rendered pages of the packs, the guide or the tutorial."""
    if pack == 'core':
        pytest.skip('the tutorial covers the core pack')
    generator = _generator()
    rendered = [generator.render(p, _pack_page(p).read_text()) for p in BUILTIN_PACKS if p != 'core']
    pages = '\n'.join([TUTORIAL.read_text(), MATH.read_text(), *rendered])
    (tmp_path / 'core').mkdir()
    (tmp_path / pack).mkdir()
    added = _commands([pack], tmp_path / pack) - _commands(['core'], tmp_path / 'core')
    assert [c for c in sorted(added) if c not in pages] == []


@pytest.mark.parametrize('pack', [p for p in BUILTIN_PACKS if p != 'core'])
def test_pack_pages_hold_a_title_an_introduction_and_examples(pack: str) -> None:
    """Keep every hand-written pack page to the standard: its title, an introduction, then its examples alone."""
    text = _pack_page(pack).read_text()
    assert text.startswith(f'# The `{pack}` pack\n\n')
    prose = re.sub(r'^```.*?^```', '', text, flags=re.MULTILINE | re.DOTALL)
    assert re.findall(r'^## .*$', prose, re.MULTILINE) == HEADINGS
    rendered = _generator().render(pack, text)
    sections = re.findall(
        r'^## (.*)$',
        re.sub(r'^```.*?^```', '', rendered, flags=re.MULTILINE | re.DOTALL),
        re.MULTILINE,
    )
    assert sections == ['Install', 'Examples', 'Steps', 'Levels', 'Conventions', 'Workflows', 'Agents']
