---
name: econometrics
description: Check econometrics claims with Veriphy's econometrics pack: published regressions refitted with linearmodels: OLS, instrumental variables, and panel models with fixed effects. Follows the check-econometrics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the econometrics pack checks.
---

# Check econometrics claims

Check published regressions by refitting them with linearmodels: ordinary least squares, instrumental variables, or
panel models with fixed effects, with the paper's covariance.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [econometrics]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[econometrics]'` and stop.

## The workflow

The `check-econometrics` workflow runs `record-claims`, `check-regression`. Work on one claim at a time, named by a
short label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-econometrics <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-econometrics <claim>`, with the inputs below as options, runs the remaining steps
   and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-regression`

Refit a regression from the published data with linearmodels, and compare a coefficient with the claim.

```
veriphy layers step check-regression <data> <formula> <coefficient> --claim <claim>
```

- `<data>` (required): the published data
- `<formula>` (required): the model: 'y ~ 1 + x', 'y ~ 1 + x + [w ~ z]', or 'y ~ x + EntityEffects' for a panel
- `<coefficient>` (required): the regressor the claim is about
- `--entity` (optional): the panel's entity column
- `--time` (optional): the panel's time column
- `--covariance` (optional): unadjusted (default), robust, or clustered by entity
- `--claimed` (optional): the estimate the claim reports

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
