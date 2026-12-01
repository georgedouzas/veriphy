---
name: general-relativity
description: Check general relativity claims with Veriphy's general-relativity pack: a metric's curvature with EinsteinPy and SymPy: a vacuum solution, a flat metric, or a claimed Ricci scalar. Follows the check-general-relativity workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the general-relativity pack checks.
---

# Check general relativity claims

Check what a paper claims of a metric's curvature with EinsteinPy and SymPy: that it solves the vacuum equations, that
it is flat, or that its Ricci scalar is a given expression. This skill works at layer 4: it drives the
`check-general-relativity` workflow of layer 3, which runs the steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `general-relativity`, selected
in `veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[general-relativity]'` and stop.

```yaml
version: 1
packs: [general-relativity]
```

## Method

### Finding the claims

A general-relativity claim this pack checks is what a paper says of a metric's curvature: that it solves the vacuum
equations, that it is flat, or that its Ricci scalar is an expression. Look for displayed metrics and the statements
that follow them.

### Turning a claim into inputs

- Give the coordinates in order, separated by spaces: `"t r theta phi"`.
- Give the metric as a SymPy matrix, such as `diag(...)` for a diagonal metric, in those coordinates, with the
  paper's symbols for its constants.
- Give the property: `vacuum`, `flat`, or `"R = <expression>"`.

### A worked example

The examples' `claims.md` says the Schwarzschild metric solves the vacuum equations:

```text
veriphy layers step record-claims claims.md --claim schwarzschild --by <your name>
veriphy layers workflow run check-general-relativity schwarzschild --coordinates "t r theta phi" \
  --metric "diag(-(1 - 2*M/r), 1/(1 - 2*M/r), r**2, r**2*sin(theta)**2)" --property vacuum
```

`check-metric` accepts it.

### Reading the result

- `accepted`: the residual simplified to zero, or vanished at every sampled point when SymPy couldn't simplify it.
  The second is evidence of the `oracle` class, not a proof.
- `refused`: the step names the residual and a point where it isn't zero. Check the metric's signs and powers against
  the paper first.

## Layer 3: the workflow

The `check-general-relativity` workflow runs `record-claims`, `check-metric`. Work on one claim at a time, named by a
short label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-general-relativity <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-general-relativity <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-metric`

Check that a metric solves the vacuum equations, is flat, or has a given Ricci scalar.

```text
veriphy layers step check-metric <coordinates> <metric> <property>
```

- `<coordinates>` (required): the coordinates: 't r theta phi'
- `<metric>` (required): the metric over them, in SymPy: 'diag(-(1 - 2*M/r), 1/(1 - 2*M/r), r**2, r**2*sin(theta)**2)'
- `<property>` (required): what the claim says: 'vacuum', 'flat', or 'R = <expression>'

It grants `curvature-checked` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-metric` | `gr.curvature` |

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
