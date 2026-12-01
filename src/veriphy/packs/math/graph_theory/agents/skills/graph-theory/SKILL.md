---
name: graph-theory
description: Check graph theory claims with Veriphy's graph-theory pack: a graph's invariants, with Sage's graph library. Follows the check-graph-theory workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the graph-theory pack checks.
---

# Check graph theory claims

Check claims about a graph's invariants with Sage's graph library: its chromatic number, girth, diameter, automorphisms,
and properties such as planar or Hamiltonian. This skill works at layer 4: it drives the `check-graph-theory` workflow
of layer 3, which runs the steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `graph-theory`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[graph-theory]'` and stop.

```yaml
version: 1
packs: [graph-theory]
```

## Method

### Finding the claims

A graph-theory claim this pack checks is an invariant of a graph: its chromatic number, girth, diameter, number of
automorphisms, or whether it is planar, bipartite or Hamiltonian. Look for named graphs and the invariants stated of
them.

### Turning a claim into inputs

- Give the graph as Sage constructs it, such as `"PetersenGraph()"`, or in graph6 format for any other graph.
- Give the property and the claimed value: `chromatic-number 3`, `hamiltonian true`.

### A worked example

The examples' `claims.md` says the Petersen graph has chromatic number 3:

```text
veriphy layers step record-claims claims.md --claim petersen-chromatic --by <your name>
veriphy layers workflow run check-graph-theory petersen-chromatic --graph "PetersenGraph()" \
  --property chromatic-number --claimed 3
```

`check-graph` accepts it. Claiming it is Hamiltonian is refused: it is not.

### Reading the result

- `accepted`: Sage computes the claimed value.
- `refused`: the step says what Sage found. For a graph named in words, check you built the graph the source means.

## Layer 3: the workflow

The `check-graph-theory` workflow runs `record-claims`, `check-graph`. Work on one claim at a time, named by a short
label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-graph-theory <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-graph-theory <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-graph`

Check a graph invariant with Sage: chromatic number, girth, diameter, automorphisms, planarity and more.

```text
veriphy layers step check-graph <graph> <property> <claimed>
```

- `<graph>` (required): the graph, in graph6 or as a Sage constructor: 'PetersenGraph()', 'CompleteGraph(5)'
- `<property>` (required): vertices, edges, chromatic-number, clique-number, independence-number, girth, diameter,
automorphisms, planar, hamiltonian or bipartite
- `<claimed>` (required): the value the claim gives

It grants `oracle-test` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-graph` | `sage.graph` |

## Layer 2: the claims

`veriphy layers claims list` prints each claim the records name, with its highest level and that level's trust class.
Report from it, not from memory. If the workspace also selects the `ontology` pack, `veriphy layers claims levels` shows
how far each claim is verified once the claims it rests on count, and `veriphy layers claims clashes` the claims resting
on conventions that exclude each other.

For each claim, report:

- the claim and where the source states it;
- each step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the
  claim says;
- the level with its trust class, as `claims list` prints it;
- the records' paths, from the steps' output.

## Rules

- Never change a claim, a number or an input to make a check agree. A check that differs is a finding: report both
  values.
- Never call a claim true or proved unless its level is of the `kernel` class.
- Never write in `.veriphy/runs/`: the steps write the records.
