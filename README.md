# Veriphy

Veriphy is a framework for verifying claims: a theorem, a computed value, an estimate from a regression, the units of a formula,
how a paper's conclusions rest on each other. It runs each check with the tool that can decide it, such as Lean's kernel,
SageMath, or the authors' own analysis script. It records every check, and it says how far each claim is verified, by what kind of
evidence.

## Layers

Veriphy is built in five layers. Each layer uses only the layers below it, and each has its own command group. The examples
check one claim of a [study](https://github.com/georgedouzas/veriphy/tree/main/docs/examples/social-science), in a workspace
using the `statistics` pack: each extra year of education raises social trust by 0.127 points.

### Primitives

One operation, such as Lean checking a file or SciPy recomputing a p-value. The same input gives the same output, and nothing is
recorded.

```console
$ veriphy layers primitive list
analysis.exec        reproduction  statistics  available
analysis.robustness  reproduction  statistics  available
analysis.run         reproduction  statistics  available
stats.grim           reproduction  statistics  available
stats.p-value        reproduction  statistics  available
$ printf '{"mean": "3.48", "n": 25}' > grim.json
$ veriphy layers primitive run stats.grim --input grim.json
{
…
  "status": "agrees",
…
}
```

### Steps

It runs a primitive on declared inputs, compares the result with the claim, grants a *level* when they agree, and writes a
*record*. A record is named by its inputs' digest, so the same inputs replay it.

```console
$ veriphy layers step reproduce analysis.py survey.csv --claimed 0.127 --claim trust-education
reproduce analysis.py: agrees
  found 0.126513, the claim says 0.127 (tolerance 0.0005)
  level: reproduced (reproduction)
  record: .veriphy/runs/reproduce/….json
```

The authors' script gives 0.126513, which rounds to the 0.127 the study reports, so the step grants the level `reproduced`.
`veriphy layers step list` lists the steps, and `veriphy layers step records` the records.

### Claims

The records, read by claim. A claim's level is the highest its records grant, and every level carries a *trust class*: `kernel`
(a proof Lean checked), `checker`, `reproduction` or `oracle`. With the claim graph, a claim is only as verified as the claims it
rests on.

```console
$ veriphy layers claims list
trust-education  reproduced (reproduction)  1
```

The columns are the claim, its level with its trust class, and the number of records that name it.

### Workflows

The order of the steps for one claim, with what each result leads to. The records decide the next step, so work can stop and
resume, and two agents take the same path.

```console
$ veriphy layers workflow list
check-statistics  record-claims, reproduce, robustness
$ veriphy layers workflow next check-statistics trust-education
check-statistics on trust-education: next is record-claims, an agent step: record the file holding the claims an agent extracted from a source, with their author
  write the file, then record it:
  veriphy layers step record-claims <file> --claim trust-education --by <your name>
$ veriphy layers step record-claims claims.md --claim trust-education --by alice
record-claims claims.md: recorded
  written by alice
  record: .veriphy/runs/record-claims/….json
$ veriphy layers workflow run check-statistics trust-education --script analysis.py --data survey.csv --claimed 0.127 --variation "trust_index ~ education_years + age"
reproduce analysis.py: agrees
…
robustness analysis.py: robust under every variation
  level: robust (reproduction)
  record: .veriphy/runs/robustness/….json
check-statistics on trust-education: done
```

`reproduce` replays its record, since its inputs did not change, and `robustness` raises the claim to `robust`.

### Agents

Skills that do a whole job: check a paper's claims, prove a statement, reproduce an analysis. They ask the workflow for the next
step, write what the agent steps ask for, and let the workflow run the rest. An agent never writes records or levels: the steps
do.

```console
$ veriphy layers agents list --pack statistics
skills/reproduce/SKILL.md
skills/statistics/SKILL.md
$ veriphy layers agents show statistics
---
name: statistics
…
```

In Claude Code, the skills are commands: `/veriphy:statistics` runs the skill above on a claim, `/veriphy:check` checks a
source's claims with whatever packs the project has, and `/veriphy:prove` proves a statement in Lean.

## Packs

The layers know nothing of any field. A *pack* adds a field's content to every layer:

| Layer | A pack adds |
|---|---|
| Primitives | its operations and the tools they run, such as RDKit or Lean |
| Steps | its checks, each becoming a `veriphy layers step <name>` command, and the levels they grant |
| Claims | its conventions, the choices its claims assume, and commands such as the claim graph's |
| Workflows | a workflow named `check-<pack>`, and any others |
| Agents | a skill named after the pack, and any others |

### Selecting packs

Each pack installs with an extra of the same name. No pack is selected by default, so a new workspace has only `core`.
`pack available` lists the packs, and `pack add` selects one in `veriphy.yaml`, creating the file:

```console
$ veriphy pack available
ontology            cross-domain  installed
math                domain        pip install 'veriphy[math]'
…
$ veriphy pack add statistics
core        the framework every workspace has: the level none, and the steps that record what agents write
statistics  an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels
```

`pack list` shows the selection, and `pack remove` takes a pack out.

### Cross-domain packs

A method any field can use. The `ontology` pack adds the claim graph: what each claim rests on, the conventions it assumes, and
clashes, reasoned over with every derivation checked by `oo-horn`.

With the study's three claims extracted to `.veriphy/graph/sources/chapter3.agent.ttl`, `reason` builds the graph and `levels`
shows each claim's own level, from its records, and its effective level, the lowest among everything it rests on:

```console
$ veriphy pack add ontology
core        the framework every workspace has: the level none, and the steps that record what agents write
statistics  an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels
ontology    a source's claims as a graph, with what each rests on, the conventions it assumes, and reasoning checked by oo-horn
$ veriphy layers step reason
reason: entailed: oo-horn accepted the derivation
  record: .veriphy/runs/reason/….json
$ veriphy layers claims levels --source chapter3
Run …: entailed

| claim | own | effective | capped by | Lean |
|---|---|---|---|---|
| policy | none | none |  |  |
| trust-education | robust (reproduction) | robust (reproduction) |  |  |
| trust-item | none | none |  |  |

robust: 1, reproduced: 0, recomputed: 0, none: 2
```

### Domain packs

A field, or a subfield nested in it: `math` (`number-theory`, `group-theory`, `graph-theory`), `statistics` (`epidemiology`),
`social-science`, `economics` (`econometrics`), `physics` (`particle-physics`, `general-relativity`), `life-sciences`
(`genomics`), `chemistry`. Each checks claims with its field's standard libraries: Lean and SageMath for mathematics, pandas,
SciPy and statsmodels for statistics, pint for units, Biopython for sequences, RDKit for molecules. A subfield brings its field, as in a new workspace:

```console
$ veriphy pack add epidemiology
core          the framework every workspace has: the level none, and the steps that record what agents write
statistics    an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels
epidemiology  hazard ratios and median survival recomputed with lifelines
```

## Install

```sh
pip install 'veriphy[statistics]'   # the extra of each pack you need, such as math, physics or ontology
```

Mathematics also needs Lean: see [installation](https://georgedouzas.github.io/veriphy/overview/install/). The Claude Code
plugin adds the skills:

```sh
claude plugin marketplace add https://github.com/georgedouzas/veriphy
claude plugin install veriphy@veriphy
```

## Learn more

- [Getting started](https://georgedouzas.github.io/veriphy/overview/getting_started/): a ten-minute tour
- [Tutorial](https://georgedouzas.github.io/veriphy/overview/tutorial/): every command, layer by layer, on one study
- [User guide](https://georgedouzas.github.io/veriphy/overview/user_guide/): each layer in depth, and packs
- [Agents and skills](https://georgedouzas.github.io/veriphy/overview/skills/): checking claims with Claude Code
- [Packs](https://georgedouzas.github.io/veriphy/packs/): each pack's checks, and how to write your own
- [Commands](https://georgedouzas.github.io/veriphy/overview/commands/): every command and option
