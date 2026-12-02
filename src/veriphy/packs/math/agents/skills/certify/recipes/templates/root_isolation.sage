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
