## MODIFIED Requirements

### Requirement: Next step from records
`veriphy layers workflow next <workflow> <target>` SHALL compute the next step from the records that name the target,
read in time order, give the same answer for the same records, and print it with the exact command to type. A target
is a file of the workspace, each step's first input, or otherwise a claim's name, which every step takes as `--claim`.
A record names the target when one of its inputs is the target. `veriphy layers workflow list` SHALL list the
workspace's workflows with their steps.

#### Scenario: An agent step next
- **WHEN** no record names `Claim.lean` in `check-math`
- **THEN** `next` names `record-statement` as an agent step, and prints
  `veriphy layers step record-statement Claim.lean --by <your name>`

#### Scenario: An agent step next for a claim
- **WHEN** no record names the claim `trust-education` in `check-statistics`
- **THEN** `next` prints `veriphy layers step record-claims <file> --claim trust-education --by <your name>`

#### Scenario: After a counterexample
- **WHEN** the latest `sample` record of the target is a counterexample in `check-math`
- **THEN** `next` says the workflow stopped, naming the status `counterexample`

#### Scenario: Attempts exhausted
- **WHEN** `check` has been refused as many times as its `attempts` limit
- **THEN** `next` moves to the entry the workflow gives as `exhausted`, `stop` by default

#### Scenario: Listing
- **WHEN** `veriphy layers workflow list` runs in a workspace that lists `packs: [math, ontology]`
- **THEN** it lists `check-math`, `check-ontology` and `verify-paper`, each with its steps in order

#### Scenario: Back to an earlier entry
- **WHEN** `check` is refused and its transition goes back to `record-statement`
- **THEN** `next` answers `record-statement` until a newer `record-statement` record exists

### Requirement: Run until the agent
`veriphy layers workflow run <workflow> <target>` SHALL run every step that is not an agent step in order until the
next step is an agent step or the workflow stops, print each step's result as the step command does, and end with what
the agent must provide. It SHALL take each step's inputs as options, by the input's name or its flag, repeated for a
repeatable input. For a claim target, it SHALL give every step the claim as `--claim`.

#### Scenario: Waiting for a proof
- **WHEN** `check-math` reaches `record-proof` for a target with no proof recorded
- **THEN** `run` stops and prints `veriphy layers step record-proof <file> --by <your name>`

#### Scenario: Inputs as options
- **WHEN** `veriphy layers workflow run check-statistics trust-education --script analysis.py --data survey.csv
  --variation "a" --variation "b"` reaches `robustness`
- **THEN** the step receives the script, the data, both variations and the claim `trust-education`

### Requirement: Default workflows and skills
Every shipped pack SHALL define a workflow named `check-<pack>`. The `math` pack's is `check-math`, and the `ontology`
pack also defines `verify-paper`. The skills SHALL use `next` and `run` to sequence their work, and their playbooks
SHALL describe the agent steps.

#### Scenario: The prove skill
- **WHEN** the `prove` skill works on a claim
- **THEN** it takes the step `next` names, and its report cites the records

### Requirement: A workflow's target names every step's record

`workflow run` SHALL refuse to continue when a step it ran wrote a record whose inputs don't name the target. It SHALL
say that a file target must be each step's first input, name that input, and suggest the claim's name instead.

#### Scenario: The target is not the script

- **WHEN** `workflow run check-statistics claims.ttl --script analysis.py --data survey.csv` runs `reproduce`, and
  `claims.ttl` is a file of the workspace
- **THEN** it stops with exit status 1, saying that a file target must be each step's first input, here its `script`

## ADDED Requirements

### Requirement: Every step takes a claim
Every step SHALL take `--claim`, unless it declares a claim input of its own. The claim SHALL enter the record's inputs
and its digest, so `claims list` and workflows on the claim find the record.

#### Scenario: A Python step
- **WHEN** `veriphy layers step validate --claim trust-education` runs in a workspace that lists `ontology`
- **THEN** the record's inputs hold `claim: trust-education`
