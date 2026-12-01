"""Generate each pack's page: its hand-written introduction and examples, with the sections its pack.yaml gives."""

import tempfile
from collections.abc import Mapping
from pathlib import Path

import yaml

from veriphy.core import BUILTIN_PACKS, resolve
from veriphy.core._packs import pack_dir, pack_packages
from veriphy.steps import Step, load_steps
from veriphy.steps._registry import step_packs

DOCS = Path(__file__).resolve().parent
EXAMPLES = '\n## Examples\n'
PIPE = '\\|'


def page_name(pack: str) -> str:
    """Return a pack's page, relative to the docs: `packs/life_sciences.md` for `life-sciences`."""
    return f'packs/{pack.replace("-", "_")}.md'


def _escape(text: str) -> str:
    """Return text for a Markdown table cell: pipes and brackets escaped, so they read as text."""
    return text.replace('|', PIPE).replace('[', '\\[').replace(']', '\\]')


def _usage(step: Step) -> str:
    """Return a step's command line, with its arguments and its required options."""
    words = [f'veriphy layers step {step.name}']
    words += [f'<{a.name}>' for a in step.arguments if not a.option]
    words += [
        f'{a.flag or "--" + a.name.replace("_", "-")} <{a.name}>' for a in step.arguments if a.option and a.required
    ]
    return ' '.join(words)


def _install(pack: str, declared: Mapping[str, object], packs: list[str]) -> list[str]:
    """Return the Install section: the extra, the workspace's file, and the packs it builds on."""
    install = declared.get('install')
    extra = install.get('extra') if isinstance(install, dict) else pack
    lines = ['## Install', '', '```sh', f"pip install 'veriphy[{extra}]'", '```', '']
    lines += [
        "Then select the pack in the workspace's `veriphy.yaml`:",
        '',
        '```yaml',
        'version: 1',
        f'packs: [{pack}]',
        '```',
    ]
    below = [p for p in packs if p not in ('core', pack)]
    if below:
        names = ', '.join(f'[`{p}`](../{page_name(p)})' for p in below)
        lines += ['', f'It builds on {names}, whose steps, levels and workflows come with it.']
    return [*lines, '']


def _steps(pack: str, steps: Mapping[str, Step], owners: Mapping[str, str], grants: Mapping[str, object]) -> list[str]:
    """Return the Steps section: one subsection per step of the pack, with its command, inputs and level."""
    own = sorted(name for name, owner in owners.items() if owner == pack and name in steps)
    lines = ['## Steps', '']
    if not own:
        return [*lines, 'The pack adds no step of its own.', '']
    lines += ['| Step | Kind | Checks | Grants |', '|---|---|---|---|']
    for name in own:
        level = grants.get(name)
        lines.append(f'| [`{name}`](#{name}) | {steps[name].kind} | {_escape(steps[name].help)} | {level or ""} |')
    lines.append('')
    for name in own:
        step = steps[name]
        lines += [f'### `{name}`', '', (step.help[:1].upper() + step.help[1:]).rstrip('.') + '.', '']
        lines += ['```text', _usage(step), '```', '', '| Input | Help |', '|---|---|']
        for argument in step.arguments:
            spelled = (
                f'<{argument.name}>' if not argument.option else argument.flag or '--' + argument.name.replace('_', '-')
            )
            lines.append(f'| `{spelled}` | {_escape(argument.help or argument.name)} |')
        level = grants.get(name)
        lines += ['', f'It grants `{level}` when it accepts.' if level else 'It grants no level.', '']
    return lines


def _levels(pack: str, levels: Mapping[str, object], sources: Mapping[str, str]) -> list[str]:
    """Return the Levels section: the levels the pack declares, each with its trust class and the level below it."""
    own = [name for name in levels if sources.get(f'levels.{name}') == pack]
    lines = ['## Levels', '']
    if not own:
        return [
            *lines,
            'The pack declares no level of its own: its steps grant the levels of the packs it builds on.',
            '',
        ]
    lines += ['| Level | Trust class | Above | Means |', '|---|---|---|---|']
    for name in own:
        declared = levels[name]
        spec: dict[str, object] = declared if isinstance(declared, dict) else {}
        meaning = _escape(str(spec.get('description', '')))
        lines.append(f'| `{name}` | {spec.get("trust", "")} | `{spec.get("above", "")}` | {meaning} |')
    return [*lines, '']


def _conventions(declared: Mapping[str, object]) -> list[str]:
    """Return the Conventions section: each aspect a claim may assume, with its choices."""
    conventions = declared.get('conventions')
    lines = ['## Conventions', '']
    if not isinstance(conventions, dict) or not conventions:
        return [*lines, 'The pack declares no conventions.', '']
    lines += ['Choices of one aspect exclude each other: a claim resting on two of them clashes.', '']
    lines += ['| Aspect | Choices |', '|---|---|']
    lines += [f'| `{aspect}` | {", ".join(f"`{c}`" for c in choices)} |' for aspect, choices in conventions.items()]
    return [*lines, '']


def _workflows(declared: Mapping[str, object]) -> list[str]:
    """Return the Workflows section: each workflow's steps in order, with what a result leads to."""
    workflows = declared.get('workflows')
    lines = ['## Workflows', '']
    for name, entries in (workflows if isinstance(workflows, dict) else {}).items():
        shown = []
        for entry in entries:
            if isinstance(entry, str):
                shown.append(f'`{entry}`')
            else:
                step, rules = next(iter(entry.items()))
                shown.append(f'`{step}` ({", ".join(f"{k}: {v}" for k, v in rules.items())})')
        lines.append(f'- `{name}`: {" → ".join(shown)}')
    lines += [
        '',
        '`veriphy layers workflow next <workflow> <claim>` names the next step, and `workflow run` runs the steps',
    ]
    return [
        *lines,
        'that need no agent. The [user guide](../overview/user_guide.md#5-workflows) explains workflows.',
        '',
    ]


def _agents(pack: str, directory: Path) -> list[str]:
    """Return the Agents section: the pack's skills, the one named after it first."""
    skills = sorted(p.parent.name for p in (directory / 'agents' / 'skills').glob('*/SKILL.md'))
    others = [skill for skill in skills if skill != pack]
    lines = ['## Agents', '', f'The pack\'s skill, `/veriphy:{pack}`, tells an agent how to check the pack\'s claims.']
    lines += [f'Outside Claude Code, print it with `veriphy layers agents show {pack}`.', '']
    if others:
        lines += [f'The pack also ships {", ".join(f"`/veriphy:{skill}`" for skill in others)}.', '']
    return [*lines, 'The [agents and skills page](../overview/skills.md) explains skills.', '']


def render(pack: str, handwritten: str) -> str:
    """Return a pack's page: its title and introduction, Install, its examples, then the generated reference.

    Args:
        pack: The pack.
        handwritten: The hand-written page: a title, an introduction, and `## Examples`.

    Returns:
        The page.
    """
    head, _, examples = handwritten.partition(EXAMPLES)
    directory = pack_dir(pack_packages()[pack])
    declared = yaml.safe_load((directory / 'pack.yaml').read_text())
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / 'veriphy.yaml').write_text(f'version: 1\npacks: [{pack}]\n')
        resolved = resolve(root)
        steps, owners = load_steps(root), step_packs(root)
    packs = [p.name for p in resolved.packs]
    grants = {name: spec.get('grants') for name, spec in resolved.section('steps').items() if isinstance(spec, dict)}
    lines = [head.rstrip('\n'), '', *_install(pack, declared, packs), '## Examples', '', examples.strip('\n'), '']
    lines += _steps(pack, steps, owners, grants)
    lines += _levels(pack, resolved.section('levels'), resolved.sources)
    lines += _conventions(declared)
    lines += _workflows(declared)
    lines += _agents(pack, directory)
    return '\n'.join(lines)


def main() -> None:
    """Write every pack's page into the site."""
    import mkdocs_gen_files  # noqa: PLC0415

    for pack in BUILTIN_PACKS:
        if pack == 'core':
            continue
        name = page_name(pack)
        with mkdocs_gen_files.open(name, 'w') as page:
            page.write(render(pack, (DOCS / name).read_text()))


# gen-files runs the script by its path, and a test imports it under its own name, to render pages
if __name__ in {'__main__', '<run_path>'}:
    main()
