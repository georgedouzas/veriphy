---
name: group-theory
description: Check group theory claims with Veriphy's group-theory pack: a finite group's order, structure and properties, with GAP. Follows the check-group-theory workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the group-theory pack checks.
---

# Check group theory claims

Check claims about finite groups with GAP: a group's order, its structure, its identifier in the small groups library,
and properties such as abelian or simple. This skill works at layer 4: it drives the `check-group-theory` workflow of
layer 3, which runs the steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `group-theory`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[group-theory]'` and stop.

```yaml
version: 1
packs: [group-theory]
```

## Method

### Finding the claims

A group-theory claim this pack checks is a property of a finite group: its order, its structure, its identifier in
the small groups library, or whether it is abelian, nilpotent, solvable or simple. Look for named groups and the
properties stated of them.

### Turning a claim into inputs

- Give the group as GAP constructs it, such as `"SmallGroup(12, 3)"` or `"DihedralGroup(8)"`. GAP's `DihedralGroup(n)`
  has order n.
- Give the property and the claimed value: `structure A4`, `order 12`, `abelian true`.

### A worked example

The examples' `claims.md` says the small group of order 12 with identifier 3 is A4:

```text
veriphy layers step record-claims claims.md --claim a4 --by <your name>
veriphy layers workflow run check-group-theory a4 --group "SmallGroup(12, 3)" --property structure --claimed A4
```

`check-group` accepts it.

### Reading the result

- `accepted`: GAP computes the claimed value.
- `refused`: the step says what GAP found, such as "it is not abelian". Check the group's naming convention first: some
  texts write D4 for GAP's `DihedralGroup(8)`.

## Layer 3: the workflow

The `check-group-theory` workflow runs `record-claims`, `check-group`. Work on one claim at a time, named by a short
label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-group-theory <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-group-theory <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-group`

Check a finite group's order, structure or properties with GAP.

```text
veriphy layers step check-group <group> <property> <claimed>
```

- `<group>` (required): a GAP constructor: 'SmallGroup(12, 3)', 'DihedralGroup(8)', 'SymmetricGroup(5)'
- `<property>` (required): order, structure, id, abelian, nilpotent, solvable, simple, exponent, center-order or classes
- `<claimed>` (required): the value, as GAP prints it: 'A4', 'true', '[ 12, 3 ]'

It grants `oracle-test` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-group` | `gap.group` |

## Layer 2: the claims

`veriphy layers claims list` prints each claim the records name, with its highest level and that level's trust class.
Report from it, not from memory. If the workspace also selects the `ontology` pack, `veriphy layers claims levels` shows
how far each claim is verified once the claims it rests on count, and `veriphy layers claims clashes` the claims resting
on conventions that exclude each other.

For each claim, report:

- the claim and where the source states it;
- each step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the
  claim says;
- the level with its trust class, as `claims list` prints it;
- the records' paths, from the steps' output.

## Rules

- Never change a claim, a number or an input to make a check agree. A check that differs is a finding: report both
  values.
- Never call a claim true or proved unless its level is of the `kernel` class.
- Never write in `.veriphy/runs/`: the steps write the records.
