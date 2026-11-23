---
name: chemistry
description: Check chemistry claims with Veriphy's chemistry pack: molecules and reactions, checked with RDKit. Follows the check-chemistry workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the chemistry pack checks.
---

# Check chemistry claims

Check claims about molecules and reactions with RDKit: a molecule's formula and mass from its SMILES, and whether a
reaction balances.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [chemistry]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[chemistry]'` and stop.

## The workflow

The `check-chemistry` workflow runs `record-claims`, `check-molecule`. Work on one claim at a time, named by a short
label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-chemistry <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-chemistry <claim>`, with the inputs below as options, runs the remaining steps and
   records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-molecule`

Check a molecule's formula and molar mass, given as SMILES.

```
veriphy layers step check-molecule <smiles> --claim <claim>
```

- `<smiles>` (required): the molecule, as SMILES: "CCO"
- `--formula` (optional): the claimed formula, in Hill order: C2H6O
- `--mass` (optional): the claimed molar mass in g/mol, as reported: 46.07

It grants `structure-checked` when it accepts.

### `check-reaction`

Check that a reaction balances, element by element.

```
veriphy layers step check-reaction <reaction> --claim <claim>
```

- `<reaction>` (required): the reaction: "2 [H][H] + O=O >> 2 O"

It grants `structure-checked` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
