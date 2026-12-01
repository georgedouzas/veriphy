---
name: particle-physics
description: Check particle physics claims with Veriphy's particle-physics pack: flavour observables with flavio, running Wilson coefficients with wilson, and PDG values with particle. Follows the check-particle-physics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the particle-physics pack checks.
---

# Check particle physics claims

Check flavour physics claims: recompute a prediction with flavio, run a Wilson coefficient to another scale with wilson,
and read particle properties from the PDG tables with particle. This skill works at layer 4: it drives the
`check-particle-physics` workflow of layer 3, which runs the steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `particle-physics`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[particle-physics]'` and stop.

```yaml
version: 1
packs: [particle-physics]
```

## Method

### Finding the claims

A particle-physics claim this pack checks is a flavour prediction, a Wilson coefficient run to another scale, or a
particle property from the PDG. Look in the results, in the predictions tables, and in the inputs a paper takes from
the PDG.

### Turning a claim into inputs

- Name an observable as flavio does, such as `"BR(Bs->mumu)"`, and give the predicted value with its uncertainty.
- For a prediction beyond the Standard Model, give each Wilson coefficient with `--coefficient <name>=<value>`, in
  the basis the source uses.
- For a running coefficient, give the target coefficient, the scale to run to, and the starting coefficients.
- Name a particle as the `particle` package does, such as `"B(s)0"`, and give its property and value.

### A worked example

The examples' `claims.md` says that in the Standard Model, BR(Bs → μμ) = (3.66 ± 0.14) × 10⁻⁹:

```text
veriphy layers step record-claims claims.md --claim bs-mumu-sm --by <your name>
veriphy layers workflow run check-particle-physics bs-mumu-sm --observable "BR(Bs->mumu)" --claimed 3.66e-9 \
  --uncertainty 0.14e-9
```

`check-prediction` agrees. Check a PDG value with the step directly:
`veriphy layers step check-pdg "B(s)0" mass 5366.9 --claim bs-mass`.

### Reading the result

- `agrees`: flavio's prediction lies within the combined uncertainty of the claim.
- `differs`: check the inputs the paper took, such as CKM elements and form factors, before calling it an error:
  predictions move with their inputs.

## Layer 3: the workflow

The `check-particle-physics` workflow runs `record-claims`, `check-pdg`, `check-prediction`. Work on one claim at a
time, named by a short label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-particle-physics <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-particle-physics <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-pdg`

Compare a particle's mass (MeV), width (MeV) or lifetime (ns) with the PDG's.

```text
veriphy layers step check-pdg <particle> <property> <claimed>
```

- `<particle>` (required): the particle's PDG name or number: 'B(s)0', 'mu-', 531
- `<property>` (required): mass, width or lifetime
- `<claimed>` (required): the value the source uses, as reported
- `--uncertainty` (optional): the source's uncertainty on it
- `--sigmas` (optional): how many combined uncertainties the claim may differ by (default: 2)

It reports evidence, and grants no level.

### `check-prediction`

Recompute an observable's prediction with flavio, in the Standard Model or with new-physics coefficients, and compare
the claim with it.

```text
veriphy layers step check-prediction <observable> <claimed>
```

- `<observable>` (required): flavio's name for the observable: 'BR(Bs->mumu)'
- `<claimed>` (required): the predicted value the source gives, as reported: 3.66e-9
- `--uncertainty` (optional): the source's uncertainty on it
- `--sigmas` (optional): how many combined uncertainties the claim may differ by (default: 2)
- `--arguments` (optional): the observable's arguments, such as a q2 bin: 1.1,6
- `--coefficient` (optional): a new-physics Wilson coefficient: C10_bsmumu=-1; repeat for each
- `--scale` (optional): the scale of the coefficients, in GeV (default: 4.8)
- `--eft` (optional): the effective theory of the coefficients (default: WET)
- `--basis` (optional): their basis (default: flavio)

It grants `prediction-recomputed` when it agrees with the claim.

### `run-coefficients`

Run Wilson coefficients to another scale with wilson, matching between theories, and compare one with the claim.

```text
veriphy layers step run-coefficients <coefficient> <to_scale> --coefficient <coefficients>
```

- `<coefficient>` (required): the coefficient the claim is about, at the new scale: C9_bsmumu
- `<to_scale>` (required): the new scale, in GeV
- `--coefficient` (required): a coefficient at the starting scale: lq1_2223=1e-8; repeat for each
- `--scale` (optional): the starting scale, in GeV (default: 1000)
- `--eft` (optional): the starting theory: SMEFT (default) or WET
- `--basis` (optional): the starting basis: Warsaw (default), flavio, JMS
- `--to-eft` (optional): the theory at the new scale (default: the same)
- `--to-basis` (optional): the basis at the new scale (default: the same)
- `--claimed` (optional): the coefficient's real part the source gives

It grants `prediction-recomputed` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-pdg` | `pdg.property` |
| `check-prediction` | `flavio.prediction` |
| `run-coefficients` | `wilson.run` |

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
