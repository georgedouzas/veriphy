# Factorization rewrite

## When to use

- An equality goal `lhs = rhs` where the next step needs the factored form of `lhs`: roots, signs, cancellation.
- It does **not** close the goal: it leaves `factored = rhs` open, so follow it with a tactic (`ring`, a lemma about the
  factors, …).

## Template

Copy it to the project's `.veriphy/certificates/factor_rewrite.sage` (or a more specific name), adapt the lines marked
`EDIT`, keep its `SCRIPT` declaration, and run it with `veriphy certify "<name>.sage"`.

```sage
SCRIPT = {
    'name': 'factor_rewrite',
    'serves': 'certify',
    'technique': 'factorization rewrite',
    'goal': 'lhs = rhs, to continue from the factored form of lhs',
    'description': 'Rewrite lhs to its factored form (certified by ring1). It leaves factored = rhs open, so follow it with a tactic.',
    'inputs': {},
}


def run(goal, inputs):
    assert lhs is not None, 'the goal must be a polynomial equality lhs = rhs'
    unit, factors = QQ(lhs.poly.factor().unit()), list(lhs.poly.factor())
    parts = [f'({polynomial(f, problem)})' + (f' ^ {m}' if m > 1 else '') for f, m in factors]
    factored = ' * '.join(parts) or str(rational(unit))
    if parts and unit != 1:
        factored = f'{rational(unit)} * ({factored})' if unit != -1 else f'-({factored})'
    proof = leaving_goals(tactic(f'refine Eq.trans (show {lhs.text} = {factored} by ring1) ?_'))
    return found(proof)
```

## Worked example

```lean
example (x : ℚ) : x ^ 4 - 1 = (x - 1) * (x + 1) * (x ^ 2 + 1) := by
  veriphy certify "factor_rewrite.sage"
  ring
```

## Failure modes

- **"the goal must be a polynomial equality lhs = rhs":** the goal has no polynomial form. Normalize it first
  (`field_simp`, `push_cast`).
- **The factored form does not help:** factor over QQ only. Irrational factors need a substitution (see
  `calc_derivation`).
