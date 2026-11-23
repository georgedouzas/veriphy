---
name: ontology
description: Check a source as a claim graph with Veriphy's ontology pack: a source's claims as a graph, with what each rests on, the conventions it assumes, and reasoning checked by oo-horn. Follows the check-ontology workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the ontology pack checks.
---

# Check a source as a claim graph

Write a source's claims down as a graph: what each claim states, which claims it uses, and which conventions it assumes.
Then let the reasoner work out what follows, with `oo-horn` checking every derivation, and report clashes and each
claim's effective level.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [ontology]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[ontology]'` and stop.

## The workflow

The `check-ontology` workflow runs `record-claims`, `validate`, `check-concepts`, `reason`. Work on one claim at a time,
named by a short label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-ontology <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-ontology <claim>`, with the inputs below as options, runs the remaining steps and
   records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `appendix`

Write the verification appendix of a source: each claim with its level and what caps it.

```
veriphy layers step appendix <source> --claim <claim>
```

- `<source>` (required): source
- `--format` (optional): format

It reports evidence and grants no level.

### `check-concepts`

Check that every construct the claims use is a concept of a vocabulary: a SKOS thesaurus, or an ontology.

```
veriphy layers step check-concepts <thesaurus> --claim <claim>
```

- `<thesaurus>` (required): the vocabulary: SKOS in Turtle (.ttl), or an OBO or OWL ontology

It reports evidence and grants no level.

### `reason`

Derive what the claims establish, and have oo-horn check the derivation.

```
veriphy layers step reason --claim <claim>
```


It reports evidence and grants no level.

### `validate`

Check that the extracted claims are complete, against the shapes.

```
veriphy layers step validate --claim <claim>
```


It reports evidence and grants no level.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
