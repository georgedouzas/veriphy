"""Compute a workflow's next step from the records of its target, read in time order, and run it up to an agent."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from time import time_ns

from veriphy.core import StepError, level_trust, resolve, workflow_entries
from veriphy.steps import Argument, Record, RecordStore, Step, load_steps, read_record, run_step
from veriphy.steps._summary import summary

STOP = 'stop'
CLAIM = 'claim'
# a bound on the entries `next` walks, past which a workflow loops on records that never change
MAX_STEPS = 1000
# next to a record, the times a workflow replayed it, one per line in nanoseconds
REPLAYS = '.replays'


@dataclass(frozen=True)
class Next:
    """What a workflow does next for a target.

    Args:
        step: The step to run, or `None` when the workflow stopped or finished.
        reason: Why: the status or condition that stopped it, `done` at the end, or what the step waits for.
        agent: Whether the step is an agent's, which `run` does not run.
    """

    step: str | None
    reason: str
    agent: bool = False


def _names(root: Path, target: str) -> set[str]:
    """Return the values a record's inputs may name the target by: as given, and as a path of the workspace."""
    names = {target}
    path = Path(target) if Path(target).is_absolute() else root / target
    if path.exists():
        names |= {str(path), str(path.resolve())}
    return names


def _records(root: Path, target: str) -> list[tuple[int, Record]]:
    """Return the target's records, once at the time each was written and once at each time a workflow replayed it."""
    names = _names(root, target)
    found = []
    for path in RecordStore(root).all():
        record = read_record(path)
        if names & {str(v) for v in record.inputs.values()}:
            found += [(written, record) for written in [path.stat().st_mtime_ns, *_replays(path)]]
    return sorted(found, key=lambda item: item[0])


def _replays(path: Path) -> list[int]:
    """Return the times a workflow replayed a record."""
    log = path.with_suffix(REPLAYS)
    return [int(line) for line in log.read_text().split()] if log.is_file() else []


def _replayed(path: Path) -> None:
    """Note that a workflow replayed a record now, so it counts again for the entry it ran for."""
    with path.with_suffix(REPLAYS).open('a') as log:
        log.write(f'{time_ns()}\n')


def _holds(when: object, records: list[tuple[int, Record]], trusts: Mapping[str, str]) -> bool:
    """Return whether an entry's condition holds: `{without: <class>}` when no record grants a level of that class."""
    if not isinstance(when, dict):
        return True
    absent = when.get('without')
    return not any(trusts.get(str(r.level)) == absent for _, r in records if r.level)


def _index(entries: list[tuple[str, dict[str, object]]], step: str) -> int:
    """Return the position of a workflow's first entry for a step."""
    return next(i for i, (name, _) in enumerate(entries) if name == step)


def _spent(name: str, rules: dict[str, object], count: int) -> str | None:
    """Return where to go once a step's attempts are used up (`stop`, or an entry), or `None` while some remain."""
    attempts = rules.get('attempts')
    if not isinstance(attempts, int) or count < attempts:
        return None
    return str(rules.get('exhausted', STOP))


def _newer(own: list[tuple[int, Record]], after: int, written: list[int] | None) -> list[tuple[int, Record]]:
    """Return a step's records after a time, and before the next agent record when `written` gives their times."""
    bound = min((time for time in written or [] if time > after), default=None)
    return [(time, r) for time, r in own if time > after and (bound is None or time < bound)]


def _walk(
    entries: list[tuple[str, dict[str, object]]],
    agents: set[str],
    trusts: Mapping[str, str],
    records: list[tuple[int, Record]],
) -> Next:
    """Walk the entries from the start, consuming each step's newest record after the one consumed before it.

    A step that is not an agent's consumes only records older than the next agent record, so a record that one step
    replays for two entries counts for each of them.
    """
    position, after = 0, -1
    written = [time for time, r in records if r.step in agents]
    for _ in range(MAX_STEPS):
        if position >= len(entries):
            return Next(None, 'done')
        name, rules = entries[position]
        if not _holds(rules.get('when'), records, trusts):
            position += 1
            continue
        own = [(time, r) for time, r in records if r.step == name]
        newer = _newer(own, after, None if name in agents else written)
        spent = _spent(name, rules, len(own))
        if not newer:
            if spent is None:
                return Next(name, 'an artifact to record' if name in agents else 'not run yet', name in agents)
            if spent == STOP:
                return Next(None, f'{name} used its {rules["attempts"]} attempts')
            position = _index(entries, spent)
            continue
        after, record = newer[-1]
        destination = rules.get(record.status)
        if destination == STOP:
            return Next(None, record.status)
        if isinstance(destination, str) and spent is not None:
            destination = spent
            if destination == STOP:
                return Next(None, f'{name} used its {rules["attempts"]} attempts')
        position = _index(entries, destination) if isinstance(destination, str) else position + 1
    message = 'The workflow loops without its records changing'
    raise StepError(message)


def next_step(root: Path, workflow: str, target: str) -> Next:
    """Return a workflow's next step for a target, from its records alone.

    Args:
        root: The workspace root.
        workflow: The workflow's name.
        target: What the steps' inputs name, such as a Lean file.

    Returns:
        The next step, or why the workflow stopped or finished.

    Raises:
        StepError: If the workspace has no such workflow.
    """
    config = resolve(root)
    declared = config.section('workflows').get(workflow)
    if declared is None:
        message = f"No workflow is named '{workflow}': the workflows are {', '.join(config.section('workflows'))}"
        raise StepError(message)
    agents = {name for name, step in load_steps(root).items() if step.kind == 'agent'}
    return _walk(workflow_entries(declared), agents, level_trust(config), _records(root, target))


def flag(argument: Argument) -> str:
    """Return how the command line spells an input: its own flag, or `--name` with dashes."""
    return argument.flag or '--' + argument.name.replace('_', '-')


def _params(step: Step, target: str, given: Mapping[str, object], *, claim: bool) -> dict[str, object]:
    """Return a step's parameters from the workflow's inputs, by each input's name or flag, at its type.

    A file target is the first input of a step that is not given it. A claim target is every step's `--claim`.
    """
    params: dict[str, object] = {}
    for argument in step.arguments:
        spelled = flag(argument).removeprefix('--').replace('-', '_')
        value = given.get(argument.name, given.get(spelled))
        if value is None:
            continue
        values = value if isinstance(value, list) else [value]
        typed = [argument.type(str(v)) for v in values]
        params[argument.name] = typed if argument.many else typed[-1]
    positional = [a for a in step.arguments if not a.option]
    if positional and positional[0].name not in params and not claim:
        params[positional[0].name] = target
    # a target that names no file is the claim the steps are about, which every step takes as `--claim`
    if claim and CLAIM not in params:
        params[CLAIM] = target
    return params


def is_claim(root: Path, target: str) -> bool:
    """Return whether a workflow's target is a claim's name rather than a file of the workspace.

    Args:
        root: The workspace root.
        target: The target.

    Returns:
        Whether no file of the workspace has the target's path.
    """
    return not (Path(target) if Path(target).is_absolute() else root / target).exists()


def explain(workflow: str, target: str, planned: Next, steps: Mapping[str, Step], *, claim: bool = False) -> list[str]:
    """Return what a workflow does next for a target, for a person, with the exact command to type.

    Args:
        workflow: The workflow's name.
        target: The target: a file, or a claim's name.
        planned: Its next step, as `next_step` gives it.
        steps: The workspace's steps.
        claim: Whether the target is a claim, so every step's first input is given by name and its `--claim` is it.

    Returns:
        The lines to print.
    """
    if planned.step is None:
        done = planned.reason == 'done'
        return [f'{workflow} on {target}: ' + ('done' if done else f'stopped: {planned.reason}')]
    step = steps[planned.step]
    if planned.agent:
        return [
            f'{workflow} on {target}: next is {step.name}, an agent step: {step.help}',
            '  write the file, then record it:',
            (
                f'  veriphy layers step {step.name} <file> --claim {target} --by <your name>'
                if claim
                else f'  veriphy layers step {step.name} {target} --by <your name>'
            ),
        ]
    rest = step.arguments if claim else step.arguments[1:]
    needed = ''.join(f' {flag(a)} <{a.name}>' for a in rest if (not a.option or a.required) and a.name != CLAIM)
    return [
        f'{workflow} on {target}: next is {step.name}: {step.help}',
        '  run it, and the steps after it that need no agent:',
        f'  veriphy layers workflow run {workflow} {target}{needed}',
    ]


def run_workflow(root: Path, workflow: str, target: str, inputs: Mapping[str, object]) -> list[str]:
    """Run a workflow's steps that are not an agent's, in order, until an agent step or the end.

    Args:
        root: The workspace root.
        workflow: The workflow's name.
        target: A file, each step's first input unless given, or a claim's name, each step's `--claim`.
        inputs: The other inputs, by name, each given to the steps that take it.

    Returns:
        What each step run did, then what happens next, with the command to type.

    Raises:
        StepError: If a step's record does not name the target, or the workflow neither reaches an agent step nor its
            end within its bound of steps.
    """
    steps = load_steps(root)
    claim = is_claim(root, target)
    lines: list[str] = []
    for _ in range(MAX_STEPS):
        planned = next_step(root, workflow, target)
        if planned.step is None or planned.agent:
            return [*lines, *explain(workflow, target, planned, steps, claim=claim)]
        step = steps[planned.step]
        result = run_step(step, root, _params(step, target, inputs, claim=claim))
        if not _names(root, target) & {str(v) for v in result.record.inputs.values()}:
            given = step.arguments[0].name if step.arguments else 'none'
            message = (
                f'{step.name} ran on inputs that do not include {target}, so the workflow cannot find its record: '
                f"a file target must be each step's first input, here its {given}, or give the claim's name instead"
            )
            raise StepError(message)
        first = step.arguments[0].name if step.arguments else None
        lines += summary(result, root, first).splitlines()
        if result.replayed:
            # a replayed record keeps the time it was written, older than the workflow's position, so the time of
            # the replay is noted beside it
            _replayed(result.path)
    message = f'The workflow {workflow} did not reach an agent step or its end'
    raise StepError(message)
