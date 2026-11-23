---
name: group-theory
description: Check group theory claims with Veriphy's group-theory pack: a finite group's order, structure and properties, with GAP. Follows the check-group-theory workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the group-theory pack checks.
---

# Check group theory claims

Check claims about finite groups with GAP: a group's order, its structure, its identifier in the small groups library,
and properties such as abelian or simple.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [group-theory]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[group-theory]'` and stop.

## The workflow

The `check-group-theory` workflow runs `record-claims`, `check-group`. Work on one claim at a time, named by a short
label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-group-theory <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-group-theory <claim>`, with the inputs below as options, runs the remaining steps
   and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-group`

Check a finite group's order, structure or properties with GAP.

```
veriphy layers step check-group <group> <property> <claimed> --claim <claim>
```

- `<group>` (required): a GAP constructor: 'SmallGroup(12, 3)', 'DihedralGroup(8)', 'SymmetricGroup(5)'
- `<property>` (required): order, structure, id, abelian, nilpotent, solvable, simple, exponent, center-order or classes
- `<claimed>` (required): the value, as GAP prints it: 'A4', 'true', '[ 12, 3 ]'

It grants `oracle-test` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
