---
name: general-relativity
description: Check general relativity claims with Veriphy's general-relativity pack: a metric's curvature with EinsteinPy and SymPy: a vacuum solution, a flat metric, or a claimed Ricci scalar. Follows the check-general-relativity workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the general-relativity pack checks.
---

# Check general relativity claims

Check what a paper claims of a metric's curvature with EinsteinPy and SymPy: that it solves the vacuum equations, that
it is flat, or that its Ricci scalar is a given expression.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [general-relativity]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[general-relativity]'` and stop.

## The workflow

The `check-general-relativity` workflow runs `record-claims`, `check-metric`. Work on one claim at a time, named by a
short label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-general-relativity <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-general-relativity <claim>`, with the inputs below as options, runs the remaining
   steps and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-metric`

Check that a metric solves the vacuum equations, is flat, or has a given Ricci scalar.

```
veriphy layers step check-metric <coordinates> <metric> <property> --claim <claim>
```

- `<coordinates>` (required): the coordinates: 't r theta phi'
- `<metric>` (required): the metric over them, in SymPy: 'diag(-(1 - 2*M/r), 1/(1 - 2*M/r), r**2, r**2*sin(theta)**2)'
- `<property>` (required): what the claim says: 'vacuum', 'flat', or 'R = <expression>'

It grants `curvature-checked` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
