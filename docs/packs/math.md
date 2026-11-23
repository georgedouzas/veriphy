# The `math` pack

The `math` pack checks mathematics, and mathematical physics, in Lean 4. A proof counts only when Lean's kernel checks
it. SageMath helps along the way, without being trusted: it samples a statement to catch one that does not say what
was meant, and it finds certificates from which Veriphy builds proofs that Lean then checks. Besides
`veriphy[math]`, the pack needs Lean, from [elan](https://leanprover-community.github.io/get_started.html), and a Lean
project that requires Veriphy's library, as the [math guide](math_guide.md#setting-up-lean) explains.

## Examples

### A first session

A file states two things: a true theorem, and a misreading of it.

```lean
import Mathlib.Analysis.SpecialFunctions.Pow.Real

theorem sqrt_sq_eq_abs' (x : ℝ) : Real.sqrt (x ^ 2) = |x| := Real.sqrt_sq_eq_abs x

/-- A misreading: the square root of x squared is -x. -/
def wrong : Prop := ∀ x : ℝ, 0 ≤ x → Real.sqrt (x ^ 2) = -x
```

Lean checks the file, and records which axioms each declaration uses:

```console
$ veriphy layers step check Claim.lean
check Claim.lean: accepted
  record: .veriphy/runs/check/d9284996….json
```

Lean can't tell whether a statement says what you meant. Sampling it can: Veriphy draws values that satisfy the
hypotheses, and Sage evaluates the statement at each.

```console
$ veriphy layers step sample Claim.lean wrong --informal "the square root of x squared is -x"
sample Claim.lean: counterexample found
  at x = 1: √(x ^ 2) = -x gives 1 and -1
  record: .veriphy/runs/sample/3973e3f4….json

$ veriphy layers step sample Claim.lean sqrt_sq_eq_abs'
sample Claim.lean: agrees
```

A counterexample means the statement, not the proof, is wrong: fix the statement before proving anything.
