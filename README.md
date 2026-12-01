# Veriphy

Veriphy is a framework for verifying claims: a theorem, a computed value, an estimate from a regression, the units of
a formula, how a paper's conclusions rest on each other. It runs each check with the tool that can decide it, such as
Lean's kernel, SageMath, or the authors' own analysis script. It records every check, and it says how far each claim is
verified, by what kind of evidence.

Agents can do the writing: the claims of a paper, a Lean statement, a proof. Veriphy checks what they write. An agent
is never trusted: a claim's level comes from Veriphy's records, never from what the agent says.

Veriphy is built in five layers. *Packs* bring each field to every layer.

## The five layers

Each layer uses only the layers below it, and each has its own command group:

```text
 4  Agents      skills that do a whole job: read a source, write the claims, follow a workflow     veriphy layers agents
       │ follow
 3  Workflows   the order of the steps for one claim; the records decide the next step            veriphy layers workflow
       │ run
 2  Claims      each claim's level, from the records that name it; how claims rest on each other  veriphy layers claims
       │ read
 1  Steps       checks: a primitive run on declared inputs, compared with the claim, recorded     veriphy layers step
       │ run
 0  Primitives  single operations on JSON: Lean checks a file, SciPy recomputes a p-value         veriphy layers primitive
```

| Layer | What it is | What it gives the layer above |
|---|---|---|
| 0. Primitives | one operation, such as Lean checking a file or SciPy recomputing a p-value. Same input, same output. It records nothing. | an output, with the tool and its version |
| 1. Steps | a check. It runs a primitive on declared inputs, compares the result with the claim, grants a *level* when they agree, and writes a *record*. A record is named by its inputs' digest, so the same inputs replay it. | records |
| 2. Claims | the records, read by claim. A claim's level is the highest its records grant, and every level carries a *trust class*: `kernel` (a proof Lean checked), `checker`, `reproduction` or `oracle`. With the claim graph, a claim is only as verified as the claims it rests on. | each claim's level and what holds it down |
| 3. Workflows | the order of the steps for one claim, with what each result leads to. The records decide the next step, so work can stop and resume, and two agents take the same path. | the next step, and the command for it |
| 4. Agents | skills that do a whole job: check a paper's claims, prove a statement, reproduce an analysis. They ask the workflow for the next step, write what the agent steps ask for, and let the workflow run the rest. | the report, from the records |

Agents work at layer 4 and act only through the layers below. They write files, such as a source's claims or a Lean
proof, which *agent steps* record with their author. They never write records or levels: the steps do.

## Packs

The layers know nothing of any field. A *pack* adds a field's content to every layer:

| Layer | A pack adds |
|---|---|
| 0. Primitives | its operations and the tools they run, such as RDKit or Lean |
| 1. Steps | its checks, each becoming a `veriphy layers step <name>` command, and the levels they grant |
| 2. Claims | its conventions, the choices its claims assume, and commands such as the claim graph's |
| 3. Workflows | a workflow named `check-<pack>`, and any others |
| 4. Agents | a skill named after the pack, and any others |

Every pack has the same parts: a `pack.yaml` declaring all of the above, its Python, its skills, a docs page and
examples. Each pack installs with an extra of the same name, and a project selects its packs in `veriphy.yaml`. No
pack is selected by default.

Packs come in two kinds:

| Kind | Packs |
|---|---|
| Cross-domain: a method any field can use | `ontology`: the claim graph, with what each claim rests on, the conventions it assumes, and clashes, reasoned over with every derivation checked by `oo-horn` |
| Domain: a field, or a subfield nested in it | `math` (`number-theory`, `group-theory`, `graph-theory`), `statistics` (`epidemiology`), `social-science`, `economics` (`econometrics`), `physics` (`particle-physics`, `general-relativity`), `life-sciences` (`genomics`), `chemistry` |

Each domain pack checks claims with its field's standard libraries: Lean and SageMath for mathematics, pandas, SciPy
and statsmodels for statistics, pint for units, Biopython for sequences, RDKit for molecules.

## The command line, by layer

```text
veriphy layers primitive list | describe <name> | run <name> --input <file>     layer 0: run an operation by hand
veriphy layers step <step> <inputs> [--claim <claim>]                            layer 1: run a check and record it
veriphy layers step list | records                                               layer 1: the steps, and the records
veriphy layers claims list                                                       layer 2: each claim's level
veriphy layers claims levels | clashes | impact | slice | plan | …               layer 2: the claim graph (ontology)
veriphy layers workflow list | next <workflow> <claim> | run <workflow> <claim>  layer 3: what comes next, and running it
veriphy layers agents list | show <skill> | path --pack <pack>                   layer 4: the skills agents follow
veriphy pack list                                                                the workspace's packs
veriphy config show | check                                                      the configuration the packs resolve to
```

In Claude Code, the skills are commands: `/veriphy:check` checks a source's claims with whatever packs the project
has, `/veriphy:statistics` or `/veriphy:physics` checks one field's claims, and `/veriphy:prove` proves a statement in
Lean.

## An example

A study claims that each extra year of education raises social trust by 0.127 points. With the `statistics` pack, a
step reruns the authors' script on their data:

```console
$ veriphy layers step reproduce analysis.py survey.csv --claimed 0.127 --claim trust-education
reproduce analysis.py: agrees
  found 0.126513, the claim says 0.127 (tolerance 0.0005)
  level: reproduced (reproduction)
  record: .veriphy/runs/reproduce/….json
```

The script gives 0.126513, which rounds to the 0.127 the paper reports, so the step agrees and grants the level
`reproduced`, of the `reproduction` class. The record holds the inputs, the tools and the result.
`veriphy layers claims list` now shows the claim at that level. A workflow would have named this step as the next one
for the claim, and an agent's skill would have run it.

## Install

```sh
pip install 'veriphy[statistics]'   # the extra of each pack you need, such as math, physics or ontology
```

Then select the packs in the project's `veriphy.yaml`:

```yaml
version: 1
packs: [statistics]
```

Mathematics also needs Lean: see [installation](https://georgedouzas.github.io/veriphy/overview/install/). The Claude
Code plugin adds the skills:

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
