---
name: statistics
description: Check statistics claims with Veriphy's statistics pack: an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels. Follows the check-statistics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the statistics pack checks.
---

# Check statistics claims

Check the numbers an empirical paper reports. Rerun the authors' own script on their data, test the estimate under
variations declared in advance, and check that reported p-values and means are consistent with their statistics.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [statistics]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[statistics]'` and stop.

## The workflow

The `check-statistics` workflow runs `record-claims`, `reproduce`, `robustness`. Work on one claim at a time, named by a
short label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-statistics <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-statistics <claim>`, with the inputs below as options, runs the remaining steps
   and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-mean`

The GRIM test: is a mean reported for integer data possible for its sample size?.

```
veriphy layers step check-mean <mean> <n> --claim <claim>
```

- `<mean>` (required): the mean, as reported: 5.19
- `<n>` (required): the sample size
- `--items` (optional): the number of integer items averaged per respondent

It reports evidence and grants no level.

### `check-p-value`

Recompute a reported p-value from its test statistic, as statcheck does: t, F, chi2, z or r.

```
veriphy layers step check-p-value <test> <statistic> <claimed> --claim <claim>
```

- `<test>` (required): t, F, chi2, z or r
- `<statistic>` (required): the statistic, as reported: 2.20
- `<claimed>` (required): the p-value, as reported: .036 or <.001
- `--df` (optional): the degrees of freedom: 28, or 1,30 for F
- `--tails` (optional): 1 for a one-sided test

It reports evidence and grants no level.

### `reproduce`

Run the authors' script on their data, and compare the estimate with the one the claim reports.

```
veriphy layers step reproduce <script> <data> --claim <claim>
```

- `<script>` (required): the analysis script, defining run(data, inputs)
- `<data>` (required): the data
- `--sha256` (optional): the data's SHA-256, as the claim names it: other data is refused
- `--claimed` (optional): the estimate the claim reports
- `--seed` (optional): the seed of the random draws

It grants `reproduced` when it accepts.

### `robustness`

Rerun the analysis under each declared variation, and grant robust when its sign and significance hold.

```
veriphy layers step robustness <script> <data> --variation <variations> --claim <claim>
```

- `<script>` (required): the analysis script, defining run(data, inputs)
- `<data>` (required): the data
- `--variation` (required): a variation declared before running, such as "y ~ x + z"; repeat for each
- `--sha256` (optional): the data's SHA-256, as the claim names it: other data is refused
- `--seed` (optional): the seed of the random draws

It grants `robust` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
