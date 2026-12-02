/-
`veriphy certify`: close a goal with whatever proof a Sage script builds.

The goal and every nameable hypothesis are extracted (leniently: anything without
a polynomial form is passed as text) and bound in the script as `problem`, next
to the `veriphy.script` emitters and solvers. The script's `run(goal, inputs)` returns `found(proof)`, a Lean
tactic block. Lean parses and runs that block, and the kernel decides. The block is
emitted as the `Sage-free replacement:` — the script never reaches the committed
proof. Scripts live in the caller's project, under `.veriphy/certificates/`.
-/
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Veriphy.Kit

namespace Veriphy

open Lean Elab Tactic Meta

/-- One error with the script's output, the Lean text it built, and what went wrong with it. -/
private def combined (what : MessageData) (stdout lean : String) : MessageData :=
  let section_ (title body : String) : MessageData :=
    if body.trim.isEmpty then m!"" else m!"\n── {title} ──\n{body.trimRight}"
  m!"veriphy certify: {what}{section_ "script output" stdout}{section_ "Lean text" lean}"

/-- Run `script` on the main goal: build the problem, ask Sage for the proof block, then check and emit it. -/
def sageRunCore (script : String) : TacticM Unit := do
  let (lean, stdout, leavesGoals) ← withLenientProblem fun p => do
    let problem ← p.toJson
    Kit.run "run" (Bridge.run problem script)
  -- one tactic sequence: `(t₁ ⏎ t₂ …)`, every line shifted one column to sit inside the parentheses
  let block := "(" ++ "\n ".intercalate (lean.splitOn "\n") ++ ")"
  let stx ← match Parser.runParserCategory (← getEnv) `tactic block "<veriphy certify>" with
    | .ok stx => pure stx
    | .error e => throwError combined m!"The script's proof does not parse: {e}" stdout lean
  try
    -- inside `veriphy_certified`, so the proof term records that a recipe built it (`#veriphy levels`)
    closeAndEmit (← `(tactic| veriphy_certified $(⟨stx⟩))) (leavesGoals := leavesGoals)
  catch ex =>
    throwError combined m!"The script's proof does not close the goal:\n{ex.toMessageData}" stdout lean

end Veriphy
