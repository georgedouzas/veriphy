# Installation

Veriphy needs Python 3.11 or later. Veriphy itself is small: it depends on click, jsonschema and PyYAML. Each field's
checks come as a *pack*, and each pack's libraries come with an extra of the same name.

## A field's checks

Install the extra of each pack you need. `ontology` is a cross-domain pack, a method any field can use. The others
are domain packs:

```sh
pip install 'veriphy[statistics]'
```

| Extra | Installs | For |
|---|---|---|
| `ontology` | rdflib, pySHACL, pyoxigraph | the claim graph: what claims rest on, conventions, clashes |
| `math` | passagemath (SageMath, with PARI and GAP) | proofs in Lean, sampling statements |
| `number-theory`, `group-theory`, `graph-theory` | `math` | factorizations and class numbers, finite groups, graph invariants |
| `statistics` | pandas, SciPy, statsmodels | rerunning analyses, checking p-values and means |
| `social-science` | `statistics`, `ontology`, pingouin | the reliability of scales, constructs against a thesaurus |
| `economics` | `statistics` | statistics of published tables |
| `econometrics` | `economics`, linearmodels | OLS, IV and panel regressions |
| `epidemiology` | `statistics`, lifelines | hazard ratios and median survival |
| `physics` | pint, SciPy | units and physical constants |
| `particle-physics` | `physics`, flavio, wilson, particle | flavour predictions, Wilson coefficients, PDG values |
| `general-relativity` | `physics`, EinsteinPy, SymPy | the curvature of a metric |
| `life-sciences` | `ontology`, Biopython, pronto | sequences and ontology terms |
| `genomics` | `life-sciences`, pysam | variant calls and read depth |
| `chemistry` | RDKit | molecules and reactions |
| `all` | every extra above but `math` and its subfields | |

`all` leaves out `math`, because passagemath would shadow a SageMath distribution you may have installed Veriphy into.
Add it when you want it: `pip install 'veriphy[all,math]'`.

Then select the packs in your workspace. No pack is selected by default. `pack add` writes them to `veriphy.yaml`:

```console
$ veriphy pack add statistics
core        the framework every workspace has: the level none, and the steps that record what agents write
statistics  an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels
```

A workspace can't select a pack whose libraries are missing. Every command then says which extra to install:

```text
Error: Install the chemistry pack with `pip install 'veriphy[chemistry]'`.
```

## Mathematics

`pip install 'veriphy[math]'` installs SageMath as [passagemath](https://github.com/passagemath/passagemath), so a plain
virtual environment is enough. It also installs `veriphy-sage`, which runs Veriphy's Sage session in that environment.
The `math` pack also needs Lean, from [elan](https://leanprover-community.github.io/get_started.html), and a Lean
project that requires Veriphy's Lean library. The [math guide](../packs/math_guide.md#setting-up-lean) explains both.

In a SageMath distribution instead, install Veriphy into Sage's own Python with `sage -pip install veriphy`.

## The claim graph's checker

The `ontology` pack's reasoning is checked by `oo-horn`, from
[Open Ontologies](https://github.com/fabio-rovai/open-ontologies). The first command that needs it fetches it and
caches it in `~/.cache/veriphy/open-ontologies/`. On Linux x86_64 it downloads a prebuilt binary. Elsewhere it builds it
with Lean once, which takes a few minutes. To do this ahead of time, in a workspace that selects `ontology`:

```sh
veriphy layers claims checker build
```

Set `VERIPHY_GRAPH_SETUP=off` to stop Veriphy from fetching anything, for example on an offline machine.

## Claude Code

The Veriphy plugin adds the skills `/veriphy:check`, `/veriphy:reproduce`, `/veriphy:prove`, `/veriphy:certify` and
`/veriphy:research`. The [agents and skills](skills.md) page explains them:

```sh
claude plugin marketplace add https://github.com/georgedouzas/veriphy
claude plugin install veriphy@veriphy
```
