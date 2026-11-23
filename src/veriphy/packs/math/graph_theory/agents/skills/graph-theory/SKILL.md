---
name: graph-theory
description: Check graph theory claims with Veriphy's graph-theory pack: a graph's invariants, with Sage's graph library. Follows the check-graph-theory workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the graph-theory pack checks.
---

# Check graph theory claims

Check claims about a graph's invariants with Sage's graph library: its chromatic number, girth, diameter, automorphisms,
and properties such as planar or Hamiltonian.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [graph-theory]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[graph-theory]'` and stop.

## The workflow

The `check-graph-theory` workflow runs `record-claims`, `check-graph`. Work on one claim at a time, named by a short
label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-graph-theory <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-graph-theory <claim>`, with the inputs below as options, runs the remaining steps
   and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-graph`

Check a graph invariant with Sage: chromatic number, girth, diameter, automorphisms, planarity and more.

```
veriphy layers step check-graph <graph> <property> <claimed> --claim <claim>
```

- `<graph>` (required): the graph, in graph6 or as a Sage constructor: 'PetersenGraph()', 'CompleteGraph(5)'
- `<property>` (required): vertices, edges, chromatic-number, clique-number, independence-number, girth, diameter,
  automorphisms, planar, hamiltonian or bipartite
- `<claimed>` (required): the value the claim gives

It grants `oracle-test` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
