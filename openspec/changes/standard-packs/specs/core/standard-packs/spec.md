## ADDED Requirements

### Requirement: Pack layout
Every shipped pack, subfield packs included, SHALL hold:

- `__init__.py` and `pack.yaml`,
- `primitives/`, holding the Python its primitives call,
- `agents/skills/<pack>/SKILL.md`, its skill, with the `name` and `description` frontmatter of a Claude Code skill,
- a docs page `docs/packs/<pack>.md`,
- an examples directory `docs/examples/<pack>/`.

The framework pack is exempt. A test SHALL check every shipped pack and name what is missing.

#### Scenario: A pack without a playbook
- **WHEN** a shipped pack has no `agents/skills/<pack>/SKILL.md`
- **THEN** the structure test fails and names the pack and the file

### Requirement: Pack file order
A shipped pack's `pack.yaml` SHALL hold its top-level keys in this order, each present only when used:

- `version`, `name`, `description`, `kind`, `install`, `requires`,
- `levels`, `conventions`, `tools`, `primitives`, `scopes`,
- `steps`, `workflows`, `commands`.

`description` SHALL be one line, and `veriphy pack list` SHALL show it.

#### Scenario: Keys out of order
- **WHEN** a shipped pack lists `steps` before `primitives`
- **THEN** the structure test fails and names the pack

### Requirement: Pack kinds
A shipped pack's `kind` SHALL be `cross-domain` for a method any field can use, such as `ontology`, and `domain` for a
field or a subfield. The docs SHALL list the two kinds apart.

#### Scenario: The claim graph is not a domain
- **WHEN** a reader opens the packs page
- **THEN** `ontology` is listed under cross-domain packs, and `physics` under domain packs

### Requirement: Check workflow
Every shipped pack SHALL declare at least one workflow, and one of them SHALL be named `check-<pack>`. It SHALL start
with the agent step that records what the agent wrote, `record-claims` or, for `math`, `record-statement`, and then run
the pack's own check steps.

#### Scenario: Chemistry
- **WHEN** a workspace lists `packs: [chemistry]`
- **THEN** `veriphy layers workflow list` lists `check-chemistry` with `record-claims, check-molecule`

### Requirement: Generic check skill
The framework pack SHALL ship a `check` skill. It SHALL check the claims of a source in any workspace:

- it reads the workspace's packs and workflows,
- it follows the playbook of the pack whose workflow it runs,
- it runs `workflow next` and `workflow run`, and writes and records the agent steps,
- it reports each claim with its level.

The plugin SHALL list the skills of every pack that has any.

#### Scenario: Checking a table
- **WHEN** an agent runs the `check` skill on a paper's GDP claim in a workspace that lists `economics`
- **THEN** it follows `check-economics`, records the claims, runs `recompute`, and reports the claim's level

### Requirement: Skills layout
Everything a pack ships for agents SHALL be a skill: a directory `agents/skills/<name>/` holding a `SKILL.md` that
starts with the skill's `name` and `description`, with the files the skill uses beside it. `veriphy layers agents
show <skill>` SHALL print a skill by its name, and a file by the end of its path. A test SHALL check every skill's
layout and that the plugin lists its directory.

#### Scenario: A pack's skill
- **WHEN** a workspace lists `packs: [physics]` and `veriphy layers agents show physics` runs
- **THEN** it prints `agents/skills/physics/SKILL.md`, which starts with `name: physics`

### Requirement: Skill sections
Every skill SHALL hold these sections, in order: Workspace, Method, Layer 3: the workflow, Layer 1: the steps,
Layer 0: the primitives, Layer 2: the claims, and Rules. Each layer section SHALL name the CLI commands the skill runs
at that layer. A pack's own skill's Method SHALL say how to find the field's claims, how to turn them into the steps'
inputs, and how to read the results, with a worked example on the pack's examples that runs as written.

#### Scenario: A skill without a method
- **WHEN** a skill has no Method section
- **THEN** the skill test fails and names the skill
