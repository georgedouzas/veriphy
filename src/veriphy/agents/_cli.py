"""Find, show and copy the skills each pack installs, with their recipes, templates and recipe assets."""

import difflib
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

import click

from veriphy.core import find_workspace_root, nothing_listed, project_dir, resolve

SUFFIXES = ('.md', '.sage', '.lean')
ASSETS = 'assets'
SKILLS = 'skills'
SKILL_FILE = 'SKILL.md'
NOT_FOUND = 1


def content_dir(pack: str = 'math') -> Path:
    """Return the directory holding a pack's skills, each in `skills/<skill>/` with its `SKILL.md`.

    Args:
        pack: The pack, `math` by default.

    Returns:
        The installed `veriphy/packs/<pack>/agents/` directory.

    Examples:
        >>> (content_dir() / 'skills' / 'prove' / 'SKILL.md').is_file()
        True
    """
    # a pack's name may hold a dash, its package an underscore
    return Path(__file__).resolve().parents[1] / 'packs' / pack.replace('-', '_') / 'agents'


def assets_dir() -> Path:
    """Return the directory holding the recipe assets: the math pack's Lean sources, where Lake builds them too.

    Returns:
        The directory whose `VeriphyAssets/` holds the asset files.

    Examples:
        >>> (assets_dir() / 'VeriphyAssets' / 'FusionData.lean').is_file()
        True
    """
    return Path(__file__).resolve().parents[1] / 'packs' / 'math' / 'lean' / ASSETS


def entries(pack: str = 'math') -> dict[str, Path]:
    """Return a pack's skills, recipes, templates and assets, keyed by their names relative to its content directory.

    Args:
        pack: The pack, `math` by default, the only one with recipe assets.

    Returns:
        The files, keyed by names such as `skills/prove/SKILL.md`, `skills/certify/recipes/templates/sos.sage` and
        `assets/VeriphyAssets/FusionData.lean`, sorted by name.

    Examples:
        >>> names = entries()
        >>> 'skills/prove/SKILL.md' in names and 'skills/certify/recipes/templates/sos.sage' in names
        True
        >>> 'assets/VeriphyAssets/FusionData.lean' in names
        True
        >>> list(entries('statistics'))
        ['skills/reproduce/SKILL.md', 'skills/statistics/SKILL.md']
    """
    base, assets = content_dir(pack), assets_dir()
    found = {
        p.relative_to(base).as_posix(): p
        for p in base.rglob('*')
        if p.suffix in SUFFIXES and p.is_file() and ASSETS not in p.relative_to(base).parts
    }
    if pack != 'math':
        return dict(sorted(found.items()))
    shipped = assets / 'VeriphyAssets'
    found |= {f'{ASSETS}/{p.relative_to(assets).as_posix()}': p for p in shipped.rglob('*.lean') if p.is_file()}
    return dict(sorted(found.items()))


def _denotes(name: str, key: str) -> bool:
    """Return whether a name denotes an entry: a skill by its name, or a file by its path's end, extension optional.

    Args:
        name: The name given, such as `statistics` or `recipes/sos`.
        key: The entry's path relative to the pack's content directory.

    Returns:
        Whether the name denotes the entry.

    Examples:
        >>> _denotes('statistics', 'skills/statistics/SKILL.md')
        True
        >>> _denotes('recipes/sos', 'skills/certify/recipes/sos.md')
        True
        >>> _denotes('sos', 'skills/certify/recipes/sos.md')
        False
    """
    if key == f'{SKILLS}/{name}/{SKILL_FILE}':
        return True
    stem = key.rsplit('.', 1)[0]
    return any(candidate == name or candidate.endswith(f'/{name}') for candidate in (key, stem)) and '/' in name


def _resolve(name: str, packs: Sequence[str]) -> tuple[str, Path]:
    """Return the entry a name denotes among the packs' entries, or exit naming the closest, or every pack with it."""
    known = {(pack, key): path for pack in packs for key, path in entries(pack).items()}
    matches = [(pack, key) for pack, key in known if name in (key, key.rsplit('.', 1)[0]) or _denotes(name, key)]
    if len(matches) == 1:
        return matches[0][1], known[matches[0]]
    if matches:
        message = f"'{name}' is ambiguous: {', '.join(f'{key} ({pack})' for pack, key in matches)}. Give `--pack`.\n"
    else:
        # compare the name with the end of each path, as many parts deep as the name
        depth = name.count('/') + 1
        stems = {'/'.join(key.rsplit('.', 1)[0].split('/')[-depth:]): key for _, key in known}
        close = difflib.get_close_matches(name, list(stems), n=3)
        message = f"No skill, recipe, template or asset named '{name}' in the packs {', '.join(packs)}"
        message += f". Closest: {', '.join(stems[c] for c in close)}\n" if close else '\n'
    sys.stderr.write(message)
    raise SystemExit(NOT_FOUND)


def _packs(ctx: click.Context, pack: str | None) -> list[str]:
    """Return the pack `--pack` names, or the workspace's selected packs that ship agent files."""
    if pack is not None:
        return [pack]
    root = find_workspace_root(ctx.find_root().params.get('root'))
    return [p.name for p in resolve(root).packs if content_dir(p.name).is_dir()]


def _destination(key: str, root: Path) -> Path:
    """Return where `copy` puts an entry: templates in `.veriphy/certificates/`, assets in `.veriphy/lean/`."""
    if key.endswith('.sage'):
        return project_dir(root) / 'certificates' / Path(key).name
    if key.startswith(f'{ASSETS}/'):
        return project_dir(root) / 'lean' / Path(key).relative_to(ASSETS)
    sys.stderr.write(f"'{key}' is neither a template nor an asset, so it is read in place: use `show`\n")
    raise SystemExit(NOT_FOUND)


def _copy(name: str, root: Path, packs: Sequence[str]) -> None:
    """Copy a template or an asset into the workspace, refusing to overwrite a file."""
    key, source = _resolve(name, packs)
    target = _destination(key, root)
    if target.exists():
        sys.stderr.write(f'{target} already exists, so nothing was copied\n')
        raise SystemExit(NOT_FOUND)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    sys.stdout.write(f'{target}\n')


@click.group(name='agents', help='The skills each pack installs, with their recipes, templates and recipe assets.')
def agents() -> None:
    """Give an agent the installed skills."""


@agents.command(help="print the directory holding a pack's skills")
@click.option('--pack', required=True, help='the pack')
def path(pack: str) -> None:
    """Print the content directory of a pack."""
    sys.stdout.write(f'{content_dir(pack)}\n')


@agents.command(name='list', help="list the skills, recipes, templates and assets of the workspace's packs")
@click.option('--pack', default=None, help="one pack's, instead of every selected pack's")
@click.pass_context
def list_entries(ctx: click.Context, pack: str | None) -> None:
    """List the entries of one pack by name, or of every selected pack with its pack."""
    if pack is not None:
        sys.stdout.write(''.join(f'{key}\n' for key in entries(pack)) or f"The pack '{pack}' has no skills.\n")
        return
    lines = ''.join(f'{p}\t{key}\n' for p in _packs(ctx, None) for key in entries(p))
    root = find_workspace_root(ctx.find_root().params.get('root'))
    sys.stdout.write(lines or nothing_listed('skill', resolve(root)) + '\n')


@agents.command(help="print one file of the workspace's packs")
@click.argument('name')
@click.option('--pack', default=None, help='the pack that ships it, when two do')
@click.pass_context
def show(ctx: click.Context, name: str, pack: str | None) -> None:
    """Print one entry."""
    sys.stdout.write(_resolve(name, _packs(ctx, pack))[1].read_text())


@agents.command(help='copy a template or an asset into the workspace')
@click.argument('name')
@click.option('--pack', default=None, help='the pack that ships it, when two do')
@click.option(
    '--root',
    type=click.Path(path_type=Path),
    default=None,
    help='the Lean workspace root (found by default)',
)
@click.pass_context
def copy(ctx: click.Context, name: str, pack: str | None, root: Path | None) -> None:
    """Copy a template or an asset into the workspace."""
    _copy(name, find_workspace_root(root), _packs(ctx, pack))
