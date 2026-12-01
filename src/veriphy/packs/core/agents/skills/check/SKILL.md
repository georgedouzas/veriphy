---
name: check
description: Check the claims of a paper, a chapter or a report with Veriphy, in any field its workspace selects a pack for. For each claim, follow the pack's check workflow and its skill, record what you write, let Veriphy run and record the checks, and report each claim's level with its trust class. Use when asked to check, verify, reproduce or audit the claims of a source, and no more specific Veriphy skill fits.
---

Veriphy checks claims with the packs a workspace selects in `veriphy.yaml`. You write down the claims. Veriphy runs
the checks, records them, and says how far each claim is verified.

## Workspace

Run these once per session:

- `veriphy pack list` names the workspace's packs, each with what it checks. If the source's field has no pack in
  the list, add it to `packs:` in `veriphy.yaml`, and run `veriphy config check`. If the check names a missing
  module, ask the user to run the `pip install` command it prints, and stop.
- `veriphy layers workflow list` names the workflows. Each pack has one called `check-<pack>`.
- Each pack has a skill named after it, such as `statistics`, which says how to check its claims. Use the skill of the
  pack whose claims you check, such as `/veriphy:statistics`. Outside Claude Code, `veriphy layers agents show
  <pack>` prints it.

## Method

### 2. Check each claim

Give each claim a short label, such as `eq-3` or `table-2-mean`. Then, for each claim:

1. `veriphy layers workflow next check-<pack> <label>` names the next step and prints the command to type.
2. When the next step is an agent step, such as `record-claims`, write what it asks for in a file: the claim in the
   source's words, where the source states it, and the inputs the pack's skill asks for. Record it with
   `veriphy layers step record-claims <file> --claim <label> --by <your name>`.
3. `veriphy layers workflow run check-<pack> <label> --<input> <value> …` runs every step that needs no agent, with the
   inputs the pack's skill names, and stops at the next agent step or at the end.
4. Repeat until `workflow next` says `done` or `stopped`.

The records decide the next step. You can stop at any point and resume later, and never need to run a step twice.

### 3. Report

`veriphy layers claims list` prints each claim with its level and its trust class. If the workspace selects the
`ontology` pack, also run `veriphy layers step reason` and `veriphy layers claims levels`. These show what each claim
rests on, and the clashes between them.

For each claim, report the level with its class, as `robust (reproduction)`, the values the step compared, and the
record's path.


## Layer 3: the workflow

```text
veriphy layers workflow list
veriphy layers workflow next check-<pack> <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-<pack> <claim> --<input> <value> …
```

## Layer 1: the steps

The pack's skill names its steps and their inputs. `veriphy layers step list` lists every step of the workspace, with
its pack.

## Layer 0: the primitives

`veriphy layers primitive list` names the primitives of the workspace, each with its trust class and its pack.

## Layer 2: the claims

`veriphy layers claims list` gives each claim's level and trust class. With the `ontology` pack, `veriphy layers claims
levels` and `clashes` show how the claims rest on each other.

## Rules

- Never change a claim, a number or an input to make a check agree. A check that differs is a finding: report both
  values.
- Never call a claim proved or true unless its level is of the `kernel` class.
- Never edit `.veriphy/runs/`. Veriphy writes the records.
