# User guide

This guide explains how Veriphy works. It goes through the five layers Veriphy is built from, one chapter each, from
the bottom up, then explains packs. Every chapter says what the layer is, why it exists, shows it at work, lists its
commands, and says what a pack adds to it.

The examples use the study from [getting started](getting_started.md). Its files are in
[`docs/examples/social-science/`](https://github.com/georgedouzas/veriphy/tree/main/docs/examples/social-science), and
the test suite runs every console session on this page, in order, in a directory holding them:

```console
$ printf 'version: 1\npacks: [social-science]\n' > veriphy.yaml
```

## 1. Overview

A research paper makes claims: a theorem, a number in a table, an estimate from a regression. Veriphy checks each
claim with the right tool, keeps a record of every check, and says how far each claim is verified, and by what kind of
evidence. It is built in five layers, each using only the ones below it:

![The layers](../architecture/diagrams/layers.svg)

| Layer | What it is | Commands |
|---|---|---|
| 0. Primitives | single operations, such as recomputing a p-value; they record nothing | `veriphy layers primitive` |
| 1. Steps | checks: a primitive run on declared inputs, compared with the claim, and recorded | `veriphy layers step` |
| 2. Claims | what the records say about each claim, and how claims rest on each other | `veriphy layers claims` |
| 3. Workflows | the order of the steps for one claim, decided by its records | `veriphy layers workflow` |
| 4. Agents | the playbooks and skills an agent follows to do the work | `veriphy layers agents` |

The layers are the framework. They know nothing of any field. A *pack* brings a field: its primitives, steps,
levels, conventions, workflows and playbooks. A *workspace*, the directory Veriphy works in, selects its packs in its
`veriphy.yaml`. No pack is selected by default:

```console
$ veriphy pack list
core            the framework every workspace has: the level none, and the steps that record what agents write
statistics      an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels
ontology        a source's claims as a graph, with what each rests on, the conventions it assumes, and reasoning checked by oo-horn
social-science  a study's scales and constructs: their reliability with pingouin, and their concepts against a thesaurus
```

The workspace names `social-science`, which builds on `statistics` and `ontology`, so all three are in use. `core` is
the framework itself.

## 2. Primitives

### 2.1 What a primitive is

A *primitive* is one operation: it takes a JSON input and gives a JSON output. It might run a Python function, such as
SciPy recomputing a p-value, or a program, such as Lean checking a file. A primitive records nothing and compares
nothing. It is the bottom layer that every check is built on.

### 2.2 Why primitives exist

Separating the operation from the check means one operation can serve several checks. It can also be run by hand, to
see exactly what a check does.

### 2.3 Primitives at work

`primitive list` names each primitive with its trust class, its pack, and whether it can run here:

```console
$ veriphy layers primitive list
analysis.exec        reproduction  statistics      available
analysis.robustness  reproduction  statistics      available
analysis.run         reproduction  statistics      available
horn.check           checker       ontology        available
scale.alpha          reproduction  social-science  available
shacl.validate       measurement   ontology        available
stats.grim           reproduction  statistics      available
stats.p-value        reproduction  statistics      available
```

`primitive describe` shows a primitive's input and output, and `primitive run` runs it once, on a JSON file:

```console
$ printf '{"mean": "3.48", "n": 25}' > grim.json
$ veriphy layers primitive run stats.grim --input grim.json
{
…
  "status": "agrees",
…
}
```

### 2.4 What a pack adds

A pack declares its primitives in its `pack.yaml`, each with the Python function or the program it runs, its trust
class, and JSON Schemas for its input and output. [Writing a pack](../packs/index.md#writing-a-pack) shows one.

## 3. Steps

### 3.1 What a step is

A *step* is a check. It runs a primitive on declared inputs, compares the result with the claim, and writes a
*record*. You run it with `veriphy layers step <name>`, followed by its inputs:

```console
$ veriphy layers step reproduce analysis.py survey.csv --claimed 0.127 --claim trust-education
reproduce analysis.py: agrees
  found 0.126513, the claim says 0.127 (tolerance 0.0005)
  level: reproduced (reproduction)
  record: .veriphy/runs/reproduce/….json
```

The first line names the step, its first input and the result. The next lines say why, which level the check granted,
and where the record is. `--claim` names the claim the check is about. Every step takes it.

### 3.2 Why steps exist

A step makes a check repeatable and accountable. Its record holds the inputs, the tools with their versions, and
the result. Anyone can see what was checked, and run it again.

### 3.3 Comparing with the claim

`--claimed` gives the number the claim reports. By default the tolerance comes from the claim's own digits: half a
unit in its last digit. So `--claimed 0.127` accepts anything that rounds to 0.127, and `--claimed 0.2` anything from
0.15 to 0.25:

```console
$ veriphy layers step reproduce analysis.py survey.csv --claimed 0.2
reproduce analysis.py: differs from the claim
  found 0.126513, the claim says 0.2 (tolerance 0.05)
  record: .veriphy/runs/reproduce/….json
```

The exit status says what happened, so scripts can use it:

| Status | Meaning |
|---|---|
| 0 | the check accepted, or agreed with the claim |
| 1 | the check refused, disagreed with the claim, or found a counterexample |
| 2 | the command was used wrongly |
| 3 | the result is unchecked or undecided, for example because a tool is missing |

### 3.4 Records

Every step writes its record in `.veriphy/runs/`. A record is named by a digest of its inputs' contents, so a step run
again on the same inputs returns its record instead of running:

```console
$ veriphy layers step reproduce analysis.py survey.csv --claimed 0.127 --claim trust-education
reproduce analysis.py: agrees
  found 0.126513, the claim says 0.127 (tolerance 0.0005)
  level: reproduced (reproduction)
  record: .veriphy/runs/reproduce/….json, replayed: its inputs did not change
```

- Change the data, the script or the workspace's configuration, and the step runs again.
- `--rerun` runs it anyway, and keeps both records if the result changed.
- `--json` prints the record instead of the summary.
- `veriphy layers step records` lists the records, and `veriphy layers step records <start of name>` prints one.
- Records are not meant for git. Deleting them only means the steps run again.

### 3.5 Levels and trust classes

A *level* says how far a claim is verified. A check grants its level only when it agrees. Each level belongs to a
*trust class*, the kind of evidence behind it:

| Trust class | Evidence | Levels |
|---|---|---|
| `kernel` | a proof checked by Lean's kernel | `lean-proof`, `certificate`, `kernel-test` |
| `checker` | a deterministic check by an independent program | `dimensionally-consistent`, `sequence-checked`, `structure-checked`, `genomic-data-checked` |
| `reproduction` | the same result from the same code and data | `recomputed`, `reproduced`, `robust`, `prediction-recomputed` |
| `oracle` | an evaluation by a system that is not itself checked, such as Sage | `oracle-test`, `curvature-checked` |

Veriphy always prints a level with its class, as `reproduced (reproduction)`, so a reproduced number never reads as
a proof. The levels of a workspace form one order, from `none` up: here `none` < `recomputed` < `reproduced` <
`robust`. A stronger check gives a higher level:

```console
$ veriphy layers step robustness analysis.py survey.csv --claim trust-education --variation "trust_index ~ education_years + age"
robustness analysis.py: robust under every variation
  level: robust (reproduction)
  record: .veriphy/runs/robustness/….json
```

### 3.6 Kinds of step

| Kind | Does | Examples |
|---|---|---|
| check | accepts or refuses, and can grant a level | `reproduce`, `robustness`, `check-units` |
| evidence | reports something, and grants no level | `check-p-value`, `check-mean`, `validate` |
| derived | computes from other results | `appendix`, `levels` |
| agent | records a file an agent wrote, with its author | `record-claims`, `record-statement` |

### 3.7 Commands and what a pack adds

`veriphy layers step list` lists the workspace's steps, each with its kind and its pack. A pack declares its steps in
its `pack.yaml`: the primitive each runs, its inputs, how it compares with the claim, and the level it grants. Each
step becomes a command, with its inputs as arguments and options.

## 4. Claims

### 4.1 What the claims layer is

The claims layer puts the records together by claim. Every record that names a claim with `--claim` counts towards
it, and the claim's level is the highest level its records grant:

```console
$ veriphy layers claims list
trust-education  robust (reproduction)  2
```

### 4.2 Why it exists

A paper's reader wants to know about claims, not records. One claim may be checked by several steps, and a claim
nobody checked should show as `none`, not disappear.

### 4.3 The claim graph

Claims also rest on each other, and on choices such as how a quantity is measured. The `ontology` pack adds the
*claim graph*, which records these links and reasons over them:

- a claim's *effective level* is the lowest level among everything it rests on;
- a *clash* is a claim that rests on two choices that exclude each other;
- the *impact* of a choice is every claim that rests on it.

A source's claims go in `.veriphy/graph/sources/`, in Turtle, an RDF format. A file ending in `.agent.ttl` holds what
an agent extracted, and one ending in `.human.ttl` what a person confirmed:

```turtle
@prefix vp: <urn:veriphy:vocabulary#> .
@prefix : <urn:veriphy:source:chapter3#> .

:trust-index a vp:Convention ; vp:conventionFor "measure-of-social-trust" ;
    vp:statement "the mean of the three trust items" .
:trust-education a vp:Claim ; vp:statedIn :chapter3 ; vp:assumes :trust-index ;
    vp:statement "Each extra year of education raises social trust by 0.127 points." .
:policy a vp:Claim ; vp:statedIn :chapter3 ; vp:uses :trust-education ;
    vp:statement "Expanding schooling would raise social trust." .
```

- `vp:Claim` is a statement the source makes, and `vp:uses` names the claims it relies on.
- `vp:Convention` is a choice, and `vp:assumes` names the claims that make it. Conventions with the same
  `conventionFor` exclude each other.
- `vp:formalizedBy` links a claim to the Lean theorem that states it.
- `veriphy layers claims vocabulary` prints every term.

The `reason` step works out what follows. The reasoner is not trusted: `oo-horn`, a checker proved correct in Lean
that shares no code with Veriphy, checks every derivation, and a conclusion is reported only with its verdict:

```console
$ mkdir -p .veriphy/graph/sources && mv chapter3.agent.ttl .veriphy/graph/sources/
$ veriphy layers claims excludes --confirm
trust-index excludes trust-single-item
wrote 1 triples as human assertions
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
$ veriphy layers claims clashes
1 clash (run …: entailed):
- policy assumes trust-index and trust-single-item
```

`excludes --confirm` recorded that the two ways of measuring trust exclude each other. The policy claim rests on both,
so it clashes.

| Verdict | Meaning |
|---|---|
| `entailed` | the checker accepted the derivation |
| `rejected` | the checker refused a line of the derivation, and names it |
| `unchecked` | no checker ran, so nothing is reported as checked |
| `incomplete` | the reasoner stopped before it derived everything |

The graph can't tell you whether a prose claim and its Lean statement say the same thing, or whether the extraction
is right: a wrong extraction gives a faithfully wrong conclusion. Finding no clash is the reasoner's result, not a
checked conclusion.

### 4.4 Commands and what a pack adds

The core gives `veriphy layers claims list`. The `ontology` pack adds the rest, and the [ontology
page](../packs/ontology.md) shows each:

| Command | Answers |
|---|---|
| `veriphy layers claims list` | how far is each claim verified, by its own records? |
| `veriphy layers claims levels` | how far, once the claims it rests on count, and what holds it down? |
| `veriphy layers claims clashes` | which claims rest on choices that exclude each other? |
| `veriphy layers claims impact <source> <convention>` | which claims rest on this choice? |
| `veriphy layers claims slice <source> <claim>` | what does an agent need to know to work on this claim? |
| `veriphy layers claims plan --against HEAD` | what do my edits change, compared with a commit? |

A pack adds to this layer, as to any other, by declaring a command in its `pack.yaml` with `layer: claims`. A pack
also adds conventions: its `conventions` section names each aspect a claim may assume, with the choices for it.

## 5. Workflows

### 5.1 What a workflow is

A *workflow* is the order of the steps for one claim. Each pack declares one named `check-<pack>`, and may declare
more:

```console
$ veriphy layers workflow list
check-ontology        record-claims, validate, check-concepts, reason
check-social-science  record-claims, check-concepts, reproduce, robustness
check-statistics      record-claims, reproduce, robustness
verify-paper          record-claims, validate, reason, appendix
```

### 5.2 Why workflows exist

The records decide which step comes next. So you, or an agent, can stop at any point and resume later, and two agents
working from the same records take the same path.

### 5.3 A workflow at work

A workflow runs on a *target*: a claim's name, or a file that is each step's first input. Most workflows start with
an agent step, which records what the agent wrote:

```console
$ veriphy layers workflow next check-statistics trust-reliability
check-statistics on trust-reliability: next is record-claims, an agent step: record the file holding the claims an agent extracted from a source, with their author
  write the file, then record it:
  veriphy layers step record-claims <file> --claim trust-reliability --by <your name>
```

`veriphy layers workflow run` then runs every step that needs no agent, in order, and stops at the next agent step or
the end. Each step's inputs are given as options, by name, and every step gets the claim as `--claim`.

### 5.4 What a pack adds

A pack declares its workflows in its `pack.yaml`. An entry can stop the workflow on a result, go back to an earlier
step, limit the attempts, or run only while no record grants a level of some class. The `math` pack's `check-math`:

```yaml
check-math:
  - record-statement
  - sample: {counterexample: stop}                  # a counterexample ends the workflow
  - check: {refused: record-statement, attempts: 3}  # a refused statement goes back to be rewritten, 3 times at most
  - record-proof
  - check: {refused: record-proof, attempts: 5}
```

## 6. Agents

### 6.1 What the agents layer is

Veriphy is built so that agents can do the writing: the list of claims in a paper, a formal statement, a proof.
Veriphy checks what they write. The agents layer holds what an agent needs for that: each pack's *playbook*, which
says how to check the pack's claims, and *skills*, which run the whole job in Claude Code.

```console
$ veriphy layers agents list --pack statistics
reproduce.md
skills/reproduce/SKILL.md
statistics.md
```

### 6.2 Why it exists

An agent is not trusted. It writes, and Veriphy checks. The playbooks keep it on the workflow, and the agent steps
record what it wrote, and who wrote it.

### 6.3 Commands and what a pack adds

`veriphy layers agents list` names the files of the workspace's packs, `show` prints one, and `path` says where a
pack's are. Each pack ships a playbook named after it, such as `statistics.md`, and may ship skills. The
[agents and skills page](skills.md) explains how to use them.

## 7. Packs

### 7.1 Choosing packs

A workspace names its packs in `veriphy.yaml`. A pack's libraries come with its extra, and a workspace can't select a
pack until they are installed:

```yaml
version: 1
packs: [social-science]
```

A subfield pack brings its field: `econometrics` brings `economics`, which brings `statistics`. `veriphy config check`
checks that the packs fit together:

```console
$ veriphy config check
config: 4 packs, no problems
```

### 7.2 Every pack has the same parts

| Part | Holds |
|---|---|
| `pack.yaml` | its description, its extra, the packs it builds on, its levels, conventions, tools, primitives, steps, workflows and commands |
| `primitives/` | the Python its primitives call |
| `agents/<pack>.md` | its playbook, and `agents/skills/` its skills if it has any |
| its docs page | what it checks, how to install it, examples, and its steps, levels, conventions and workflows |
| its examples | the claims its page checks, and their data |

The [packs](../packs/index.md) pages list the shipped packs, and explain how to combine packs and write your own.

## 8. Python

`veriphy.run` runs a step from Python, with the same records. The first input is positional, the others keywords:

```console
$ python -c "import veriphy; r = veriphy.run('check-mean', '3.48', n=25); print(r.status, r.record.step)"
agrees check-mean
```

The [API reference](../api/index.md) documents the Python interface.

## Glossary

| Term | Meaning |
|---|---|
| claim | something a source asserts: a theorem, an estimate, a quotation |
| convention | a choice a claim assumes, such as how a quantity is measured; choices for one aspect exclude each other |
| effective level | the lowest level among everything a claim rests on |
| level | how far a claim is verified, such as `reproduced` or `lean-proof` |
| pack | the checks of one field, declared in a `pack.yaml` |
| playbook | the instructions a pack gives an agent for checking its claims |
| primitive | one operation a step runs, which records nothing |
| record | what a step checked and found, kept in `.veriphy/runs/` |
| skill | a Claude Code command that does a whole job, following a workflow and a playbook |
| step | one recorded check |
| trust class | the kind of evidence behind a level: `kernel`, `checker`, `reproduction` or `oracle` |
| workflow | an ordered list of steps; the records decide which comes next |
| workspace | the directory Veriphy works in, with its `veriphy.yaml` |
