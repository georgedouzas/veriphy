---
name: particle-physics
description: Check particle physics claims with Veriphy's particle-physics pack: flavour observables with flavio, running Wilson coefficients with wilson, and PDG values with particle. Follows the check-particle-physics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the particle-physics pack checks.
---

# Check particle physics claims

Check flavour physics claims: recompute a prediction with flavio, run a Wilson coefficient to another scale with wilson,
and read particle properties from the PDG tables with particle.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [particle-physics]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[particle-physics]'` and stop.

## The workflow

The `check-particle-physics` workflow runs `record-claims`, `check-pdg`, `check-prediction`. Work on one claim at a
time, named by a short label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-particle-physics <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-particle-physics <claim>`, with the inputs below as options, runs the remaining
   steps and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-pdg`

Compare a particle's mass (MeV), width (MeV) or lifetime (ns) with the PDG's.

```
veriphy layers step check-pdg <particle> <property> <claimed> --claim <claim>
```

- `<particle>` (required): the particle's PDG name or number: 'B(s)0', 'mu-', 531
- `<property>` (required): mass, width or lifetime
- `<claimed>` (required): the value the source uses, as reported
- `--uncertainty` (optional): the source's uncertainty on it
- `--sigmas` (optional): how many combined uncertainties the claim may differ by (default: 2)

It reports evidence and grants no level.

### `check-prediction`

Recompute an observable's prediction with flavio, in the Standard Model or with new-physics coefficients, and compare
the claim with it.

```
veriphy layers step check-prediction <observable> <claimed> --claim <claim>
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

It grants `prediction-recomputed` when it accepts.

### `run-coefficients`

Run Wilson coefficients to another scale with wilson, matching between theories, and compare one with the claim.

```
veriphy layers step run-coefficients <coefficient> <to_scale> --coefficient <coefficients> --claim <claim>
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

It grants `prediction-recomputed` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
