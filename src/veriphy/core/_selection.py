"""Select a workspace's packs from the command line: the packs there are, and adding or removing them."""

import re
from dataclasses import dataclass
from pathlib import Path

from veriphy.core._config import (
    FRAMEWORK_PACK,
    WORKSPACE_FILE,
    Pack,
    Resolved,
    missing_modules,
    read_workspace,
    resolve,
)
from veriphy.core._errors import PackError
from veriphy.core._packs import pack_dir, pack_packages, read_pack

NO_PACK = 'Select a pack first with `veriphy pack add <pack>`.'
PACKS_KEY = re.compile(r'packs\s*:')


@dataclass(frozen=True)
class Available:
    """A pack Veriphy ships, or one installed through the `veriphy.packs` entry point.

    Args:
        name: Its name.
        kind: `domain` or `cross-domain`.
        install: The command that installs its extra, `None` when it is installed.
        description: What it checks.
    """

    name: str
    kind: str
    install: str | None
    description: str


def available_packs() -> list[Available]:
    """Return every pack a workspace can select, with whether it is installed.

    Returns:
        The packs, the framework pack left out, since every workspace has it.

    Examples:
        >>> [pack.name for pack in available_packs()][:2]
        ['ontology', 'math']
    """
    packs = []
    for name, package in pack_packages().items():
        if name == FRAMEWORK_PACK:
            continue
        declared = read_pack(package)
        install = declared.get('install')
        extra = install.get('extra') if isinstance(install, dict) else None
        missing = missing_modules(Pack(name, pack_dir(package), package, declared, None))
        command = f"pip install 'veriphy[{extra}]'" if missing and extra else None
        packs.append(Available(name, str(declared.get('kind', '')), command, str(declared.get('description', ''))))
    return packs


def selected_packs(root: Path) -> list[str]:
    """Return the packs a workspace's `veriphy.yaml` lists.

    Args:
        root: The workspace root.

    Returns:
        The packs, empty when there is no file or it lists none.
    """
    listed = read_workspace(root).get('packs')
    return [str(name) for name in listed] if isinstance(listed, list) else []


def _write(root: Path, names: list[str]) -> None:
    """Write the `packs` line of `veriphy.yaml`, creating the file, and keeping its other lines."""
    path = root / WORKSPACE_FILE
    line = f"packs: [{', '.join(names)}]"
    if not path.is_file():
        path.write_text(f'version: 1\n{line}\n')
        return
    lines = path.read_text().splitlines()
    start = next((i for i, text in enumerate(lines) if PACKS_KEY.match(text)), None)
    if start is None:
        lines.append(line)
    else:
        # a block list's items are indented, or start with a dash, under the key
        end = start + 1
        while end < len(lines) and lines[end].startswith((' ', '\t', '-')):
            end += 1
        lines[start:end] = [line]
    path.write_text('\n'.join(lines) + '\n')


def change_packs(root: Path, add: tuple[str, ...] = (), remove: tuple[str, ...] = ()) -> Resolved:
    """Add packs to a workspace's selection or remove them, leaving the file unchanged when the result does not resolve.

    Args:
        root: The workspace root.
        add: The packs to add.
        remove: The packs to remove.

    Returns:
        The workspace's configuration after the change.

    Raises:
        PackError: If a pack to remove is not selected, or a pack to add is unknown or not installed.
    """
    names = selected_packs(root)
    for name in remove:
        if name not in names:
            message = f"The pack '{name}' is not selected."
            raise PackError(message)
    names = [name for name in names if name not in remove]
    names += [name for name in dict.fromkeys(add) if name not in names]
    path = root / WORKSPACE_FILE
    before = path.read_text() if path.is_file() else None
    _write(root, names)
    try:
        return resolve(root)
    except PackError:
        if before is None:
            path.unlink()
        else:
            path.write_text(before)
        raise


def nothing_listed(kind: str, resolved: Resolved) -> str:
    """Say why a layer's list is empty: no pack is selected, or the selected packs have none.

    Args:
        kind: What the list holds, as `primitive` or `workflow`.
        resolved: The workspace's configuration.

    Returns:
        One line.

    Examples:
        >>> nothing_listed('workflow', resolve(Path('/nonexistent')))
        'Select a pack first with `veriphy pack add <pack>`.'
    """
    if all(pack.name == FRAMEWORK_PACK for pack in resolved.packs):
        return NO_PACK
    return f'The selected packs have no {kind}s.'
