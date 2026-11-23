# Agents and skills

Veriphy is built for agents to do the writing and for Veriphy to do the checking. An agent reads a paper, writes its
claims down, and runs the checks. Veriphy records each check and says how far each claim is verified. The agent is
never trusted: a claim's level comes from Veriphy's records, not from what the agent says.

This page explains how to use Veriphy through agents. Claude Code runs the work with *skills*. Any other agent can
follow the same *playbooks*.

## Install the plugin

The Veriphy plugin adds its skills to Claude Code:

```sh
claude plugin marketplace add https://github.com/georgedouzas/veriphy
claude plugin install veriphy@veriphy
```

The skills run the `veriphy` command, so install Veriphy with the extras of the packs you need, as
[installation](install.md) explains.

## The skills

| Skill | Pack | Does | Workflow |
|---|---|---|---|
| `/veriphy:check` | any | checks the claims of a source, in any field the workspace has a pack for | the pack's `check-<pack>` |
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
$ printf 'version: 1\npacks: [social-science]\n' > veriphy.yaml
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

### 2. It reads the pack's playbook

The claim is an estimate from a regression, so the `statistics` pack checks it. Its playbook says which steps to run
and what each needs:

```console
$ veriphy layers agents show statistics.md
# Check statistics claims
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

`workflow run` runs every step that needs no agent, with the inputs the playbook names, and stops at the end or at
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

## Playbooks for any agent

Each pack ships a playbook named after it, such as `statistics.md`. It says how to check the pack's claims: the
workflow, each step's inputs, and what to report. Any agent can follow it:

```console
$ veriphy layers agents list --pack statistics
reproduce.md
skills/reproduce/SKILL.md
statistics.md
```

`veriphy layers agents path --pack <pack>` prints where a pack's files are, to point an agent at them.

## Writing a playbook and a skill

A pack's playbook goes in `agents/<pack>.md`, beside its `pack.yaml`. Write it for an agent that knows nothing of the
field:

- what the pack checks, and which library checks it;
- the `check-<pack>` workflow, and how to run it on a claim;
- each step, with its command, its inputs and the level it grants;
- what to report, and what never to do, such as changing a claim to make it agree.

The generic `/veriphy:check` skill reads the playbook, so most packs need no skill of their own. A pack that does a
longer job, such as reproducing a whole paper, can ship one in `agents/skills/<skill>/SKILL.md`. A skill is a Markdown
file with a `name` and a `description` at its top, the description saying when to use it, followed by the
instructions. The plugin lists each pack's `agents/skills` directory.
