# Veriphy

Veriphy is a framework for verifying claims: a theorem, a computed value, an estimate from a regression, the units of a formula,
how a paper's conclusions rest on each other. It runs each check with the tool that can decide it, such as Lean's kernel,
SageMath, or the authors' own analysis script. It records every check, and it says how far each claim is verified, by what kind of
evidence.

## Layers

Veriphy is built in five layers. Each layer uses only the layers below it, and each has its own command group. The examples
check two claims of a note on series with [SageMath](https://www.sagemath.org): the sum of 1/k² over k ≥ 1 is 1.645, and the
sum of 1/k³ is 1.21. The second is wrong: the sum is 1.20206. The [workspace](docs/examples/sums) is a directory:

```text
sums/
├── veriphy.yaml          the workspace file
├── claims.md             the note's claims, as an agent extracted them
└── packs/sums/
    ├── pack.yaml         a pack of the project's own: what it checks and the level it grants
    └── sums.py           its check: SageMath evaluates an expression
```

`veriphy.yaml` selects the pack by its path:

```yaml
version: 1
packs: [./packs/sums]
```

`claims.md` holds the claims:

```markdown
# Claims of a note on series

- `basel`: "The sum of 1/k² over k ≥ 1 is 1.645." (Section 1)
- `apery`: "The sum of 1/k³ over k ≥ 1 is 1.21." (Section 2)
```

The pack declares a level, a primitive, a step and a workflow, one for each layer below the agents:

```yaml
version: 1
name: sums
description: sums and series evaluated exactly with SageMath
requires: [core]

levels:
  evaluated: {trust: oracle, above: none, description: SageMath evaluated the expression exactly, and its value agrees with the claim.}

primitives:
  sage.evaluate:
    function: sums:evaluate
    trust: oracle
    input:
      type: object
      required: [expression]
      properties:
        expression: {type: string}
    output: {type: object, required: [status]}

steps:
  evaluate:
    kind: check
    primitive: sage.evaluate
    grants: evaluated
    compare: {field: value, against: claimed, tolerance: reported}
    help: evaluate an expression with SageMath, and compare its value with the claim
    inputs:
      expression: {help: 'the expression, in Sage, with k, n and x as variables'}
      claimed: {type: number, optional: true, record: true, help: the value the claim reports}
      claim: {optional: true, record: true, help: 'the claim, so its level follows the record'}

workflows:
  check-sums: [record-claims, evaluate]
```

The primitive is a Python function in `sums.py`:

```python
"""Evaluate an expression exactly with SageMath."""

from sage.all import sage_eval


def evaluate(inputs: dict[str, object]) -> dict[str, object]:
    """Return an expression's exact value and its decimal value.

    Args:
        inputs: `expression`, in Sage, with k, n and x as variables.

    Returns:
        The decimal value, and the exact one as Sage prints it.
    """
    exact = sage_eval(str(inputs['expression']), cmds="k, n, x = var('k n x')")
    return {'status': 'reported', 'value': float(exact.n()), 'exact': str(exact)}
```

### Primitives

One operation, such as Lean checking a file or SageMath evaluating a sum. The same input gives the same output, and nothing
is recorded. The workspace has one:

```console
$ veriphy layers primitive list
sage.evaluate  oracle  sums  available
```

The columns are the primitive, its trust class, its pack, and whether its tools are installed. Save the input as
`basel.json`:

```json
{"expression": "sum(1/k^2, k, 1, oo)"}
```

```console
$ veriphy layers primitive run sage.evaluate --input basel.json
{
  "exact": "1/6*pi^2",
  "status": "reported",
  "tools": [
    {
      "name": "veriphy",
      "pin": "version",
      "version": "0.9.0"
    }
  ],
  "value": 1.6449340668482262
}
```

SageMath finds the sum exactly, π²/6, and its value. The primitive only reports it: comparing it with a claim is a step's job.

### Steps

A step runs a primitive on declared inputs, compares the result with the claim, grants a *level* when they agree, and writes
a *record*. A record is named by its inputs' digest, so the same inputs replay it.

```console
$ veriphy layers step list
evaluate          check  sums  evaluate an expression with SageMath, and compare its value with the claim
record-claims     agent  core  record the file holding the claims an agent extracted from a source, with their author
record-statement  agent  core  record the file holding the formal statement an agent wrote, with its author
$ veriphy layers step evaluate "sum(1/k^2, k, 1, oo)" --claimed 1.645 --claim basel
evaluate sum(1/k^2, k, 1, oo): agrees
  found 1.64493, the claim says 1.645 (tolerance 0.0005)
  level: evaluated (oracle)
  record: .veriphy/runs/evaluate/284ce85961a19ee0d82e5dd8d981f2d35491f72610b6b670841920bcfda2db4c.json
$ veriphy layers step evaluate "sum(1/k^3, k, 1, oo)" --claimed 1.21 --claim apery
evaluate sum(1/k^3, k, 1, oo): differs from the claim
  found 1.20206, the claim says 1.21 (tolerance 0.005)
  record: .veriphy/runs/evaluate/0c1ae2e7b76c6df723262e57e2c21dca8e9cb23c70ca33c4aaab3dcf48b1586a.json
$ veriphy layers step records
evaluate  differs  0c1ae2e7b76c6df723262e57e2c21dca8e9cb23c70ca33c4aaab3dcf48b1586a
evaluate  agrees   284ce85961a19ee0d82e5dd8d981f2d35491f72610b6b670841920bcfda2db4c
```

1.64493 rounds to the 1.645 the note reports, so the step grants `evaluated`. 1.20206 does not round to 1.21, so the step
records the difference and grants nothing.

### Claims

The records, read by claim. A claim's level is the highest its records grant, and every level carries a *trust class*:
`kernel` (a proof Lean checked), `checker`, `reproduction` or `oracle`. With the claim graph, a claim is only as verified as
the claims it rests on.

```console
$ veriphy layers claims list
apery  none                1
basel  evaluated (oracle)  1
```

The columns are the claim, its level with its trust class, and the number of records that name it.

### Workflows

The order of the steps for one claim, with what each result leads to. The records decide the next step, so work can stop and
resume, and two agents take the same path.

```console
$ veriphy layers workflow list
check-sums  record-claims, evaluate
$ veriphy layers workflow next check-sums basel
check-sums on basel: next is record-claims, an agent step: record the file holding the claims an agent extracted from a source, with their author
  write the file, then record it:
  veriphy layers step record-claims <file> --claim basel --by <your name>
$ veriphy layers step record-claims claims.md --claim basel --by alice
record-claims claims.md: recorded
  written by alice
  record: .veriphy/runs/record-claims/83ef509e36c5d9090b7e03ffa839c5848bbd4b6090ced35afab265e574aa236c.json
$ veriphy layers workflow run check-sums basel --expression "sum(1/k^2, k, 1, oo)" --claimed 1.645
evaluate sum(1/k^2, k, 1, oo): agrees
  found 1.64493, the claim says 1.645 (tolerance 0.0005)
  level: evaluated (oracle)
  record: .veriphy/runs/evaluate/284ce85961a19ee0d82e5dd8d981f2d35491f72610b6b670841920bcfda2db4c.json, replayed: its inputs did not change
check-sums on basel: done
```

`record-claims` is an agent's step, so the workflow waits for it. `evaluate` replays its record, since its inputs did not
change, and the workflow is done.

### Agents

Skills that do a whole job: check a source's claims, prove a statement, reproduce an analysis. They ask the workflow for the
next step, write what the agent steps ask for, and let the workflow run the rest. An agent never writes records or levels: the
steps do.

```console
$ veriphy layers agents list
core  skills/check/SKILL.md
```

Every workspace has `core`'s `check` skill. In Claude Code it is the command `/veriphy:check`, which checks a source's claims
with whatever packs the project selects. A shipped pack adds its own, such as `/veriphy:prove` from `math`, which proves a
statement in Lean.

## Packs

The layers know nothing of any field. A *pack* adds a field's content to every layer:

| Layer | A pack adds |
|---|---|
| Primitives | its operations and the tools they run, such as RDKit or Lean |
| Steps | its checks, each becoming a `veriphy layers step <name>` command, and the levels they grant |
| Claims | its conventions, the choices its claims assume, and commands such as the claim graph's |
| Workflows | a workflow named `check-<pack>`, and any others |
| Agents | a skill named after the pack, and any others |

### Selecting packs

Each shipped pack installs with an extra of the same name. No pack is selected by default, so a new workspace has only
`core`. `pack available` lists the shipped packs, with `installed` or the command that installs each, and `pack add` selects
one in `veriphy.yaml`, creating the file:

```console
$ veriphy pack available
ontology            cross-domain  installed
math                domain        installed
number-theory       domain        installed
group-theory        domain        installed
graph-theory        domain        installed
statistics          domain        installed
epidemiology        domain        installed
social-science      domain        installed
economics           domain        installed
econometrics        domain        installed
physics             domain        installed
particle-physics    domain        installed
general-relativity  domain        installed
life-sciences       domain        installed
genomics            domain        installed
chemistry           domain        installed
$ veriphy pack add ontology
core      the framework every workspace has: the level none, and the steps that record what agents write
sums      sums and series evaluated exactly with SageMath
ontology  a source's claims as a graph, with what each rests on, the conventions it assumes, and reasoning checked by oo-horn
$ veriphy pack remove ontology
core  the framework every workspace has: the level none, and the steps that record what agents write
sums  sums and series evaluated exactly with SageMath
```

`pack add` and `pack remove` print the packs selected after the change, and `pack list` prints them at any time.

### Cross-domain packs

A method any field can use. The `ontology` pack adds the claim graph: what each claim rests on, the conventions it assumes,
and clashes, reasoned over with every derivation checked by `oo-horn`. A claim's effective level is then the lowest among
everything it rests on.

### Domain packs

A field, or a subfield nested in it: `math` (`number-theory`, `group-theory`, `graph-theory`), `statistics` (`epidemiology`),
`social-science`, `economics` (`econometrics`), `physics` (`particle-physics`, `general-relativity`), `life-sciences`
(`genomics`), `chemistry`. Each checks claims with its field's standard libraries: Lean and SageMath for mathematics, pandas,
SciPy and statsmodels for statistics, pint for units, Biopython for sequences, RDKit for molecules. A subfield brings its
field, as in a new workspace:

```console
$ veriphy pack add number-theory
core           the framework every workspace has: the level none, and the steps that record what agents write
math           mathematics in Lean, with SageMath to sample statements and to find proofs
number-theory  factorizations with proven primality, and certified class numbers, with PARI
```

`veriphy.yaml` names only the subfield:

```yaml
version: 1
packs: [number-theory]
```

## Install

```sh
pip install 'veriphy[math]'   # the extra of each pack you need, such as statistics, physics or ontology
```

Mathematics also needs Lean: see [installation](https://georgedouzas.github.io/veriphy/overview/install/). The Claude Code
plugin adds the skills:

```sh
claude plugin marketplace add https://github.com/georgedouzas/veriphy
claude plugin install veriphy@veriphy
```

## Learn more

- [Getting started](https://georgedouzas.github.io/veriphy/overview/getting_started/): a ten-minute tour
- [Tutorial](https://georgedouzas.github.io/veriphy/overview/tutorial/): every command, layer by layer, on one study
- [User guide](https://georgedouzas.github.io/veriphy/overview/user_guide/): each layer in depth, and packs
- [Agents and skills](https://georgedouzas.github.io/veriphy/overview/skills/): checking claims with Claude Code
- [Packs](https://georgedouzas.github.io/veriphy/packs/): each pack's checks, and how to write your own
- [Commands](https://georgedouzas.github.io/veriphy/overview/commands/): every command and option
