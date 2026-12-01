---
name: physics
description: Check physics claims with Veriphy's physics pack: the dimensions of a formula with pint, and physical constants against CODATA with SciPy. Follows the check-physics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the physics pack checks.
---

# Check physics claims

Check a formula's dimensions with pint, and a physical constant against its CODATA value as SciPy ships it. This skill
works at layer 4: it drives the `check-physics` workflow of layer 3, which runs the steps of layer 1, and reports from
the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `physics`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[physics]'` and stop.

```yaml
version: 1
packs: [physics]
```

## Method

### Finding the claims

A physics claim this pack checks is a formula, whose two sides must have the same dimensions, or a physical constant,
whose value the source states. Look for displayed equations, and for constants in the text, in tables and in
appendices.

### Turning a claim into inputs

- Write the formula in Python syntax: `×` as `*`, powers as `**`, `√x` as `sqrt(x)`, `π` as `pi`. Keep the source's
  symbols.
- Give every symbol its unit, in pint's notation, with one `--unit` each: `--unit "g=m/s**2"`. Take the units from the
  source's text or its table of symbols. A symbol without a unit is refused, so the check never guesses one.
- For a constant, give its CODATA name, such as `"Newtonian constant of gravitation"`, and the value in CODATA's unit.

### A worked example

The examples' `claims.md` states a pendulum's period as T = 2π √(L g):

```text
veriphy layers step record-claims claims.md --claim pendulum --by <your name>
veriphy layers workflow run check-physics pendulum --formula "T = 2 * pi * sqrt(L * g)" \
  --unit T=s --unit L=m --unit "g=m/s**2"
```

`check-units` refuses it: the left side is a time and the right side a length over a time. The source meant √(L / g),
which a refusal here usually reveals: a misprint, not a physics error. Report it as found, with both dimensions. Check
a constant with the step directly: `veriphy layers step check-constant "Newtonian constant of gravitation" --claimed
6.674e-11 --claim gravitation`.

### Reading the result

- `accepted`: the dimensions agree. That says nothing about the formula's numbers or signs.
- `refused`: the step names both sides' dimensions. Check your units against the source before reporting a misprint.
- `agrees` or `differs` for a constant: the tolerance follows the digits the source gives.

## Layer 3: the workflow

The `check-physics` workflow runs `record-claims`, `check-units`. Work on one claim at a time, named by a short label
such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-physics <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-physics <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-units`

Check that both sides of a formula have the same dimensions, with each symbol's unit.

```text
veriphy layers step check-units <formula> --unit <units>
```

- `<formula>` (required): the formula, in Python syntax: "E = m * c**2"
- `--unit` (required): a symbol and its unit, in pint notation: "c=m/s"; repeat for each

It grants `dimensionally-consistent` when it agrees with the claim.

### `check-constant`

Compare a constant's value, as a source uses it, with CODATA.

```text
veriphy layers step check-constant <name>
```

- `<name>` (required): the CODATA name: "Newtonian constant of gravitation"
- `--claimed` (optional): the value the source uses

It reports evidence, and grants no level.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-units` | `units.dimensions` |
| `check-constant` | `codata.constant` |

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
