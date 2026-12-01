---
name: reproduce
description: Reproduce the published estimates of a paper from its own script and data with Veriphy's empirical pack — extract each claim, its data's digest, its script and its declared variations, rerun the authors' Python analysis, test the variations, and report each claim's level with its trust class (reproduced or robust, never proved). Use when asked to reproduce, replicate or check the empirical results of a paper.
---

# Reproduce an analysis

Reproduce the published estimates of a paper from its own Python script and data, test them under variations fixed
in advance, and report each claim's level with its trust class. A reproduced estimate is not a proved claim: it is the
same estimate from the same code and data, and nothing more.

The workspace selects the pack in `veriphy.yaml`:

```yaml
version: 1
packs: [statistics]
```

## Workspace

Check the workspace once per session: `veriphy config check` passes with `statistics`, or a pack that builds on it
such as `social-science`, in `veriphy.yaml`'s `packs`. If it names a missing module, ask the user to run
`pip install 'veriphy[statistics]'` and stop.

## Method

### 1. Extract

For each estimate the paper reports, write down, before running anything:

- the claim: its label and its statement, in the paper's words,
- the data: the file the authors published, as CSV, and its SHA-256 (`shasum -a 256 <file>`),
- the script: a Python file defining `run(data, inputs)`, where `data` is a list of rows (each a mapping from column
  to value, numbers as floats), returning `{'estimate': ..., 'se': ...}` for the authors' model. `inputs['variation']`
  is the model to fit instead, empty for the model as published,
- the variations to test, fixed now, before any result is seen: other controls, another period,
- the identification assumption it rests on, such as `parallel-trends`, as a convention in the claim graph.

Record the extraction: `veriphy layers step record-claims claims.md --by agent`.

### 2. Reproduce

```
veriphy layers step reproduce analysis.py data.csv --sha256 <digest> --claimed <estimate> --claim <label>
```

The step refuses data whose digest differs from the one written down. It runs the script in a fresh Python process,
compares the estimate with the claimed one, and records both: `agrees` grants `reproduced`, `differs` grants nothing
and keeps both estimates for the report.

### 3. Vary

```
veriphy layers step robustness analysis.py data.csv --sha256 <digest> --variation "<variation>" --claim <label>
```

Give `--variation` once per declared variation. `robust` when the estimate keeps its sign and its significance under
every one. `fragile` names the variations that break it. Never add a variation after seeing a result.

### 4. Reason and report

`veriphy layers step reason` has `oo-horn` check the claim graph: a claim resting on a fragile estimate is capped, and
a claim citing an estimate that assumes the opposite identification is reported as a clash. `veriphy layers step
appendix <source>` writes the appendix.

Report every claim as its level with its class, as `reproduced (reproduction)`, with the estimates, the seed and the
data's digest from its record. Never call a reproduced claim proved or true.

## Layer 3: the workflow

```text
veriphy layers workflow next check-statistics <claim>
veriphy layers step record-claims claims.md --claim <claim> --by <your name>
veriphy layers workflow run check-statistics <claim> --script <file> --data <file> --sha256 <digest> \
  --claimed <estimate> --variation "<variation>"
```

`check-statistics` runs `record-claims`, `reproduce` and `robustness`.

## Layer 1: the steps

- `veriphy layers step reproduce <script> <data> --sha256 <digest> --claimed <estimate> --claim <claim>` reruns the
  analysis and compares its estimate with the claim.
- `veriphy layers step robustness <script> <data> --variation "<variation>" --claim <claim>` reruns it under each
  declared variation.

## Layer 0: the primitives

`reproduce` runs `analysis.run`, and `robustness` runs `analysis.robustness`, each running the authors' script in a
fresh Python process through `analysis.exec`.

## Layer 2: the claims

`veriphy layers claims list` gives each claim's level: `reproduced` or `robust`, of the `reproduction` class. With the
`ontology` pack, `veriphy layers claims levels` caps a claim that rests on a fragile estimate.

## Rules

- Fix the variations before running anything, and never add one after seeing a result.
- Report a level with its class, as `reproduced (reproduction)`, and never call a claim proved or true.
