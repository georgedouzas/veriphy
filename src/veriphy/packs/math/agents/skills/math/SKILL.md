---
name: math
description: Check mathematical claims with Veriphy's math pack: mathematics in Lean, with SageMath to sample statements and to find proofs. Follows the check-math workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the math pack checks.
---

# Check mathematical claims

Check a mathematical claim in Lean. Write the claim as a Lean statement, sample it with Sage to catch a statement that
does not say what was meant, then prove it and let Lean's kernel check the proof. The `prove` playbook says how to write
proofs, and the `certify` playbook how Sage finds certificates that Lean checks.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [math]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[math]'` and stop.

## The workflow

The `check-math` workflow runs `record-statement`, `sample` (stopping at a counterexample), `check` (back to the
statement after a refusal, 3 attempts), `record-proof`, and `check` (back to the proof, 5 attempts). Work on one claim
at a time, named by the Lean declaration that states it:

1. `veriphy layers workflow next check-math <file>` names the next step and the command to type, for the Lean file
   that states the claim.
2. Write the statement in the file, and record it with `veriphy layers step record-statement <file> --by <your name>`.
3. `veriphy layers workflow run check-math <file> --declaration <name>` samples it and has Lean check it.
4. Write the proof, following the `prove` playbook, and record it with
   `veriphy layers step record-proof <file> --by <your name>`. `workflow run` has Lean check it again.

The level of each declaration comes from its proof term, not from a step: `veriphy layers step levels <module>`
records it, and `lean-proof` and `certificate` are of the `kernel` class.

## Steps

### `check`

Have Lean check a file, and record each declaration's axioms.

```
veriphy layers step check <file> --claim <claim>
```

- `<file>` (required): the Lean file

It reports evidence and grants no level.

### `levels`

The level of each declaration of a module, as #veriphy levels gives it.

```
veriphy layers step levels <module> --claim <claim>
```

- `<module>` (required): the module, as MyProject.Basic
- `--prefix` (optional): a name prefix (default: the module)

It reports evidence and grants no level.

### `sample`

Sample a statement at random values that satisfy its hypotheses, to test that it says what was meant.

```
veriphy layers step sample <file> <declaration> --claim <claim>
```

- `<file>` (required): the Lean file that states the declaration
- `<declaration>` (required): the claim
- `--values` (optional): how many values must agree
- `--points` (optional): values to evaluate at, as JSON: [{"x": "pi"}]
- `--informal` (optional): the agent's reading of the statement, kept in the record
- `--seed` (optional): the seed of the random draws

It reports evidence and grants no level.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
