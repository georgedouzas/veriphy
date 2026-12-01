---
name: chemistry
description: Check chemistry claims with Veriphy's chemistry pack: molecules and reactions, checked with RDKit. Follows the check-chemistry workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the chemistry pack checks.
---

# Check chemistry claims

Check claims about molecules and reactions with RDKit: a molecule's formula and mass from its SMILES, and whether a
reaction balances. This skill works at layer 4: it drives the `check-chemistry` workflow of layer 3, which runs the
steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `chemistry`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[chemistry]'` and stop.

```yaml
version: 1
packs: [chemistry]
```

## Method

### Finding the claims

A chemistry claim this pack checks is a molecule's formula or molar mass, or a balanced reaction. Look in the text, in
tables of compounds, and in reaction schemes.

### Turning a claim into inputs

- Give a molecule as SMILES. Use the SMILES the source prints. When it prints only a name or a drawing, ask the user
  for the SMILES rather than guess it: a wrong SMILES checks a different molecule.
- Give the formula in Hill order, carbon first, then hydrogen, then the rest alphabetically: `C9H8O4`.
- Give the molar mass in g/mol with the digits the source reports. The tolerance follows those digits.
- Give a reaction in SMILES, reactants and products separated by `>>`, with each coefficient before its molecule:
  `"2 [H][H] + O=O >> 2 O"`.

### A worked example

The examples' `claims.md` says aspirin, `CC(=O)Oc1ccccc1C(=O)O`, has the formula C9H8O4 and a molar mass of 180.2:

```text
veriphy layers step record-claims claims.md --claim aspirin --by <your name>
veriphy layers workflow run check-chemistry aspirin --smiles "CC(=O)Oc1ccccc1C(=O)O" --formula C9H8O4 --mass 180.2
```

`check-molecule` accepts it. Check a reaction with the step directly:
`veriphy layers step check-reaction "2 [H][H] + O=O >> 2 O" --claim water`.

### Reading the result

- `accepted`: RDKit computes the same formula and mass from the SMILES.
- `refused`: the step names what differs. A refused reaction names the element that doesn't balance and both counts.
- A SMILES RDKit can't read is refused with RDKit's message: check the SMILES before anything else.

## Layer 3: the workflow

The `check-chemistry` workflow runs `record-claims`, `check-molecule`. Work on one claim at a time, named by a short
label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-chemistry <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-chemistry <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-molecule`

Check a molecule's formula and molar mass, given as SMILES.

```text
veriphy layers step check-molecule <smiles>
```

- `<smiles>` (required): the molecule, as SMILES: "CCO"
- `--formula` (optional): the claimed formula, in Hill order: C2H6O
- `--mass` (optional): the claimed molar mass in g/mol, as reported: 46.07

It grants `structure-checked` when it agrees with the claim.

### `check-reaction`

Check that a reaction balances, element by element.

```text
veriphy layers step check-reaction <reaction>
```

- `<reaction>` (required): the reaction: "2 [H][H] + O=O >> 2 O"

It grants `structure-checked` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-molecule` | `mol.check` |
| `check-reaction` | `reaction.balance` |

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
