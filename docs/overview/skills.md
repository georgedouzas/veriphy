# Agents and skills

Veriphy is built for agents to do the writing and for Veriphy to do the checking. An agent reads a paper, writes its
claims down, and runs the checks. Veriphy records each check and says how far each claim is verified. The agent is
never trusted: a claim's level comes from Veriphy's records, not from what the agent says.

Agents work at the top layer, layer 4, and act only through the layers below it:

```text
 skill (layer 4)  ──asks──▶  workflow (layer 3)  ──runs──▶  steps (layer 1)  ──run──▶  primitives (layer 0)
       │                                                         │
       └── writes files that agent steps record                  └── write records, which claims (layer 2) read
```

What a pack gives agents is a *skill*: a directory `agents/skills/<name>/` holding a `SKILL.md`, which starts with the
skill's `name` and a `description` of when to use it, followed by its instructions, and any files it uses beside it.
Claude Code runs skills as commands. Any other agent can read the same files.

## Install the plugin

The Veriphy plugin adds its skills to Claude Code:

```sh
claude plugin marketplace add https://github.com/georgedouzas/veriphy
claude plugin install veriphy@veriphy
```

The skills run the `veriphy` command, so install Veriphy with the extras of the packs you need, as
[installation](install.md) explains.

## The skills

Every pack ships a skill named after it, such as `/veriphy:statistics` or `/veriphy:physics`, which checks that
pack's claims with its `check-<pack>` workflow. A few skills do longer jobs:

| Skill | Pack | Does | Workflow |
|---|---|---|---|
| `/veriphy:check` | any | checks the claims of a source, handing each to the skill of the pack that checks it | the pack's `check-<pack>` |
| `/veriphy:<pack>` | that pack | checks that pack's claims, one at a time | `check-<pack>` |
| `/veriphy:reproduce` | `statistics` | reproduces a paper's estimates from its own script and data, and tests their robustness | `check-statistics` |
| `/veriphy:prove` | `math` | writes a Lean statement for a claim, samples it, proves it, and has Lean check it | `check-math` |
| `/veriphy:certify` | `math` | closes one Lean goal with a certificate Sage finds and Lean checks | used inside `prove` |
| `/veriphy:research` | `ontology` | verifies a paper as a whole: its claims, their links, their levels and clashes, and an appendix | `verify-paper` |

Ask for the work in plain words, such as "check the claims of chapter 3", or name the skill:

```text
/veriphy:check the claims in docs/examples/social-science/claims.md
```

## What a skill does

Every skill follows the same loop, and you can run the same commands yourself. Here is what `/veriphy:check` runs on
the example study, in a directory holding the files of
[`docs/examples/social-science/`](https://github.com/georgedouzas/veriphy/tree/main/docs/examples/social-science),
whose `veriphy.yaml` selects `social-science`:

```console
$ veriphy pack add social-science
core            the framework every workspace has: the level none, and the steps that record what agents write
statistics      an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels
ontology        a source's claims as a graph, with what each rests on, the conventions it assumes, and reasoning checked by oo-horn
social-science  a study's scales and constructs: their reliability with pingouin, and their concepts against a thesaurus
```

### 1. It learns the workspace

It reads which packs the workspace has, and their workflows:

```console
$ veriphy pack list
core            the framework every workspace has: the level none, and the steps that record what agents write
statistics      an analysis rerun from its own script and data, its robustness, and reported p-values and means, with pandas, SciPy and statsmodels
ontology        a source's claims as a graph, with what each rests on, the conventions it assumes, and reasoning checked by oo-horn
social-science  a study's scales and constructs: their reliability with pingouin, and their concepts against a thesaurus
$ veriphy layers workflow list
check-ontology        record-claims, validate, check-concepts, reason
check-social-science  record-claims, check-concepts, reproduce, robustness
check-statistics      record-claims, reproduce, robustness
verify-paper          record-claims, validate, reason, appendix
```

### 2. It uses the pack's skill

The claim is an estimate from a regression, so the `statistics` pack checks it, and its skill says which steps to run
and what each needs. In Claude Code that is `/veriphy:statistics`. Any agent can print it:

```console
$ veriphy layers agents show statistics
---
name: statistics
…
```

### 3. It asks what comes next

The workflow runs on the claim, named by a short label. Its first step belongs to the agent:

```console
$ veriphy layers workflow next check-statistics trust-education
check-statistics on trust-education: next is record-claims, an agent step: record the file holding the claims an agent extracted from a source, with their author
  write the file, then record it:
  veriphy layers step record-claims <file> --claim trust-education --by <your name>
```

### 4. It writes the claim down, and records it

The agent writes the claim in the source's words, with where the source states it, and records who wrote it:

```console
$ printf 'trust-education: "Each extra year of education raises social trust by 0.127 points." (chapter3.tex:12)\n' > trust-education.md
$ veriphy layers step record-claims trust-education.md --claim trust-education --by claude
record-claims trust-education.md: recorded
  written by claude
  record: .veriphy/runs/record-claims/….json
```

### 5. It lets Veriphy run the checks

`workflow run` runs every step that needs no agent, with the inputs the pack's skill names, and stops at the end or at
the next agent step:

```console
$ veriphy layers workflow run check-statistics trust-education --script analysis.py --data survey.csv --claimed 0.127 --variation "trust_index ~ education_years + age"
reproduce analysis.py: agrees
  found 0.126513, the claim says 0.127 (tolerance 0.0005)
  level: reproduced (reproduction)
  record: .veriphy/runs/reproduce/….json
robustness analysis.py: robust under every variation
  level: robust (reproduction)
  record: .veriphy/runs/robustness/….json
check-statistics on trust-education: done
```

### 6. It reports

The report comes from the records, not from the agent:

```console
$ veriphy layers claims list
trust-education  robust (reproduction)  3
```

The skill reports each claim with its level and its trust class, the values each step compared, and the records'
paths. It never changes a claim to make a check agree, and never calls a claim proved unless its level is of the
`kernel` class.

## Skills for any agent

`veriphy layers agents list` names the skills of the workspace's packs, with the files they use, and `show` prints
one, by its name:

```console
$ veriphy layers agents list --pack statistics
skills/reproduce/SKILL.md
skills/statistics/SKILL.md
```

`veriphy layers agents path --pack <pack>` prints the directory that holds a pack's skills, to point an agent at them.

## How a skill is laid out

Every skill has the same sections, in this order. Each layer section names the exact commands the skill runs at that
layer, so a skill reads as a map of the CLI:

| Section | Holds | CLI |
|---|---|---|
| Workspace | the packs the skill needs, and how to check they're installed | `veriphy pack list`, `veriphy config check` |
| Method | the field's judgment: how to find the claims, turn them into inputs, read the results, and a worked example | |
| Layer 3: the workflow | the workflow the skill drives, and its agent steps | `veriphy layers workflow next \| run`, `record-claims` |
| Layer 1: the steps | each step it runs, with its command and inputs | `veriphy layers step <step>` |
| Layer 0: the primitives | what each step runs underneath | `veriphy layers primitive describe \| run` |
| Layer 2: the claims | what it reports from | `veriphy layers claims list`, and the claim graph's commands |
| Rules | what the agent must never do | |

A test checks that every skill has these sections, and that it names only commands and steps that exist.

## Writing a skill

A pack's own skill goes in `agents/skills/<pack>/SKILL.md`, beside its `pack.yaml`. It starts with its name and when
to use it:

```markdown
---
name: chemistry
description: Check chemistry claims with Veriphy's chemistry pack: molecules and reactions, checked with RDKit. Use
  when a source makes claims that the chemistry pack checks.
---
```

Then come the sections above. Write the Method for an agent that knows nothing of the field: what a checkable claim
looks like there, how to turn the source's words into the steps' inputs, a worked example on the pack's examples, and
what each result usually means. That judgment is what makes a skill useful: the layer sections only say which
commands to run.

A skill for a longer job, such as reproducing a whole paper, goes in a directory of its own beside it. Files a skill
uses, such as recipes or templates, go in its directory. The plugin lists each pack's `agents/skills` directory, so
every skill a pack ships becomes a Claude Code command.
