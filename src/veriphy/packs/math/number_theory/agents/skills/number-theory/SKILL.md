---
name: number-theory
description: Check number theory claims with Veriphy's number-theory pack: factorizations with proven primality, and certified class numbers, with PARI. Follows the check-number-theory workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the number-theory pack checks.
---

# Check number theory claims

Check claims about integers and number fields with PARI: that a factorization is a product of proven primes, and that a
number field has the class number claimed.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [number-theory]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[number-theory]'` and stop.

## The workflow

The `check-number-theory` workflow runs `record-claims`, `check-factorization`. Work on one claim at a time, named by a
short label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-number-theory <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-number-theory <claim>`, with the inputs below as options, runs the remaining steps
   and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-class-number`

Check the class number of the number field a polynomial defines, certified by PARI without GRH.

```
veriphy layers step check-class-number <polynomial> <claimed> --claim <claim>
```

- `<polynomial>` (required): an irreducible polynomial in x: 'x^2 + 5'
- `<claimed>` (required): the class number the claim gives

It grants `oracle-test` when it accepts.

### `check-factorization`

Check a claimed factorization into primes with PARI, proving each factor prime.

```
veriphy layers step check-factorization <number> <claimed> --claim <claim>
```

- `<number>` (required): the integer
- `<claimed>` (required): its factorization: '2^3 * 3 * 5'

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
