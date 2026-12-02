# Root isolation

## When to use

- The goal locates a real root of an explicit polynomial: `∃! x : ℝ, (a < x ∧ x < b) ∧ p x = 0` (or the existence
  part), or an eigenvalue of an explicit 3 by 3 matrix: `∃ x, (a < x ∧ x < b) ∧ (x • 1 - M).det = 0`.
- Sage isolates the roots (`isolate_roots(p)`: rational intervals with opposite signs at the ends and no critical
  point inside). Lean proves existence by the intermediate value theorem with the endpoint signs, and uniqueness by
  strict monotonicity: the derivative's sign on the interval, which `nlinarith` checks. `eigenvalue_proof` expands
  the determinant into the characteristic polynomial first.

## Template

Copy it to the project's `.veriphy/certificates/root_isolation.sage` (or a more specific name), adapt the lines
marked `EDIT`, keep its `SCRIPT` declaration, and run it with `veriphy certify "<name>.sage"`.

```sage
SCRIPT = {
    'name': 'root_isolation',
    'serves': 'certify',
    'technique': 'isolated real roots by sign changes and monotonicity, and eigenvalues through the characteristic polynomial',
    'goal': '∃! x : ℝ, (a < x ∧ x < b) ∧ p x = 0, or an eigenvalue of an explicit 3 by 3 matrix in an interval',
    'description': 'Sage isolates the roots. Lean applies the intermediate value theorem and strict monotonicity.',
    'inputs': {},
}

POLYNOMIAL = None  # EDIT: the polynomial (Sage), e.g. x**3 - 2*x - 1 with x = polygen(QQ, 'x')
POLYNOMIAL_LEAN = None  # EDIT: the polynomial as the goal writes it in x, e.g. 'x ^ 3 - 2 * x - 1'
INTERVAL = None  # EDIT: (a, b) from the goal, or None to print the isolating intervals and stop


def run(goal, inputs):
    assert POLYNOMIAL is not None, 'Fill in POLYNOMIAL and POLYNOMIAL_LEAN in a copy'
    if INTERVAL is None:
        raise AssertionError(f'isolating intervals: {isolate_roots(POLYNOMIAL)}. State the goal on one and set INTERVAL')
    proof = root_proof(POLYNOMIAL_LEAN, INTERVAL[0], INTERVAL[1], POLYNOMIAL)
    return found(proof)
```

## Worked example

```lean
-- with POLYNOMIAL = x**3 - 2*x - 1, POLYNOMIAL_LEAN = 'x ^ 3 - 2 * x - 1' and INTERVAL = (3/2, 3)
example : ∃! x : ℝ, (3 / 2 < x ∧ x < 3) ∧ x ^ 3 - 2 * x - 1 = 0 := by
  veriphy certify "golden_root.sage"
```

`src/veriphy/packs/math/lean/VeriphyTest/SageRun.lean` also certifies the largest eigenvalue of a symmetric 3 by 3
matrix in `(3, 4)`.

## Failure modes

- **"isolating intervals: …":** the template prints the intervals. State the goal on one and set `INTERVAL`.
- **"do not have opposite signs":** the interval holds no simple root (or an even number of roots). Use an
  interval from `isolate_roots`.
- **"p' vanishes in the interval":** monotonicity fails. Split the interval.
- **`nlinarith` leaves the derivative's sign open:** the derivative is close to zero on the interval. Narrow it.
