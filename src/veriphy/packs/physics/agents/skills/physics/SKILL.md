---
name: physics
description: Check physics claims with Veriphy's physics pack: the dimensions of a formula with pint, and physical constants against CODATA with SciPy. Follows the check-physics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the physics pack checks.
---

# Check physics claims

Check a formula's dimensions with pint, and a physical constant against its CODATA value as SciPy ships it.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [physics]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[physics]'` and stop.

## The workflow

The `check-physics` workflow runs `record-claims`, `check-units`. Work on one claim at a time, named by a short label
such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-physics <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-physics <claim>`, with the inputs below as options, runs the remaining steps and
   records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-constant`

Compare a constant's value, as a source uses it, with CODATA.

```
veriphy layers step check-constant <name> --claim <claim>
```

- `<name>` (required): the CODATA name: "Newtonian constant of gravitation"
- `--claimed` (optional): the value the source uses

It reports evidence and grants no level.

### `check-units`

Check that both sides of a formula have the same dimensions, with each symbol's unit.

```
veriphy layers step check-units <formula> --unit <units> --claim <claim>
```

- `<formula>` (required): the formula, in Python syntax: "E = m * c**2"
- `--unit` (required): a symbol and its unit, in pint notation: "c=m/s"; repeat for each

It grants `dimensionally-consistent` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
