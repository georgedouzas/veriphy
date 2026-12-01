---
name: number-theory
description: Check number theory claims with Veriphy's number-theory pack: factorizations with proven primality, and certified class numbers, with PARI. Follows the check-number-theory workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the number-theory pack checks.
---

# Check number theory claims

Check claims about integers and number fields with PARI: that a factorization is a product of proven primes, and that a
number field has the class number claimed. This skill works at layer 4: it drives the `check-number-theory` workflow of
layer 3, which runs the steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `number-theory`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[number-theory]'` and stop.

```yaml
version: 1
packs: [number-theory]
```

## Method

### Finding the claims

A number-theory claim this pack checks is a factorization, or the class number of a number field. Look for stated
factorizations, primality claims, and tables of class numbers.

### Turning a claim into inputs

- Give the number, and its claimed factorization as a product: `"193707721 * 761838257287"`. The step proves each
  factor prime with PARI.
- Give a number field by its defining polynomial in `x`, such as `"x^2 + 23"`, and the claimed class number.

### A worked example

The examples' `claims.md` repeats Cole's factorization of 2⁶⁷ − 1:

```text
veriphy layers step record-claims claims.md --claim mersenne-67 --by <your name>
veriphy layers workflow run check-number-theory mersenne-67 --number 147573952589676412927 \
  --claimed "193707721 * 761838257287"
```

`check-factorization` accepts it. The class number of ℚ(√−23) is 3, so
`veriphy layers step check-class-number "x^2 + 23" 1 --claim class-number-23` refuses the claim of 1.

### Reading the result

- `accepted`: the product is the number, and every factor is proven prime.
- `refused`: the step says why: the product differs, or a factor isn't prime.
- `undecided` for a class number: PARI couldn't certify it, which is not a refusal.

## Layer 3: the workflow

The `check-number-theory` workflow runs `record-claims`, `check-factorization`. Work on one claim at a time, named by a
short label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-number-theory <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-number-theory <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-factorization`

Check a claimed factorization into primes with PARI, proving each factor prime.

```text
veriphy layers step check-factorization <number> <claimed>
```

- `<number>` (required): the integer
- `<claimed>` (required): its factorization: '2^3 * 3 * 5'

It grants `oracle-test` when it agrees with the claim.

### `check-class-number`

Check the class number of the number field a polynomial defines, certified by PARI without GRH.

```text
veriphy layers step check-class-number <polynomial> <claimed>
```

- `<polynomial>` (required): an irreducible polynomial in x: 'x^2 + 5'
- `<claimed>` (required): the class number the claim gives

It grants `oracle-test` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-factorization` | `pari.factorization` |
| `check-class-number` | `pari.class-number` |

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
