---
name: econometrics
description: Check econometrics claims with Veriphy's econometrics pack: published regressions refitted with linearmodels: OLS, instrumental variables, and panel models with fixed effects. Follows the check-econometrics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the econometrics pack checks.
---

# Check econometrics claims

Check published regressions by refitting them with linearmodels: ordinary least squares, instrumental variables, or
panel models with fixed effects, with the paper's covariance. This skill works at layer 4: it drives the
`check-econometrics` workflow of layer 3, which runs the steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `econometrics`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[econometrics]'` and stop.

```yaml
version: 1
packs: [econometrics]
```

## Method

### Finding the claims

An econometrics claim this pack checks is a coefficient of a published regression. Look in regression tables, with
their notes on the model, the fixed effects and the standard errors, and find the data.

### Turning a claim into inputs

- Write the model as a formula, with linearmodels' terms for fixed effects: `log_wage ~ training + EntityEffects +
  TimeEffects`. Use `~ 1 + x` for an intercept in a pooled model.
- Name the coefficient the claim is about.
- For panel data, give the entity and time columns with `--entity` and `--time`, and the covariance the table notes,
  such as `--covariance clustered`.

### A worked example

The examples' `claims.md` says that with firm and year fixed effects, training raises log wages by 0.080:

```text
veriphy layers step record-claims claims.md --claim training-returns --by <your name>
veriphy layers workflow run check-econometrics training-returns --data panel.csv \
  --formula "log_wage ~ training + EntityEffects + TimeEffects" --coefficient training \
  --entity firm --time year --covariance clustered --claimed 0.080
```

`check-regression` agrees. Without the fixed effects the estimate is 0.0946, which would differ: the model matters.

### Reading the result

- `agrees`: the model gives the reported coefficient, to its digits.
- `differs`: check the fixed effects and the sample against the table's notes. A pooled model in place of a panel one
  is the most common reason.

## Layer 3: the workflow

The `check-econometrics` workflow runs `record-claims`, `check-regression`. Work on one claim at a time, named by a
short label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-econometrics <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-econometrics <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-regression`

Refit a regression from the published data with linearmodels, and compare a coefficient with the claim.

```text
veriphy layers step check-regression <data> <formula> <coefficient>
```

- `<data>` (required): the published data
- `<formula>` (required): the model: 'y ~ 1 + x', 'y ~ 1 + x + [w ~ z]', or 'y ~ x + EntityEffects' for a panel
- `<coefficient>` (required): the regressor the claim is about
- `--entity` (optional): the panel's entity column
- `--time` (optional): the panel's time column
- `--covariance` (optional): unadjusted (default), robust, or clustered by entity
- `--claimed` (optional): the estimate the claim reports

It grants `recomputed` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-regression` | `regression.fit` |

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
