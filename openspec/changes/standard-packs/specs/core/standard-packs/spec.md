## ADDED Requirements

### Requirement: Pack layout
Every shipped pack, subfield packs included, SHALL hold:

- `__init__.py` and `pack.yaml`;
- `primitives/`, holding the Python its primitives call;
- `agents/<pack>.md`, its playbook;
- a docs page `docs/packs/<pack>.md`;
- an examples directory `docs/examples/<pack>/`.

The framework pack is exempt. A test SHALL check every shipped pack and name what is missing.

#### Scenario: A pack without a playbook
- **WHEN** a shipped pack has no `agents/<pack>.md`
- **THEN** the structure test fails and names the pack and the file

### Requirement: Pack file order
A shipped pack's `pack.yaml` SHALL hold its top-level keys in this order, each present only when used:

- `version`, `name`, `description`, `install`, `requires`;
- `levels`, `conventions`, `tools`, `primitives`, `scopes`;
- `steps`, `workflows`, `commands`.

`description` SHALL be one line, and `veriphy pack list` SHALL show it.

#### Scenario: Keys out of order
- **WHEN** a shipped pack lists `steps` before `primitives`
- **THEN** the structure test fails and names the pack

### Requirement: Check workflow
Every shipped pack SHALL declare at least one workflow, and one of them SHALL be named `check-<pack>`. It SHALL start
with the agent step that records what the agent wrote, `record-claims` or, for `math`, `record-statement`, and then run
the pack's own check steps.

#### Scenario: Chemistry
- **WHEN** a workspace lists `packs: [chemistry]`
- **THEN** `veriphy layers workflow list` lists `check-chemistry` with `record-claims, check-molecule`

### Requirement: Generic check skill
The framework pack SHALL ship a `check` skill. It SHALL check the claims of a source in any workspace:

- it reads the workspace's packs and workflows;
- it follows the playbook of the pack whose workflow it runs;
- it runs `workflow next` and `workflow run`, and writes and records the agent steps;
- it reports each claim with its level.

The plugin SHALL list the skills of every pack that has any.

#### Scenario: Checking a table
- **WHEN** an agent runs the `check` skill on a paper's GDP claim in a workspace that lists `economics`
- **THEN** it follows `check-economics`, records the claims, runs `recompute`, and reports the claim's level
