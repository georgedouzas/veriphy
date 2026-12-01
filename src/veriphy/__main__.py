"""The `veriphy` command: `layers` (a group per layer), `config`, `pack` (the packs and their programs), `help`."""

import importlib
import sys
from collections.abc import Sequence
from pathlib import Path

import click

from veriphy.core import (
    PackError,
    available_packs,
    change_packs,
    find_workspace_root,
    layer_commands,
    pack_commands,
    resolve,
)
from veriphy.core._commands import run_command
from veriphy.core._config_cli import config
from veriphy.steps import load_steps

# the layers' groups, in layer order, each loaded only when named, so `--help` imports none of them
LAYERS = {
    'primitive': ('veriphy.primitives._cli', 'primitive', 'layer 0: list, describe or run a primitive, with no record'),
    'step': ('veriphy.steps._cli', 'step_group', 'layer 1: run a step and record it, list the steps and records'),
    'claims': ('veriphy.claims._cli', 'claims', 'layer 2: the claims the records name, and the claim graph'),
    'workflow': ('veriphy.workflows._cli', 'workflow', "layer 3: the workflows, and a target's next steps"),
    'agents': ('veriphy.agents._cli', 'agents', 'layer 4: the skills agents follow, with their recipes and templates'),
}
# verbs Lean runs, as `veriphy <verb>` (a tactic, on the goal) and `#veriphy <verb>` (a command, on a claim)
LEAN_VERBS = {
    'certify': 'veriphy certify "<script>": Sage finds a certificate, Lean checks the proof built from it',
    'search': 'veriphy search "<script>": run a script for guidance, closing nothing',
    'sample': '#veriphy sample c: sample the statement of c at values that meet its hypotheses',
    'test': '#veriphy test c "<script>": check c at instances, by the kernel or Sage',
    'levels': '#veriphy levels P: the level of each declaration under the prefixes P',
    'export': '#veriphy export P: the Lean claims under P, for the claim graph',
    'translate': '#veriphy translate e: how a Lean expression reaches Sage, and back',
    'translations': '#veriphy translations [check]: the translation tables in force, or a check of them',
    'coverage': '#veriphy coverage [d, …]: which goals of the declarations translate',
}


def _import(target: str) -> click.Command | None:
    """Return the click command a `<module>:<attribute>` target names."""
    module, _, attribute = target.partition(':')
    command = getattr(importlib.import_module(module), attribute)
    return command if isinstance(command, click.Command) else None


class PackGroup(click.Group):
    """The programs one pack declares, each imported only when named; `pack_group` builds one."""

    # each program's import target and help line, by name
    programs: dict[str, tuple[str, str]]

    def list_commands(self, ctx: click.Context) -> list[str]:
        """List the pack's programs."""
        return sorted(self.programs)

    def format_commands(self, ctx: click.Context, formatter: click.HelpFormatter) -> None:
        """List the programs in the help without importing them."""
        with formatter.section('Commands'):
            formatter.write_dl(sorted((name, about) for name, (_, about) in self.programs.items()))

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        """Return a program by importing its module."""
        program = self.programs.get(cmd_name)
        return None if program is None else _import(program[0])


def pack_group(name: str, programs: dict[str, tuple[str, str]]) -> PackGroup:
    """Return the group of a pack's programs.

    Args:
        name: The pack's name, the group's.
        programs: Each program's import target and help line, by name.

    Returns:
        The group.
    """
    group = PackGroup(name=name, help=f"The {name} pack's programs.")
    group.programs = programs
    return group


def _root(ctx: click.Context) -> Path:
    """Return the workspace root the `veriphy` command's `--root` names."""
    return find_workspace_root(ctx.find_root().params.get('root'))


class LayerGroup(click.Group):
    """A layer's group with the programs the selected packs mount in it: a mounted group's subcommands, or a command."""

    # the layer's own group, and the layer's name in `commands.<name>.layer`
    base: click.Group
    layer: str

    def _mounted(self, ctx: click.Context) -> dict[str, click.Command]:
        """Return the commands the packs mount here, by name; a mounted group gives its subcommands."""
        found: dict[str, click.Command] = {}
        for name, (target, _) in layer_commands(resolve(_root(ctx)), self.layer).items():
            command = _import(target)
            if isinstance(command, click.Group):
                found |= {sub: c for sub in command.list_commands(ctx) if (c := command.get_command(ctx, sub))}
            elif command is not None:
                found[name] = command
        return found

    def list_commands(self, ctx: click.Context) -> list[str]:
        """List the layer's own commands, then those the packs mount that the layer lacks."""
        own = self.base.list_commands(ctx)
        return own + sorted(set(self._mounted(ctx)) - set(own))

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        """Return the layer's own command, or one a pack mounts."""
        own = self.base.get_command(ctx, cmd_name)
        return own if own is not None else self._mounted(ctx).get(cmd_name)


def layer_group(base: click.Group, layer: str) -> LayerGroup:
    """Return a layer's group with the programs the selected packs mount in it.

    Args:
        base: The layer's own group.
        layer: The layer's name, as `commands.<name>.layer` gives it.

    Returns:
        The group, with the base's name, help, parameters and callback.
    """
    group = LayerGroup(name=base.name, help=base.help, params=base.params, callback=base.callback)
    group.base, group.layer = base, layer
    return group


class LayersGroup(click.Group):
    """`veriphy layers`: one group per layer, each imported only when named."""

    def list_commands(self, ctx: click.Context) -> list[str]:
        """List the layers' groups, in layer order."""
        return list(LAYERS)

    def format_commands(self, ctx: click.Context, formatter: click.HelpFormatter) -> None:
        """List the layers' groups in layer order without importing them, some of which import SageMath."""
        with formatter.section('Commands'):
            formatter.write_dl([(name, about) for name, (_, _, about) in LAYERS.items()])

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        """Return a layer's group by importing its module."""
        layer = LAYERS.get(cmd_name)
        if layer is None:
            return None
        base = _import(f'{layer[0]}:{layer[1]}')
        return layer_group(base, cmd_name) if isinstance(base, click.Group) else base


class PacksGroup(click.Group):
    """`veriphy pack`: `list`, and one group per selected pack that declares programs."""

    def list_commands(self, ctx: click.Context) -> list[str]:
        """List `list` and the packs that declare programs."""
        return sorted({*super().list_commands(ctx), *pack_commands(resolve(_root(ctx)))})

    def format_commands(self, ctx: click.Context, formatter: click.HelpFormatter) -> None:
        """List `list` and each pack's programs, without importing them."""
        rows = [(name, command.help or '') for name, command in self.commands.items()]
        programs = pack_commands(resolve(_root(ctx)))
        rows += [(pack, f"the {pack} pack's programs: {', '.join(sorted(p))}") for pack, p in programs.items()]
        with formatter.section('Commands'):
            formatter.write_dl(sorted(rows))

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        """Return `list`, or a pack's group of programs."""
        own = super().get_command(ctx, cmd_name)
        if own is not None:
            return own
        programs = pack_commands(resolve(_root(ctx))).get(cmd_name)
        return None if programs is None else pack_group(cmd_name, programs)


layers = LayersGroup(name='layers', help='One group per layer: primitive, step, claims, workflow, agents.')
packs = PacksGroup(name='pack', help="The workspace's selected packs, and the programs they declare.")


@packs.command(name='list', help='the selected packs, each after the packs it builds on, with what it checks')
@click.option('--paths', is_flag=True, help="print each pack's directory instead of what it checks")
@click.pass_context
def pack_list(ctx: click.Context, paths: bool) -> None:
    """List the selected packs with what each checks, or with its directory."""
    for pack in resolve(_root(ctx)).packs:
        about = str(pack.directory) if paths else str(pack.declared.get('description', ''))
        sys.stdout.write(f'{pack.name}\t{about}\n')


@packs.command(name='available', help='every pack you can select, with its kind and whether it is installed')
def pack_available() -> None:
    """List every pack with its kind, and the command that installs it when it is not installed."""
    for pack in available_packs():
        state = pack.install or 'installed'
        sys.stdout.write(f'{pack.name}\t{pack.kind}\t{state}\n')


def _change(ctx: click.Context, add: tuple[str, ...] = (), remove: tuple[str, ...] = ()) -> None:
    """Change the selection, then list the selected packs, or exit with status 1 naming the problem."""
    try:
        resolved = change_packs(_root(ctx), add=add, remove=remove)
    except PackError as exc:
        sys.stderr.write(f'{exc}\n')
        raise SystemExit(1) from exc
    sys.stdout.write(''.join(f"{p.name}\t{p.declared.get('description', '')}\n" for p in resolved.packs))


@packs.command(name='add', help='select packs in veriphy.yaml, creating it when there is none')
@click.argument('names', nargs=-1, required=True, metavar='PACK...')
@click.pass_context
def pack_add(ctx: click.Context, names: tuple[str, ...]) -> None:
    """Add packs to the workspace's selection."""
    _change(ctx, add=names)


@packs.command(name='remove', help='remove packs from veriphy.yaml')
@click.argument('names', nargs=-1, required=True, metavar='PACK...')
@click.pass_context
def pack_remove(ctx: click.Context, names: tuple[str, ...]) -> None:
    """Remove packs from the workspace's selection."""
    _change(ctx, remove=names)


def help_text(root: Path | None = None) -> str:
    """Return what `veriphy help` prints: the groups, the steps, the pack programs, and Lean's verbs under `math`.

    Args:
        root: The workspace root, found from the current directory when `None`.

    Returns:
        The text.
    """
    workspace = find_workspace_root(root)
    resolved = resolve(workspace)
    steps = load_steps(workspace)
    programs = pack_commands(resolved)
    names = [*LAYERS, *steps, *LEAN_VERBS, *(n for p in programs.values() for n in p)]
    width = max(map(len, names)) + 2
    lines = ['Layers (veriphy layers <layer> …):']
    lines += [f'  {name:<{width}}{about}' for name, (_, _, about) in LAYERS.items()]
    lines += ['', 'Steps (veriphy layers step <name> …, or veriphy.run(name, target, …) in Python):']
    lines += [f'  {name:<{width}}{step.kind:<10}{step.help}' for name, step in sorted(steps.items())]
    for pack, commands in sorted(programs.items()):
        lines += ['', f'The {pack} pack (veriphy pack {pack} <program> …):']
        lines += [f'  {name:<{width}}{about}' for name, (_, about) in sorted(commands.items())]
    if 'math' in {pack.name for pack in resolved.packs}:
        lines += ['', 'In Lean:']
        lines += [f'  {name:<{width}}{about}' for name, about in LEAN_VERBS.items()]
    return '\n'.join(lines) + '\n'


ROOT = click.Option(
    ['--root'],
    type=click.Path(path_type=Path),
    default=None,
    help='the workspace root (found by default)',
    # before `--help`, which is eager too, so the help lists the packs of the workspace given
    is_eager=True,
)
veriphy = click.Group(name='veriphy', params=[ROOT], help='Veriphy: its layers, its configuration and its packs.')
veriphy.add_command(layers)
veriphy.add_command(config)
veriphy.add_command(packs)


@veriphy.command(name='help', help='the layers, steps, pack programs and Lean verbs')
@click.pass_context
def help_command(ctx: click.Context) -> None:
    """Print the groups, the steps, the packs' programs and Lean's verbs."""
    sys.stdout.write(help_text(ctx.find_root().params.get('root')))


def main(argv: Sequence[str] | None = None) -> None:
    """Run a command of a layer, the configuration or a pack, or print the help.

    Args:
        argv: The command-line arguments, `sys.argv[1:]` when `None`.
    """
    run_command(veriphy, argv, 'veriphy')


if __name__ == '__main__':
    main()
