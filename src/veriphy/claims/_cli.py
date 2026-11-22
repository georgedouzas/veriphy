"""The `claims` group of the core: `veriphy layers claims list`. Packs mount their own claims commands beside it."""

import sys

import click

from veriphy.claims._list import list_claims
from veriphy.core import find_workspace_root


@click.group(name='claims', help='The claims the records name, with their levels, and what packs add.')
def claims() -> None:
    """Report on the claims."""


@claims.command(name='list', help='each claim the records name with --claim, with its highest level and its records')
@click.pass_context
def list_command(ctx: click.Context) -> None:
    """Print each claim with its level and its number of records."""
    rows = list_claims(find_workspace_root(ctx.find_root().params.get('root')))
    if not rows:
        sys.stdout.write('no record names a claim: give a step --claim <name>\n')
        return
    sys.stdout.write(''.join(f'{row.claim}\t{row.shown_level}\t{row.records}\n' for row in rows))
