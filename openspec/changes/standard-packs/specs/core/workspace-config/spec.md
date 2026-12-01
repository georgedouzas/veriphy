## MODIFIED Requirements

### Requirement: Workspace file
A workspace MAY hold `veriphy.yaml` at its root, with `version: 1` and the optional keys `packs`, `tools`,
`primitives`, `scopes`, `steps`, `levels`, `conventions`, `workflows` and `playbooks`. Without the file, or with no
`packs`, the workspace SHALL have the framework pack alone. No other pack SHALL be implied, also not in a Lean
project. Unknown keys SHALL be errors naming the key and its path.

#### Scenario: No file
- **WHEN** a workspace has no `veriphy.yaml`
- **THEN** `veriphy pack list` lists only `core`, and `veriphy layers step list` lists only `record-statement` and
  `record-claims`

#### Scenario: A Lean project
- **WHEN** a Lean project has a `lakefile.toml` and no `veriphy.yaml`
- **THEN** it has no `check` step until its `veriphy.yaml` lists `math`

#### Scenario: A typo
- **WHEN** the file has the key `tool:` instead of `tools:`
- **THEN** `config check` fails and names the key

### Requirement: Packs
An entry of `packs` SHALL be a name, of a shipped pack or one resolved through the `veriphy.packs` entry point, or a
path to a directory holding a `pack.yaml` in the workspace file's schema, with `name`, `description`, `install` and
`requires` added. The framework pack SHALL come first in every workspace, unnamed, and each other pack SHALL be loaded
after the packs it requires. A local pack's Python SHALL import from its directory, and a tool's command MAY name
`{pack}`, the pack's directory.

#### Scenario: Requirements are loaded
- **WHEN** a workspace lists `packs: [econometrics]`
- **THEN** the resolved config holds `core`, `statistics`, `economics` and `econometrics`, in that order

#### Scenario: A field without Lean
- **WHEN** a workspace lists `packs: [./packs/economics]`, whose function sits beside its `pack.yaml`
- **THEN** the resolved config holds that pack's entries, its function imports, and no Lean or SageMath primitive

### Requirement: Pack commands
A pack MAY declare programs in a `commands` section, each as `{command: <module>:<attribute>, help: <one line>}`
naming a click command. A program MAY add `layer: <layer>`, one of `primitive`, `step`, `claims`, `workflow` and
`agents`. It then joins that layer's group: a group's subcommands join it one by one, and a single command joins it
under its own name. A program without `layer` SHALL be grouped under `veriphy pack <pack>`. Each program SHALL be
imported only when it is named, and `veriphy pack list` SHALL list the selected packs, each after the packs it requires.

#### Scenario: The math pack's programs
- **WHEN** a workspace lists `packs: [math]` and a user runs `veriphy pack math --help`
- **THEN** it lists `certificates` and `translations` with their help

#### Scenario: A program in a layer
- **WHEN** a workspace lists `packs: [ontology]`
- **THEN** `veriphy layers claims --help` lists `list` and the ontology pack's commands, such as `levels` and
  `clashes`

#### Scenario: An unselected pack
- **WHEN** a workspace lists no packs
- **THEN** `veriphy pack --help` lists `list` and no `math` group, and `veriphy layers claims --help` lists only `list`

## ADDED Requirements

### Requirement: Selecting packs from the command line
`veriphy pack available` SHALL list every shipped pack with its kind, whether its extra is installed and, when it is
not, the command that installs it. `veriphy pack add <pack>…` SHALL add packs to the workspace's `packs`, creating
`veriphy.yaml` with `version: 1` when there is none, and SHALL refuse a pack that is unknown or not installed, leaving
the file unchanged. `veriphy pack remove <pack>…` SHALL remove packs from `packs`. Both SHALL keep the file's other
keys, and print the selected packs after the change.

#### Scenario: A new workspace
- **WHEN** a directory has no `veriphy.yaml` and a user runs `veriphy pack add statistics`
- **THEN** `veriphy.yaml` holds `version: 1` and `packs: [statistics]`, and `veriphy pack list` lists `core` and
  `statistics`

#### Scenario: A pack that is not installed
- **WHEN** a user runs `veriphy pack add math` without the `math` extra
- **THEN** the command exits with status 1, prints ``Install the math pack with `pip install 'veriphy[math]'`.``, and the file is unchanged

### Requirement: Empty lists say why
A layer's `list` command that finds nothing SHALL print one capitalised sentence saying why, never an empty output.
With no pack selected, it SHALL say how to select one.

#### Scenario: No pack
- **WHEN** a workspace selects no pack and a user runs `veriphy layers primitive list`
- **THEN** it prints ``Select a pack first with `veriphy pack add <pack>`.``

### Requirement: Extras gate packs
A pack MAY declare `install: {extra: <name>, modules: [<module>, …]}`. When a selected pack names a module that is not
importable, resolving the workspace SHALL fail. The error SHALL name the pack, the missing modules and the command
`pip install 'veriphy[<extra>]'`. Every shipped pack except the framework pack SHALL declare its install, and each
extra SHALL install the modules it names.

#### Scenario: A missing library
- **WHEN** a workspace lists `packs: [chemistry]` and RDKit is not installed
- **THEN** every command fails with `the pack 'chemistry' needs rdkit: pip install 'veriphy[chemistry]'`
