import Mathlib.Analysis.SpecialFunctions.Pow.Real

theorem sqrt_sq_eq_abs' (x : ℝ) : Real.sqrt (x ^ 2) = |x| := Real.sqrt_sq_eq_abs x

/-- A misreading: the square root of x squared is -x. -/
def wrong : Prop := ∀ x : ℝ, 0 ≤ x → Real.sqrt (x ^ 2) = -x
