## MODIFIED Requirements

### Requirement: Playbooks by pack

`agents list`, `agents show` and `agents copy` SHALL take `--pack`, and `agents path` SHALL require it:

- `agents list` without `--pack` SHALL list the entries of every selected pack, each with its pack.
- `agents show` and `agents copy` without `--pack` SHALL find the name among the selected packs. They SHALL refuse a
  name that two packs ship, naming both.

#### Scenario: The statistics playbooks
- **WHEN** `veriphy layers agents list --pack statistics` runs
- **THEN** it lists `skills/reproduce/SKILL.md` and `skills/statistics/SKILL.md`, and no math recipe

#### Scenario: Searching the workspace's packs
- **WHEN** a workspace lists `packs: [math]` and `veriphy layers agents show recipes/sos` runs
- **THEN** it prints the math pack's recipe, `skills/certify/recipes/sos.md`
