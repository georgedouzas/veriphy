---
name: economics
description: Check economics claims with Veriphy's economics pack: statistics of a paper's tables recomputed from its data with pandas. Follows the check-economics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the economics pack checks.
---

# Check economics claims

Check the statistics a paper's tables report, such as a mean or a growth rate, by recomputing them from the published
data with pandas. This skill works at layer 4: it drives the `check-economics` workflow of layer 3, which runs the steps
of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `economics`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[economics]'` and stop.

```yaml
version: 1
packs: [economics]
```

## Method

### Finding the claims

An economics claim this pack checks is a statistic of a published table: a mean, a median, a sum, a growth rate, or a
compound annual growth rate. Look in the text that describes the tables, and find the table's data.

### Turning a claim into inputs

- Give the data as CSV, the column, and the statistic: `mean`, `median`, `sum`, `growth` (first row to last, as a
  fraction) or `cagr`.
- Give a percentage as a fraction: 1.6% becomes `0.016`, keeping the source's digits.
- For a compound growth rate over a period other than the rows less one, give `--periods`.
- Note whether the source's money is in nominal or real prices: they are conventions of one aspect.

### A worked example

The examples' `claims.md` says real GDP grew by 1.6% a year from 2015 to 2024:

```text
veriphy layers step record-claims claims.md --claim gdp-growth --by <your name>
veriphy layers workflow run check-economics gdp-growth --data gdp.csv --column real_gdp --statistic cagr --claimed 0.016
```

`recompute` agrees: the compound annual growth rate is 0.01596.

### Reading the result

- `agrees`: the table gives the reported statistic, to its digits.
- `differs`: check the column (nominal or real) and the period before calling it an error.

## Layer 3: the workflow

The `check-economics` workflow runs `record-claims`, `recompute`. Work on one claim at a time, named by a short label
such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-economics <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-economics <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `recompute`

Recompute a statistic of a table's column (mean, median, sum, growth, cagr) and compare it with the claim.

```text
veriphy layers step recompute <data> <column> <statistic>
```

- `<data>` (required): the published data
- `<column>` (required): the column
- `<statistic>` (required): mean, median, sum, growth (first row to last, as a fraction) or cagr
- `--claimed` (optional): the value the claim reports
- `--periods` (optional): the number of periods for cagr (default: the rows less one)

It grants `recomputed` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `recompute` | `table.statistic` |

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
