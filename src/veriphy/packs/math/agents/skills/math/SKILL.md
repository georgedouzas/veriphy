---
name: math
description: Check mathematical claims with Veriphy's math pack: mathematics in Lean, with SageMath to sample statements and to find proofs. Follows the check-math workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the math pack checks.
---

# Check mathematical claims

Check a mathematical claim in Lean. Write the claim as a Lean statement, sample it with Sage to catch a statement that
does not say what was meant, then prove it and let Lean's kernel check the proof. The `prove` playbook says how to write
proofs, and the `certify` playbook how Sage finds certificates that Lean checks. This skill works at layer 4: it drives
the `check-math` workflow of layer 3, which runs the steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `math`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[math]'` and stop.

```yaml
version: 1
packs: [math]
```

## Method

### Finding the claims

A mathematical claim is a statement: a lemma, a theorem, an identity, a bound. Each becomes a Lean declaration in a
file of the workspace's Lean project.

### Turning a claim into a Lean statement

- State it in Lean with Mathlib's definitions. Never invent a definition: when one is missing, tell the user and stop.
- Translate your statement back into words and compare it with the source's. Lean can't tell whether a statement says
  what was meant, but sampling can: the workflow's `sample` step evaluates it at values meeting its hypotheses.
- Then prove it with the `/veriphy:prove` skill, which builds certificates with `/veriphy:certify`.

### A worked example

The examples' `Claim.lean` states a lemma and a misreading of it:

```text
veriphy layers step record-statement Claim.lean --by <your name>
veriphy layers workflow run check-math Claim.lean --declaration wrong
```

`sample` finds a counterexample to `wrong`, at x = 1, so the workflow stops before any proof is attempted: the
statement, not the proof, is wrong.

### Reading the result

- A counterexample: fix the statement before anything else.
- `accepted` from `check`: Lean checked the file. The level of each declaration comes from its proof term, which
  `veriphy layers step levels <module>` records: `lean-proof` and `certificate` are of the `kernel` class.

## Layer 3: the workflow

The `check-math` workflow runs `record-statement`, `sample`, `check`, `record-proof`. Work on one Lean file at a time,
the file that states the claim:

```text
veriphy layers workflow next check-math <file>
veriphy layers step record-statement <file> --by <your name>
veriphy layers workflow run check-math <file> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-statement`, an agent step, write the
Lean statement in the file and record it with `record-statement`. Then `workflow run` runs every step that needs no
agent, with the inputs of layer 1 below as options, and stops at the next agent step or at the end. The same records
always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `sample`

Sample a statement at random values that satisfy its hypotheses, to test that it says what was meant.

```text
veriphy layers step sample <file> <declaration>
```

- `<file>` (required): the Lean file that states the declaration
- `<declaration>` (required): the claim
- `--values` (optional): how many values must agree
- `--points` (optional): values to evaluate at, as JSON: [{"x": "pi"}]
- `--informal` (optional): the agent's reading of the statement, kept in the record
- `--seed` (optional): the seed of the random draws

It reports evidence, and grants no level.

### `check`

Have Lean check a file, and record each declaration's axioms.

```text
veriphy layers step check <file>
```

- `<file>` (required): the Lean file

It reports evidence, and grants no level.

### `levels`

The level of each declaration of a module, as #veriphy levels gives it.

```text
veriphy layers step levels <module>
```

- `<module>` (required): the module, as MyProject.Basic
- `--prefix` (optional): a name prefix (default: the module)

It reports evidence, and grants no level.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `sample` | `sample` |
| `check` | `lean.check` |
| `levels` | `lean.levels` |

## Layer 2: the claims

`veriphy layers claims list` prints each claim the records name, with its highest level and that level's trust class.
Report from it, not from memory. If the workspace also selects the `ontology` pack, `veriphy layers claims levels` shows
how far each claim is verified once the claims it rests on count, and `veriphy layers claims clashes` the claims resting
on conventions that exclude each other.

For each claim, report:

- the claim and where the source states it,
- each step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the
  claim says,
- the level with its trust class, as `claims list` prints it,
- the records' paths, from the steps' output.

## Rules

- Never change a claim, a number or an input to make a check agree. A check that differs is a finding: report both
  values.
- Never call a claim true or proved unless its level is of the `kernel` class.
- Never write in `.veriphy/runs/`: the steps write the records.
