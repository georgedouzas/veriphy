"""The `claims` group of commands: the claim graph's levels, impact, clashes, slices and plans."""

import sys
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace

import click

from veriphy.core import GraphError, find_workspace_root
from veriphy.packs.ontology.claims._checks import clash_report, clashes, propose_excludes
from veriphy.packs.ontology.claims._impact import convention_impact, impact_report, plan, plan_report
from veriphy.packs.ontology.claims._levels import claim_levels, level_report
from veriphy.packs.ontology.claims._reasoning import Run, reason, reasoning_input, recheck
from veriphy.packs.ontology.claims._slices import render_slice, slice_claim
from veriphy.packs.ontology.claims._store import add_triples, confirm, load_graph, resolve_term
from veriphy.packs.ontology.claims._vocabulary import AXIOM, label_of, source_of, vocabulary_text
from veriphy.packs.ontology.primitives._checker import CHECKER_VARIABLE, build_checker, find_checker

FAILED, NOT_ACCEPTED = 1, 3
APPENDIX_DIR = 'appendix'
SUFFIXES = {'markdown': '.md', 'latex': '.tex'}
COMMANDS = {
    'recheck': 'recheck',
    'levels': 'claim_levels',
    'impact': 'convention_impact',
    'plan': 'plan',
    'slice': 'slice_claim',
    'clashes': 'clashes',
    'excludes': 'propose_excludes',
    'confirm': 'confirm',
    'axioms': 'reasoning_input',
    'vocabulary': 'vocabulary_text',
    'checker': 'build_checker',
}


def _out(text: str) -> None:
    """Write text to standard output."""
    sys.stdout.write(text)


def _exit_for(run: Run) -> None:
    """Exit with status 3 when the checker did not accept a complete run."""
    if not run.checked:
        sys.stderr.write(f'run {run.directory.name}: {run.label} ({run.report.get("status")})\n')
        raise SystemExit(NOT_ACCEPTED)


def _run_summary(run: Run) -> str:
    """Return the lines that describe a run."""
    theorem = f' ({run.theorem})' if run.theorem else ''
    lines = [
        f'run: {run.directory}',
        f'asserted: {len(run.asserted)}, derived: {len(run.derived)}, complete: {run.complete}',
        f'status: {run.status}, verdict: {run.label}{theorem}',
    ]
    if run.status == 'unchecked_no_checker':
        searched = run.report.get('searched')
        lines.append(f'checker not found at {", ".join(map(str, searched if isinstance(searched, list) else []))}')
        lines.append(f'build it with: {run.report.get("build")} (or set {CHECKER_VARIABLE})')
    if run.status in {'rejected', 'unreadable'}:
        lines.append(f'checker report: {run.report}')
    return '\n'.join(lines) + '\n'


def _cmd_recheck(args: SimpleNamespace) -> None:
    """Check a stored run again and compare its digest with the current graph."""
    run, matches = recheck(Path(args.run), load_graph(args.root))
    _out(_run_summary(run))
    _out('the current graph asserts the same triples\n' if matches else 'the current graph has changed since the run\n')
    _exit_for(run)


def _cmd_levels(args: SimpleNamespace) -> None:
    """Report the levels of every claim, or of one source."""
    graph = load_graph(args.root)
    run = reason(graph)
    _out(level_report(claim_levels(graph, run, args.source), run, graph))


def _cmd_impact(args: SimpleNamespace) -> None:
    """Report the nodes that assume a convention."""
    graph = load_graph(args.root)
    run = reason(graph)
    convention = resolve_term(args.convention, args.source)
    _out(impact_report(convention_impact(graph, run, convention), run, convention))


def _cmd_plan(args: SimpleNamespace) -> None:
    """Report what the working graph changes against a git revision."""
    result = plan(load_graph(args.root), args.against)
    _out(plan_report(result))
    if not result.checked:
        raise SystemExit(NOT_ACCEPTED)


def _cmd_slice(args: SimpleNamespace) -> None:
    """Print a claim's slice as agent context, refusing a slice that loses a consequence."""
    graph = load_graph(args.root)
    run = reason(graph)
    piece = slice_claim(graph, run, resolve_term(args.claim, args.source))
    if piece.lost:
        lost = ''.join(f'- {" ".join(label_of(t) for t in triple)}\n' for triple in sorted(piece.lost))
        sys.stderr.write(f'the slice loses consequences about {args.claim}, so it is not offered:\n{lost}')
        raise SystemExit(NOT_ACCEPTED)
    if not piece.keeps:
        sys.stderr.write(f'the slice is unchecked: full run {piece.full.label}, slice run {piece.own.label}\n')
    _out(render_slice(graph, piece))


def _cmd_clashes(args: SimpleNamespace) -> None:
    """Report the clashes of the graph."""
    graph = load_graph(args.root)
    run = reason(graph)
    _out(clash_report(clashes(graph, run), run))


def _cmd_excludes(args: SimpleNamespace) -> None:
    """Propose `excludes` triples, and write them as human assertions with `--confirm`."""
    graph = load_graph(args.root)
    proposed = propose_excludes(graph)
    _out(''.join(f'{label_of(s)} excludes {label_of(o)}\n' for s, _, o in proposed) or 'nothing to propose\n')
    if not args.confirm:
        return
    for triple in proposed:
        add_triples(graph.root, source_of(triple[0]), 'human', {triple})
    _out(f'wrote {len(proposed)} triples as human assertions\n')


def _cmd_confirm(args: SimpleNamespace) -> None:
    """Move one triple from a source's agent file to its human file."""
    root = find_workspace_root(args.root)
    triple = (
        resolve_term(args.subject, args.source),
        resolve_term(args.predicate, args.source, predicate=True),
        resolve_term(args.object, args.source),
    )
    _out(f'confirmed in {confirm(root, args.source, triple)}\n')


def _cmd_axioms(args: SimpleNamespace) -> None:
    """Print the generated axioms of the graph."""
    triples = reasoning_input(load_graph(args.root))
    _out(''.join(f'{s} {p} {o} .\n' for s, p, o in triples if s.startswith(f'<{AXIOM}') or o.endswith('#none>')))


def _cmd_vocabulary(args: SimpleNamespace) -> None:
    """Print the vocabulary, with the levels of the workspace's packs."""
    _out(vocabulary_text(args.root))


def _cmd_checker(args: SimpleNamespace) -> None:
    """Set up the checker and the reasoner ahead of first use, or print where the checker is."""
    if args.action == 'path':
        lookup = find_checker()
        _out(f'{lookup.path}\n' if lookup.path else f'not found at {", ".join(map(str, lookup.searched))}\n')
        if lookup.path is None:
            raise SystemExit(FAILED)
        return
    report = build_checker(reasoner_only=args.reasoner_only)
    _out(f'Open Ontologies {report.tag} ({report.commit})\nreasoner: {report.reasoner}\n')
    _out(f'checker: {report.checker}\n' if report.checker else 'checker: not set up (--reasoner-only)\n')


HANDLERS: dict[str, Callable[[SimpleNamespace], None]] = {
    'recheck': _cmd_recheck,
    'levels': _cmd_levels,
    'impact': _cmd_impact,
    'plan': _cmd_plan,
    'slice': _cmd_slice,
    'clashes': _cmd_clashes,
    'excludes': _cmd_excludes,
    'confirm': _cmd_confirm,
    'axioms': _cmd_axioms,
    'vocabulary': _cmd_vocabulary,
    'checker': _cmd_checker,
}


@click.group(
    name='claims',
    help='The claim graph: levels, impact, clashes, slices and plans. The steps validate, reason and appendix record.',
)
def claims() -> None:
    """Group the claim graph's commands, which `veriphy layers claims` mounts."""


def _command(name: str, *params: Callable[[Callable[..., None]], Callable[..., None]]) -> None:
    """Add one subcommand, its handler called with the workspace root and the subcommand's parameters."""
    handler = HANDLERS[name]

    @click.pass_context
    def command(ctx: click.Context, **values: object) -> None:
        """Run the handler in the workspace `veriphy --root` names, turning a graph error into status 1."""
        root = ctx.find_root().params.get('root')
        try:
            handler(SimpleNamespace(root=root, **values))
        except GraphError as exc:
            sys.stderr.write(f'{exc}\n')
            raise SystemExit(FAILED) from exc

    for param in reversed(params):
        command = param(command)
    claims.command(name=name, help=handler.__doc__)(command)


TERM = 'a label, <source>#<label>, lean:<name> or <iri>'
for _name in ('clashes', 'axioms', 'vocabulary'):
    _command(_name)
_command('excludes', click.option('--confirm', is_flag=True, help='write the proposed triples'))
_command('recheck', click.argument('run'))
_command('levels', click.option('--source', default=None, help='one source only'))
_command('impact', click.argument('source'), click.argument('convention'))
_command('slice', click.argument('source'), click.argument('claim'))
_command('plan', click.option('--against', default='HEAD', help='the git revision to compare with'))
_command('confirm', *(click.argument(field) for field in ('source', 'subject', 'predicate', 'object')))
_command(
    'checker',
    click.argument('action', type=click.Choice(['build', 'path'])),
    click.option('--reasoner-only', is_flag=True, help='fetch the release (the reasoner) only'),
)
