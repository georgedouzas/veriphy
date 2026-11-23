---
name: economics
description: Check economics claims with Veriphy's economics pack: statistics of a paper's tables recomputed from its data with pandas. Follows the check-economics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the economics pack checks.
---

# Check economics claims

Check the statistics a paper's tables report, such as a mean or a growth rate, by recomputing them from the published
data with pandas.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [economics]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[economics]'` and stop.

## The workflow

The `check-economics` workflow runs `record-claims`, `recompute`. Work on one claim at a time, named by a short label
such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-economics <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-economics <claim>`, with the inputs below as options, runs the remaining steps and
   records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `recompute`

Recompute a statistic of a table's column (mean, median, sum, growth, cagr) and compare it with the claim.

```
veriphy layers step recompute <data> <column> <statistic> --claim <claim>
```

- `<data>` (required): the published data
- `<column>` (required): the column
- `<statistic>` (required): mean, median, sum, growth (first row to last, as a fraction) or cagr
- `--claimed` (optional): the value the claim reports
- `--periods` (optional): the number of periods for cagr (default: the rows less one)

It grants `recomputed` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
