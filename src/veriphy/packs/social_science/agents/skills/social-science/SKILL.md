---
name: social-science
description: Check social science claims with Veriphy's social-science pack: a study's scales and constructs: their reliability with pingouin, and their concepts against a thesaurus. Follows the check-social-science workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the social-science pack checks.
---

# Check social science claims

Check a study's scales and constructs: recompute a scale's reliability with pingouin, check that each construct is a
concept of the field's thesaurus, and reproduce the analysis with the statistics pack. This skill works at layer 4: it
drives the `check-social-science` workflow of layer 3, which runs the steps of layer 1, and reports from the claims of
layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `social-science`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[social-science]'` and stop.

```yaml
version: 1
packs: [social-science]
```

## Method

### Finding the claims

A social-science claim this pack adds is about a study's measures: the reliability of a scale, and the constructs its
claims use. Look in the methods section for the scales, their items and their reported Cronbach's alpha, and for how
each construct is measured.

### Turning a claim into inputs

- For a scale's reliability, give the data, each item's column with `--item`, and the alpha the source reports.
- For constructs, write the source's claims to the claim graph with each construct as a concept, and check them
  against the field's thesaurus with `check-concepts`. Two ways of measuring one construct are conventions of one
  aspect.
- For the study's estimates, follow the `statistics` skill: this pack builds on it.

### A worked example

The examples' `claims.md` says the trust index is reliable, alpha = .76:

```text
veriphy layers step check-reliability survey.csv --item trust_q1 --item trust_q2 --item trust_q3 --claimed 0.76 \
  --claim trust-reliability
```

It agrees: pingouin gives 0.756. The whole study goes through
`veriphy layers workflow run check-social-science <claim> --thesaurus thesaurus.ttl --script analysis.py
--data survey.csv --claimed <estimate> --variation "<variation>"`.

### Reading the result

- `agrees` for a reliability: the items give the reported alpha. It says nothing about whether the scale measures
  the construct.
- A clash in the claim graph means a conclusion rests on two measures of one construct: report it as a finding.

## Layer 3: the workflow

The `check-social-science` workflow runs `record-claims`, `check-concepts`, `reproduce`, `robustness`. Work on one claim
at a time, named by a short label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-social-science <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-social-science <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-concepts`

Check that every construct the claims use is a concept of a vocabulary: a SKOS thesaurus, or an ontology.

```text
veriphy layers step check-concepts <thesaurus>
```

- `<thesaurus>` (required): the vocabulary: SKOS in Turtle (.ttl), or an OBO or OWL ontology

It reports evidence, and grants no level.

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

### `check-reliability`

Recompute a scale's Cronbach's alpha from its items, and compare it with the reported value.

```text
veriphy layers step check-reliability <data> --item <items>
```

- `<data>` (required): the survey data
- `--item` (required): a column of the scale; repeat for each
- `--claimed` (optional): the alpha the study reports

It reports evidence, and grants no level.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `reproduce` | `analysis.run` |
| `robustness` | `analysis.robustness` |
| `check-reliability` | `scale.alpha` |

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
