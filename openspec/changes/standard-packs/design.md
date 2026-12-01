# Design

## The pack tree after the change

```text
veriphy/packs/
  core/            the framework: none, record-statement, record-claims, the check skill
  ontology/        the claim graph (was veriphy/claims and veriphy/primitives/graph)
  math/            Lean and Sage            number_theory/  group_theory/  graph_theory/
  statistics/                                epidemiology/
  social_science/  requires statistics, ontology
  economics/       requires statistics       econometrics/
  physics/                                   particle_physics/  general_relativity/
  life_sciences/   requires ontology         genomics/
  chemistry/
```

Every pack directory, the framework's excepted:

```text
<pack>/__init__.py
<pack>/pack.yaml          version, name, description, install, requires, levels, conventions, tools, primitives,
                          scopes, steps, workflows, commands
<pack>/primitives/        the Python its primitives call
<pack>/agents/<pack>.md   its playbook, agents/skills/<skill>/SKILL.md when it has a skill of its own
```

The pack also has `docs/packs/<pack>.md` and `docs/examples/<pack>/`. `tests/packs/test_structure.py` checks all of
this, and checks that every pack has a `check-<pack>` workflow starting with `record-claims`.

## The install gate

`_find_pack` reads `install.modules` and checks each with `importlib.util.find_spec`. A module that is missing raises
`PackError`, naming the pack, the modules and `pip install 'veriphy[<extra>]'`.

- The check runs when a workspace resolves, so every command that reads the workspace reports it.
- `find_spec` imports a module's parents only, never the module itself. So `sage.all` checks that `sage` is installed
  without the cost of loading Sage.

## No default pack

- `DEFAULT` becomes `{'version': 1, 'packs': []}`, and `DEFAULT_PACKS` becomes `()`.
- A `lakefile.toml` still marks a workspace root, but implies no pack.
- `installed()` resolves every installed pack whose modules are present. It serves callers outside a workspace, such
  as `veriphy help` outside a project.
- The tests that relied on the default write `veriphy.yaml` with `packs: [math]` in their fixtures.

## The ontology pack and the claims layer

- `veriphy/claims/*` (graph) and `veriphy/primitives/graph/*` move to `veriphy/packs/ontology/claims/` and
  `veriphy/packs/ontology/primitives/`.
- `veriphy/packs/core/claims/_concepts.py` moves to `veriphy/packs/ontology/primitives/`.
- `veriphy/claims` stays in the core with one module: `claims list` reads the records, keeps those with a `claim`
  input, and ranks their levels by the workspace's level order.
- The `ontology` pack declares its CLI group as `commands: {graph: {command: veriphy.packs.ontology.claims:claims,
  layer: claims, help: …}}`.

### Layer mounts

`LayersGroup.get_command` wraps each layer's group in a `LayerGroup`. Its `list_commands` and `get_command` add the
programs of the selected packs that name this layer:

- a mounted program that is a group contributes its subcommands,
- a mounted program that is a single command joins under its own name,
- the layer's own commands win a name clash, and `config check` reports the clash.

The steps group keeps its own dynamic listing, and mounts add to it in the same way.

## Math through passagemath

- `veriphy[math] = ["passagemath-standard>=10.8"]`, with `install.modules: [sage.all]`.
- `[project.scripts] veriphy-sage = "veriphy.packs.math.primitives.sage.__main__:main"` adds the console script.
- The `sage` tool runs `['{python}', '{env:VERIPHY_SAGE_SESSION|-m veriphy.packs.math.primitives.sage}']`.
  `VERIPHY_SAGE_CMD` is no longer read by the tool. It still works in the Lean bridge, which tries in order:
  1. `VERIPHY_SAGE_CMD -python …`,
  2. `veriphy-sage`,
  3. `sage -python …`.
- **CI and nox.** System Sage stays in CI, because the `tests` session runs in a venv over Sage's own Python. The
  session installs every extra except `math`, so passagemath never shadows the system Sage. `all` excludes `math` for
  the same reason, and the docs and README say so. The docs session installs the same extras.

## The generic check skill

`packs/core/agents/skills/check/SKILL.md` runs any pack:

1. `veriphy layers workflow list` gives the workflows.
2. The skill chooses the workflow named `check-<pack>` for the claim's field.
3. It reads that pack's playbook with `veriphy layers agents show <pack>.md`.
4. `workflow next` names each step. The skill does the agent steps and records them, and lets `workflow run` do the
   rest.
5. If the workspace has the ontology pack, `claims list` or `claims levels` gives the report.

The plugin's `skills` list holds `packs/core/agents/skills`, plus every pack's `agents/skills` that exists.

## Standard pack pages

`docs/generate_packs.py` runs under gen-files.

- **Input.** For each pack it reads the hand-written `docs/packs/<pack>.md`: the title, the introduction, and
  `## Examples` with its subsections.
- **Output.** It writes the page with these sections inserted:
  - `## Install`, after the introduction: the extra, the libraries, and the `veriphy.yaml` lines,
  - after the examples: `## Steps` (step, kind, what it does, level), `## Levels`, `## Conventions`, `## Workflows`
    and `## Agents` (the playbook, and the skills).
- **The test.** `tests/docs` checks that every hand-written page has exactly a title, an introduction and
  `## Examples`, so the pages stay alike.
- **The math pack.** Its page keeps a first session as its examples. The rest of its material moves to
  `docs/packs/math_guide.md`, beside the existing `math_components.md`.

## The guide around the layers

`docs/overview/user_guide.md` becomes:

1. Overview: the five layers in a diagram, and what a pack is.
2. Primitives.
3. Steps: records, comparisons, levels and trust classes.
4. Claims: `claims list`, then the ontology pack's graph.
5. Workflows.
6. Agents.
7. Packs: choosing, combining and writing them.
8. Python.
9. Glossary.

Every console session in it runs in the example study, whose `veriphy.yaml` selects `social-science`, which brings
`ontology`.

## The agents page

`docs/overview/skills.md` covers:

- installing the plugin,
- the skills, with each one's pack and workflow,
- what a skill does, step by step on the example study, with the commands the agent runs and their real output,
  executed,
- writing a playbook and a skill.
