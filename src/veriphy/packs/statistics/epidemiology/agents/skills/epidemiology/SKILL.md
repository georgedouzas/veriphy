---
name: epidemiology
description: Check epidemiology claims with Veriphy's epidemiology pack: hazard ratios and median survival recomputed with lifelines. Follows the check-epidemiology workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the epidemiology pack checks.
---

# Check epidemiology claims

Check survival analyses with lifelines: recompute a Cox model's hazard ratio and a Kaplan-Meier median survival from the
trial's data.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [epidemiology]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[epidemiology]'` and stop.

## The workflow

The `check-epidemiology` workflow runs `record-claims`, `check-hazard-ratio`, `check-median-survival`. Work on one claim
at a time, named by a short label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-epidemiology <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-epidemiology <claim>`, with the inputs below as options, runs the remaining steps
   and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-hazard-ratio`

Refit a Cox model with lifelines, and compare a covariate's hazard ratio with the claim.

```
veriphy layers step check-hazard-ratio <data> <duration> <event> --covariate <covariates> --claim <claim>
```

- `<data>` (required): the data, a row per subject, as CSV
- `<duration>` (required): the column of times to the event or to censoring
- `<event>` (required): the column saying whether the event happened: 1 or 0
- `--covariate` (required): a covariate of the model; repeat for each, the claim's first
- `--claimed` (optional): the hazard ratio the claim reports

It grants `recomputed` when it accepts.

### `check-median-survival`

Recompute a Kaplan-Meier median survival time with lifelines, and compare it with the claim.

```
veriphy layers step check-median-survival <data> <duration> <event> --claim <claim>
```

- `<data>` (required): the data, a row per subject, as CSV
- `<duration>` (required): the column of times to the event or to censoring
- `<event>` (required): the column saying whether the event happened: 1 or 0
- `--group` (optional): the subjects the claim is about: 'arm=treatment'
- `--claimed` (optional): the median the claim reports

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
