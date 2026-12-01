---
name: epidemiology
description: Check epidemiology claims with Veriphy's epidemiology pack: hazard ratios and median survival recomputed with lifelines. Follows the check-epidemiology workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the epidemiology pack checks.
---

# Check epidemiology claims

Check survival analyses with lifelines: recompute a Cox model's hazard ratio and a Kaplan-Meier median survival from the
trial's data. This skill works at layer 4: it drives the `check-epidemiology` workflow of layer 3, which runs the steps
of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `epidemiology`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[epidemiology]'` and stop.

```yaml
version: 1
packs: [epidemiology]
```

## Method

### Finding the claims

An epidemiology claim this pack checks is a hazard ratio from a Cox model, or a median survival from a Kaplan-Meier
curve. Look in the results, the tables of a trial report, and the survival figures, and find the trial's data.

### Turning a claim into inputs

- Give the data as CSV, with the column of follow-up times and the column of events (1 for the event, 0 for
  censoring).
- For a hazard ratio, give the covariate of interest first, then the adjustment covariates the source names, each with
  `--covariate`. The step reports the first covariate's hazard ratio.
- For a median survival, give the arm with `--group <column>=<value>`.

### A worked example

The examples' `claims.md` says treatment lowered the hazard of death, HR = 0.63, adjusted for age:

```text
veriphy layers step record-claims claims.md --claim treatment-hr --by <your name>
veriphy layers workflow run check-epidemiology treatment-hr --data trial.csv --duration months --event died \
  --covariate treated --covariate age --claimed 0.63
```

`check-hazard-ratio` agrees: lifelines gives 0.6256. Check a median survival with the step directly:
`veriphy layers step check-median-survival trial.csv months died --group arm=control --claimed 19.2 --claim
control-median`.

### Reading the result

- `agrees`: lifelines gives the same value, to the digits the source reports.
- `differs`: check the adjustment covariates and the event coding against the methods section first. A different set
  of covariates gives a different hazard ratio.

## Layer 3: the workflow

The `check-epidemiology` workflow runs `record-claims`, `check-hazard-ratio`, `check-median-survival`. Work on one claim
at a time, named by a short label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-epidemiology <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-epidemiology <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-hazard-ratio`

Refit a Cox model with lifelines, and compare a covariate's hazard ratio with the claim.

```text
veriphy layers step check-hazard-ratio <data> <duration> <event> --covariate <covariates>
```

- `<data>` (required): the data, a row per subject, as CSV
- `<duration>` (required): the column of times to the event or to censoring
- `<event>` (required): the column saying whether the event happened: 1 or 0
- `--covariate` (required): a covariate of the model. Repeat for each, the claim's first
- `--claimed` (optional): the hazard ratio the claim reports

It grants `recomputed` when it agrees with the claim.

### `check-median-survival`

Recompute a Kaplan-Meier median survival time with lifelines, and compare it with the claim.

```text
veriphy layers step check-median-survival <data> <duration> <event>
```

- `<data>` (required): the data, a row per subject, as CSV
- `<duration>` (required): the column of times to the event or to censoring
- `<event>` (required): the column saying whether the event happened: 1 or 0
- `--group` (optional): the subjects the claim is about: 'arm=treatment'
- `--claimed` (optional): the median the claim reports

It grants `recomputed` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-hazard-ratio` | `survival.cox` |
| `check-median-survival` | `survival.median` |

## Layer 2: the claims

`veriphy layers claims list` prints each claim the records name, with its highest level and that level's trust class.
Report from it, not from memory. If the workspace also selects the `ontology` pack, `veriphy layers claims levels` shows
how far each claim is verified once the claims it rests on count, and `veriphy layers claims clashes` the claims resting
on conventions that exclude each other.

For each claim, report:

- the claim and where the source states it,
- each step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the
  claim says,
- the level with its trust class, as `claims list` prints it,
- the records' paths, from the steps' output.

## Rules

- Never change a claim, a number or an input to make a check agree. A check that differs is a finding: report both
  values.
- Never call a claim true or proved unless its level is of the `kernel` class.
- Never write in `.veriphy/runs/`: the steps write the records.
