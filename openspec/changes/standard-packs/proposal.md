# Proposal

## Why

The packs are still hard to follow:

- Each pack has its own structure. Some have workflows, playbooks, examples or skills, and others don't. Their pages
  have different sections.
- Two packs are defaults. A workspace without `veriphy.yaml` uses `math`, and every workspace carries the claim graph,
  its RDF libraries and its checker, whether it wants them or not.
- An extra brings a pack's libraries, but a pack whose libraries are missing still loads, and fails later.
- `veriphy[math]` doesn't exist: mathematics needs a separate SageMath install.
- The docs mention the layers but don't explain them, and say little about how agents use Veriphy through skills.

## What Changes

- **BREAKING** No pack is a default.
  - A workspace selects every pack it uses in `veriphy.yaml`. Without the file, a workspace has only the framework.
  - The claim graph moves into a new `ontology` pack: dependencies, conventions, reasoning checked by `oo-horn`, and
    the steps `validate`, `reason`, `appendix` and `check-concepts`.
  - The core's claims layer keeps `veriphy layers claims list`: each claim the records name, with its level.
- **BREAKING** Extras gate packs.
  - Every shipped pack declares `install: {extra, modules}` in its `pack.yaml`.
  - Selecting a pack whose modules are missing is an error that names the command to install them.
  - The core depends only on click, jsonschema and PyYAML. RDF moves to `veriphy[ontology]`.
- `veriphy[math]` installs passagemath, the pip-installable SageMath with PARI, GAP and its graph library.
  - The new command `veriphy-sage` runs the Sage session in the Python Veriphy is installed in.
  - The Lean bridge and the `sage` tool use `veriphy-sage`, and fall back to `sage -python`.
- Every pack has the same structure:
  - a `pack.yaml` with its sections in a fixed order, including a new one-line `description` and `install`;
  - `primitives/`, and at least one workflow named `check-<pack>`;
  - a playbook `agents/<pack>.md`, a docs page and an examples directory.
  - A test enforces this.
- A pack's commands can join a layer's group with `layer: <layer>`. The `ontology` pack mounts its commands under
  `veriphy layers claims` this way.
- A generic `check` skill drives any pack through its workflow and playbook. `research` moves to the `ontology` pack.
  `agents list`, `show` and `copy` search the workspace's packs when no `--pack` is given.
- The docs:
  - Each pack page has the same sections. Install, Steps, Levels, Conventions, Workflows and Agents are generated from
    its `pack.yaml`, and the examples are written by hand.
  - The user guide is rewritten around the five layers: what each is, why it exists, an example, its commands, and
    what packs add to it.
  - A new page explains how to use agents through the skills.

## Capabilities

### New Capabilities

- `core/standard-packs`: the structure every shipped pack follows, its extra, and the generic `check` skill.

### Modified Capabilities

- `core/workspace-config`:
  - no default pack;
  - extras gate packs;
  - `description` and `install` in `pack.yaml`;
  - commands mounted in a layer.
- `research/claim-graph`: the claim graph is the `ontology` pack, and the core keeps `claims list`.
- `distribution/sage-resolution`: `veriphy-sage` comes first.
- `distribution/documentation`: standard pack pages, the layers guide, and the agents page.
- `distribution/packaged-playbooks`: `agents` commands search the workspace's packs.

## Impact

- **Users:**
  - Workspaces without `veriphy.yaml`, Lean projects included, must add `packs: [math]` (or other packs).
  - The claim graph needs `packs: [ontology]` and `pip install 'veriphy[ontology]'`.
- **Code:**
  - `veriphy/claims` and `veriphy/primitives/graph` move into `veriphy/packs/ontology/`, and the core keeps
    `veriphy/claims` for `claims list`.
  - The configuration gains the install gate and layer mounts.
  - The math pack's `sage` tool changes, and the Lean bridge's Sage resolution changes.
  - `pyproject.toml` changes its dependencies and extras, and gains the `veriphy-sage` script.
- **Tests:** workspaces that relied on the default `math` pack write a `veriphy.yaml`, and the graph tests import
  `veriphy.packs.ontology`.
