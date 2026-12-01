"""Keep the steps that layers and packs register, and load every pack's registrations by name."""

import importlib
from dataclasses import replace
from pathlib import Path

from veriphy.core import StepError, installed, resolve
from veriphy.steps._declared import declared_step
from veriphy.steps._runner import Argument, Params, Prepared, Step

LAYERS = ('primitives', 'steps', 'claims', 'workflows', 'agents')
CLAIM = 'claim'
CLAIM_ARGUMENT = Argument(
    CLAIM,
    'the claim this check is about: its level and its workflows follow the record',
    option=True,
)
_STEPS: dict[str, Step] = {}
# the pack that registered each step. A step of no pack is always available
_OWNERS: dict[str, str] = {}


def register(*steps: Step, pack: str = '') -> None:
    """Add steps to the registry.

    Args:
        *steps: The steps. Registering the same step again is harmless.
        pack: The pack that defines them, so a workspace that does not select it does not see them.

    Raises:
        StepError: If another step already has the name.

    Examples:
        >>> from veriphy.steps._runner import Outcome, Prepared
        >>> echo = Step('echo-doctest', 'evidence', lambda root, p: Prepared({}), lambda root, p, q: Outcome('ok'))
        >>> register(echo)
        >>> register(echo)
        >>> 'echo-doctest' in registered()
        True
    """
    for step in steps:
        known = _STEPS.get(step.name)
        if known is not None and known is not step:
            message = f"Two steps are named '{step.name}': rename one of them"
            raise StepError(message)
        _STEPS[step.name] = step
        _OWNERS[step.name] = pack


def registered() -> dict[str, Step]:
    """Return the registered steps, by name, without loading any pack."""
    return dict(_STEPS)


def _import_layer(package: str, layer: str) -> None:
    """Import a pack's layer subpackage, so it registers its steps. A pack without that layer is skipped."""
    module = f'{package}.{layer}'
    try:
        importlib.import_module(module)
    except ModuleNotFoundError as exc:
        if exc.name not in {module, package}:
            raise


def load_steps(root: Path | None = None) -> dict[str, Step]:
    """Import the selected packs' layer subpackages, so each registers its steps, and return their steps.

    Args:
        root: The workspace whose `veriphy.yaml` selects the packs, or every installed pack when `None`.

    Returns:
        The selected packs' steps, by name.
    """
    config = resolve(root) if root is not None else installed()
    selected = {pack.name for pack in config.packs}
    for pack in config.packs:
        if pack.package is None:
            continue
        for layer in LAYERS:
            _import_layer(pack.package, layer)
    steps = {name: step for name, step in _STEPS.items() if _OWNERS.get(name) in selected or not _OWNERS.get(name)}
    scopes = config.section('scopes')
    for name, spec in config.section('steps').items():
        if isinstance(spec, dict) and 'code' in spec:
            continue
        steps[name] = declared_step(name, spec if isinstance(spec, dict) else {}, scopes)
    return {name: with_claim(step) for name, step in steps.items()}


def with_claim(step: Step) -> Step:
    """Return a step that takes `--claim`, kept in its record and its digest, unless it has a claim input of its own.

    Every record can then name the claim it is about: `claims list` reads its level, and a workflow on the claim finds
    it.

    Args:
        step: The step.

    Returns:
        The step with the claim argument.
    """
    if any(argument.name == CLAIM for argument in step.arguments):
        return step

    def prepare(root: Path, params: Params) -> Prepared:
        """Read the step's own inputs, then the claim, which enters the digest and the record's inputs."""
        prepared = step.prepare(root, params)
        claim = params.get(CLAIM)
        if not claim:
            return prepared
        contents = {**prepared.contents, CLAIM: str(claim)}
        return replace(prepared, contents=contents, sources={**prepared.sources, CLAIM: str(claim)})

    return replace(step, prepare=prepare, arguments=(*step.arguments, CLAIM_ARGUMENT))


def step_packs(root: Path | None = None) -> dict[str, str]:
    """Return the pack, or `veriphy.yaml`, that defines each step of a workspace.

    Args:
        root: The workspace, or every installed pack when `None`.

    Returns:
        Each step's source, by name.
    """
    config = resolve(root) if root is not None else installed()
    owners = {name: owner for name, owner in _OWNERS.items() if owner}
    owners |= {
        entry.removeprefix('steps.'): source for entry, source in config.sources.items() if entry.startswith('steps.')
    }
    return owners
