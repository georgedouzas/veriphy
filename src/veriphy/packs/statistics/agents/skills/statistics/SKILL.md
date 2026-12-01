---
name: statistics
description: Check statistics claims with Veriphy's statistics pack: an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels. Follows the check-statistics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the statistics pack checks.
---

# Check statistics claims

Check the numbers an empirical paper reports. Rerun the authors' own script on their data, test the estimate under
variations declared in advance, and check that reported p-values and means are consistent with their statistics. This
skill works at layer 4: it drives the `check-statistics` workflow of layer 3, which runs the steps of layer 1, and
reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `statistics`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[statistics]'` and stop.

```yaml
version: 1
packs: [statistics]
```

## Method

### Finding the claims

A statistics claim is a number an analysis gives: an estimate, a test statistic with its p-value, a mean. Look in
results tables, in the text of the results section, and in figure legends. Find the authors' script and data, when
they publish them.

### Turning a claim into inputs

- **An estimate from an analysis.** Use the workflow with the authors' script and data. The script defines
  `run(data, inputs)` and returns `{'estimate': …, 'se': …}`. Give `--sha256` with the data's digest, so no other data
  is used. Write the variations to test before running anything, from the source's own robustness checks.
- **A reported test.** Run `check-p-value` directly with the test, the statistic and the p-value as printed:
  `t(28) = 2.20, p = .036` becomes `t 2.20 .036 --df 28`.
- **A reported mean of whole-number answers.** Run `check-mean` with the mean and the sample size, and `--items` for a
  scale of several items.

### A worked example

The examples' `claims.md` reports t(28) = 2.20, p = .036, and a mean rating of 5.19 from 28 participants:

```text
veriphy layers step check-p-value t 2.20 .036 --df 28 --claim effect
veriphy layers step check-mean 5.19 28 --claim mean-score
```

The p-value agrees, and the mean differs: no 28 whole numbers average 5.19. For an estimate, the workflow runs on the
claim: `veriphy layers workflow run check-statistics <claim> --script analysis.py --data data.csv --claimed <estimate>
--variation "<variation>"`.

### Reading the result

- `agrees` for a p-value or a mean: the reported numbers are consistent with each other, nothing more.
- `differs`: report both values. A p-value that differs is often a typo, a one-sided test, or rounding, so check the
  test's sidedness with `--tails 1` before calling it an error.
- `robust` or `fragile`: whether the estimate keeps its sign and significance under the declared variations.

## Layer 3: the workflow

The `check-statistics` workflow runs `record-claims`, `reproduce`, `robustness`. Work on one claim at a time, named by a
short label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-statistics <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-statistics <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `reproduce`

Run the authors' script on their data, and compare the estimate with the one the claim reports.

```text
veriphy layers step reproduce <script> <data>
```

- `<script>` (required): the analysis script, defining run(data, inputs)
- `<data>` (required): the data
- `--sha256` (optional): the data's SHA-256, as the claim names it: other data is refused
- `--claimed` (optional): the estimate the claim reports
- `--seed` (optional): the seed of the random draws

It grants `reproduced` when it agrees with the claim.

### `robustness`

Rerun the analysis under each declared variation, and grant robust when its sign and significance hold.

```text
veriphy layers step robustness <script> <data> --variation <variations>
```

- `<script>` (required): the analysis script, defining run(data, inputs)
- `<data>` (required): the data
- `--variation` (required): a variation declared before running, such as "y ~ x + z"; repeat for each
- `--sha256` (optional): the data's SHA-256, as the claim names it: other data is refused
- `--seed` (optional): the seed of the random draws

It grants `robust` when it agrees with the claim.

### `check-mean`

The GRIM test: is a mean reported for integer data possible for its sample size?.

```text
veriphy layers step check-mean <mean> <n>
```

- `<mean>` (required): the mean, as reported: 5.19
- `<n>` (required): the sample size
- `--items` (optional): the number of integer items averaged per respondent

It reports evidence, and grants no level.

### `check-p-value`

Recompute a reported p-value from its test statistic, as statcheck does: t, F, chi2, z or r.

```text
veriphy layers step check-p-value <test> <statistic> <claimed>
```

- `<test>` (required): t, F, chi2, z or r
- `<statistic>` (required): the statistic, as reported: 2.20
- `<claimed>` (required): the p-value, as reported: .036 or <.001
- `--df` (optional): the degrees of freedom: 28, or 1,30 for F
- `--tails` (optional): 1 for a one-sided test

It reports evidence, and grants no level.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `reproduce` | `analysis.run` |
| `robustness` | `analysis.robustness` |
| `check-mean` | `stats.grim` |
| `check-p-value` | `stats.p-value` |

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
