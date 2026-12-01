---
name: ontology
description: Check a source as a claim graph with Veriphy's ontology pack: a source's claims as a graph, with what each rests on, the conventions it assumes, and reasoning checked by oo-horn. Follows the check-ontology workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the ontology pack checks.
---

# Check a source as a claim graph

Write a source's claims down as a graph: what each claim states, which claims it uses, and which conventions it assumes.
Then let the reasoner work out what follows, with `oo-horn` checking every derivation, and report clashes and each
claim's effective level. This skill works at layer 4: it drives the `check-ontology` workflow of layer 3, which runs the
steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `ontology`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[ontology]'` and stop.

```yaml
version: 1
packs: [ontology]
```

## Method

### Finding the claims

This pack checks how a source's claims fit together, in any field. Read the source and list its claims: each result,
estimate or theorem it states, which earlier claims each one uses, and the choices each one assumes, such as how a
quantity is measured or which sign convention it follows. Note where the source states each.

### Turning claims into a graph

- Write them in Turtle to `.veriphy/graph/sources/<source>.agent.ttl`. Each claim is a `vp:Claim` with its
  `vp:statement` and `vp:statedIn`. `vp:uses` names the claims it relies on, and `vp:assumes` the conventions.
- Each choice is a `vp:Convention`. Choices of one aspect share a `vp:conventionFor`, and exclude each other.
- Each construct is a `vp:Concept`, linked with `owl:sameAs` to the field's thesaurus or ontology.
- Write only `.agent.ttl` files. Confirming a triple is the user's act, with `veriphy layers claims confirm`.

### A worked example

The examples hold chapter 3's claims in `chapter3.agent.ttl`. In place in the graph:

```text
veriphy layers step record-claims claims.md --claim chapter3 --by <your name>
veriphy layers workflow run check-ontology chapter3 --thesaurus thesaurus.ttl
veriphy layers claims excludes
veriphy layers claims clashes
```

The workflow validates the graph, checks its concepts and reasons. `excludes` proposes that the two measures of trust
exclude each other, and once the user confirms it, `clashes` reports the policy claim that rests on both.

### Reading the result

- `entailed`: `oo-horn` accepted every derivation. Report conclusions with this word, or as `unchecked`.
- A clash is a finding about the source, not an error of the graph.
- Finding no clash is the reasoner's result, not a checked conclusion: never report it as checked.

## Layer 3: the workflow

The `check-ontology` workflow runs `record-claims`, `validate`, `check-concepts`, `reason`. Work on one claim at a time,
named by a short label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-ontology <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-ontology <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `validate`

Check that the extracted claims are complete, against the shapes.

```text
veriphy layers step validate
```


It reports evidence, and grants no level.

### `check-concepts`

Check that every construct the claims use is a concept of a vocabulary: a SKOS thesaurus, or an ontology.

```text
veriphy layers step check-concepts <thesaurus>
```

- `<thesaurus>` (required): the vocabulary: SKOS in Turtle (.ttl), or an OBO or OWL ontology

It reports evidence, and grants no level.

### `reason`

Derive what the claims establish, and have oo-horn check the derivation.

```text
veriphy layers step reason
```


It reports evidence, and grants no level.

### `appendix`

Write the verification appendix of a source: each claim with its level and what caps it.

```text
veriphy layers step appendix <source>
```

- `<source>` (required): source
- `--format` (optional): format

It reports evidence, and grants no level.

## Layer 0: the primitives

The pack's steps are written in Python and call its primitives themselves. `veriphy layers primitive list` names the
primitives of the workspace, and `veriphy layers primitive describe <primitive>` shows one.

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
