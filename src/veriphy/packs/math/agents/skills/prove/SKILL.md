---
name: prove
description: Produce a machine-verified Lean proof of a physics or math statement the user supplies — formal Lean, an informal statement to formalize first, or a backlog item from a repo the user provides. Uses mathlib tactics plus certificates it builds with Veriphy's `veriphy certify` tactic and recipes (Sage untrusted, kernel-checked), validates statements numerically before proving, and reports proved / blocked / statement-suspect back to the user. Use when asked to prove, verify, or formalize a statement.
---

# Prove a statement in Lean

Agent-agnostic instructions (the spec-kit pattern: logic lives here, and per-agent
adapters in `.claude/skills/`, `.cursor/commands/`, etc. just point at this file).

Veriphy is a tool, not a campaign: the **caller supplies the target** — a Lean
statement to prove, an informal statement to formalize and prove, or a repo +
backlog item (e.g. a Physlib `informal_lemma`). The caller also owns the
outcome: this playbook ends by *reporting*, never by opening PRs, keeping
score, or committing to the target repo beyond what the caller asked for.

Paths in this playbook are relative to its directory, which `veriphy layers agents path` prints. The
playbooks ship with the installed `veriphy` package, at the version of its toolkit.

## Workspace

Check the workspace once per session: `veriphy pack list` lists `math`, selected in `veriphy.yaml`, and
`veriphy config check` passes. If it names a missing module, ask the user to run `pip install 'veriphy[math]'` and
stop.

Verify the installation once per session: Sage answers
`veriphy layers primitive run sage.ping --input empty.json` (with `{}` in `empty.json`), and
the Lean workspace you prove in requires Veriphy and builds. If either fails,
walk the user through the README's install section instead of proceeding.

## Method

### Preconditions

- The Lean workspace requires Veriphy and builds (`lake build`).
- If the statement refers to another library's definitions, the caller has
  provided that library (checked out and building), and a workspace exists
  whose lakefile requires both it and Veriphy. Create one if needed. It is
  disposable.
- Sage answers: `veriphy layers primitive run sage.ping --input empty.json`, with `{}` in
  `empty.json` (if it fails: `pip install 'veriphy[math]'`).

### Loop

1. **Formalize the statement** (skip if the caller gave formal Lean). Mimic
   the target file's local conventions. When the statement is a claim of the
   workspace's research claim graph, first print its context with
   `veriphy layers claims slice <source> <label>` and state it under
   the conventions and Lean definitions the slice names. Then run BOTH lie
   detectors:
   - *Round-trip*: informalize your formal statement back to English. Compare
     with the original. Any semantic drift → redo.
   - *Meaning check*: state the claim in a file (as a `theorem … := sorry`, or
     a `def c : Prop := …`) and run
     `veriphy layers step sample <file> <declaration> --informal "<your English reading>"`.
     It evaluates the statement at seeded values satisfying its hypotheses,
     exactly or by intervals, after trying an equation symbolically, and
     records the outcome under `.veriphy/runs/meaning/`. The file must
     elaborate, so fix its errors first as in step 2:
     - `agrees`: go on. It is evidence, not a level. A note naming a domain
       condition (`x ≠ 0`) means Lean's junk values there went untested. Make
       sure the claim does not rely on them.
     - `counterexample` (exit status 1): your formalization, or the original
       claim, is wrong at the values it names. Fix the formalization and run
       again, or stop and report `statement-suspect` with the record's path.
     - `undecided` (exit status 3): the reason names what blocked it, such as
       a hypothesis no drawn value satisfies (`x = π`). Give values with
       `--points '[{"x": "pi"}]'`, or say in the report that the statement was
       not tested.
     `#veriphy sample c` runs the same check inside Lean.

2. **Compile-fix.** Iterate on compiler errors until the statement type-checks
   with `sorry` as the proof. Use LSP/REPL/`lake build` feedback, never guess
   blind.

3. **Prove.** In order of cheapness:
   a. `simp` / `norm_num` / `positivity` / `nlinarith` / `fun_prop` / `gcongr`
   b. premise search (loogle, LeanSearch, `exact?`) for the missing lemma
   c. build a certificate: isolate the computational core (polynomial
      identity, inequality, closed-form sum, root, linear system, witness,
      matrix identity) and build its proof with `veriphy certify`, following
      the `certify` skill. Prove the glue yourself. Veriphy ships no
      ready-made certificates. You create each one from the recipes, reusing
      what the project already has:
      - first `veriphy pack math certificates list` in the project, and
        adapt a saved script whose `goal` matches,
      - otherwise pick a recipe from the index below, copy its template into
        the project's `.veriphy/certificates/`, adapt it, and run it.

      | goal shape | recipe |
      |---|---|
      | `a = b` from equality hypotheses | `ideal_membership` |
      | `False`, `a ≤ b`, `a < b` linear in the hypotheses | `farkas` |
      | `0 ≤ p`, `p` polynomial | `sos` |
      | polynomial inequality needing products or squares | `hint_search` |
      | `lhs = rhs` where the factored `lhs` helps | `factor_rewrite` |
      | `∃ x₁ … xₙ, …` with rational values | `witness` |
      | `∑ k ∈ Finset.range n, f k = F n` | `sum_induction` |
      | long manipulation through intermediate forms | `calc_derivation` |
      | easy on each side of a condition | `case_split` |
      | identity between explicit matrices | `matrix_identity` |
      | `lhs ≤ rhs` with divisions (rational functions) | `rational_inequality` |
      | identity of `exp`, `log`, `sqrt`, `sin`, `cos` by named lemmas | `transcendental_rewrite` |
      | `!![…]` identity, `det` or `trace` written in the goal | `matrix_from_goal` |
      | `deriv (fun x => f x) a = v` with an explicit `f` | `derivative` |
      | ODE in `deriv x`, `x` given by `hx : x = fun s => …` or asked for by `∃ x` | `ode_solution` |
      | bracket relations, Casimirs, Cartan-matrix facts of explicit matrices | `lie_structure` |
      | representations, decompositions, branching, Clebsch-Gordan | `representation` |
      | `False` from nonlinear polynomial hypotheses, or `p = 0` from `pᵏ` in the ideal | `infeasibility` |
      | `Nat.Prime p` for a large explicit `p` | `primality` |
      | Smith or Jordan form, diagonalization of an explicit matrix | `matrix_normal_form` |
      | `NormedSpace.exp` of an explicit matrix (nilpotent, diagonalizable) | `matrix_exponential` |
      | commutators of explicit or differential operators, or gamma-matrix identities | `operator_identity` |
      | Christoffel symbols, Killing vectors, exact forms, contractions in coordinates | `coordinate_geometry` |
      | hypergeometric sums (binomials, factorials): WZ pairs, Gosper | `wz_certificate` |
      | closed forms of linear recurrences | `recurrence` |
      | rational bounds on `exp`, `log`, `sin`, `cos`, `π` at explicit points | `certified_bound` |
      | a real root or eigenvalue in an explicit interval | `root_isolation` |
      | `∫ x in a..b, f x = v` with an elementary antiderivative | `definite_integral` |
      | `LinearIndependent K v`, its negation, spans equal to spans or kernels | `independence` |
      | `Matrix.rank A = r` and its bounds, for an explicit matrix | `matrix_rank` |
      | `Module.finrank K V = n` for spans, intersections, kernels, product spaces | `dimension` |
      | `¬ ∃ f : V →ₗ[K] W, …`: a map that is not linear or bilinear | `nonlinearity` |
      | the signature of an explicit symmetric matrix (`Veriphy.Linear.HasSignature`) | `signature` |
      | no certificate is feasible: test the claim at instances (`#veriphy test`) | `test_fallback` |
      | fusion or braided fusion data (pentagons, hexagons, gauges), naturality of an intertwiner | `fusion_category` |
      | graded brackets, super-Jacobi (`sl(m\|n)`, `osp`, `D(2,1;α)`, `G(3)`, `F(4)`) | `lie_superalgebra` |

      Recipes are in `recipes/<name>.md`. Read only the one you use.

      Recipes for one library live in `recipes/<library>/` and apply
      only when that library's pack is active (`#veriphy translations` lists the
      active namespaces). They use the library's own definitions and sign
      conventions, recorded in its pack.

      | library | goal shape | recipe |
      |---|---|---|
      | Physlib | an explicit matrix `∈ lorentzAlgebra` | `physlib/lorentz_algebra` |
      | Physlib | a commutator of ladder operators, positions and momenta | `physlib/ladder_operators` |

      Save a script that closed its goal into the project's `.veriphy/certificates/`,
      with its header, so the next similar goal reuses it.
   d. oracle: when stuck on *what the proof even is* — solving an equation
      system (a kernel computation, an equilibrium, a change of variables),
      finding the case split, locating the closed form — ask the bridge's
      advisory methods (`solve`, `symbolic_check`, `matrix_check`). When the
      exploration is session-shaped rather than query-shaped — deriving
      representation matrices, testing a decomposition scheme on random
      samples, generating Lean-ready tables — send a whole derivation script
      through `run_script` and read back its structured `results`. All of it
      is UNTRUSTED guidance: never transcribe it into the proof. Re-prove in
      Lean whatever you take from it.
   e. recursion: if a sub-lemma is missing, prove it first (lemmas only —
      never invent definitions, but flag those to the caller).
   Budget: stop after ~30 min wall clock or 3 decomposition attempts.

4. **Verify.** `lake build` from clean. Zero `sorry`. The final proof must not
   invoke Sage — commit only the `Try this:` replacements `veriphy certify` emits.

5. **Report to the caller** — one of:
   - `proved`: the verified Lean proof (file/diff), noting which recipes and
     saved scripts were used, if any.
   - `blocked-library-gap`: the statement needs theory that doesn't exist yet
     (name precisely what).
   - `blocked-missing-building-block`: the proof needs a Sage computation or
     a Lean emitter that the toolkit lacks, so no `veriphy certify` script can build
     it. Name the missing primitive or emitter, and the certificate it would
     produce.
   - `statement-suspect`: the meaning check found a counterexample (give it,
     and the path of its record under `.veriphy/runs/meaning/`).
   - `tested`: no certificate is feasible (recipe selection failed, or the claim is
     in every dimension, space or function), the proof is a mathlib proof (or none, for a stated
     proposition), and `#veriphy test` checked the claim at instances: give the level, `kernel-test` or
     `oracle-test`, and the instance counts. Never report a test as `proved` by Veriphy.

   What to do with the result — commit, PR, record-keeping — is the caller's
   decision, not this playbook's.

## Layer 3: the workflow

```text
veriphy layers workflow next check-math <file>
veriphy layers step record-statement <file> --by <your name>
veriphy layers workflow run check-math <file> --declaration <name>
veriphy layers step record-proof <file> --by <your name>
```

`check-math` runs `record-statement`, `sample`, `check`, `record-proof` and `check` again. Take no step it did not name.

## Layer 1: the steps

- `veriphy layers step sample <file> <declaration> --informal "<your reading>"` tests the statement at values meeting
  its hypotheses.
- `veriphy layers step check <file>` has Lean check the file, and records each declaration's axioms.
- `veriphy layers step levels <module>` records the level Lean reads for each declaration.

## Layer 0: the primitives

The steps run `sample` (`lean.serialize` and `sage.sample`), `lean.check` and `lean.levels`. In a proof, the
`veriphy certify` tactic runs the `certify` primitive: `veriphy layers primitive describe certify` shows its parts.

## Layer 2: the claims

`veriphy layers claims list` gives each claim's level. With the `ontology` pack, `veriphy layers claims slice <source>
<claim>` gives the conventions a claim assumes, and `veriphy layers claims levels` its effective level.

## Rules

- The user supplies the target and owns the outcome. Never open PRs, commit to
  target repos beyond what was asked, or keep score anywhere.
- Never invent a *definition*. Flag it to the user and stop.
- When the claim is in the workspace's research claim graph, state it under the
  conventions its slice names (`veriphy layers claims slice <source> <label>`).
- The final proof must contain no `sorry` and no live Sage call — only the
  Sage-free `Try this:` replacements `veriphy certify` emits.
- Certificate scripts go in the project's `.veriphy/certificates/`, never in Veriphy.
- A failure is a report (`blocked-library-gap` / `blocked-missing-building-block` /
  `statement-suspect`), stated precisely, not a silent stop.
- Recipe selection runs first. Only when no certificate is feasible does `#veriphy test` check the claim,
  and the report names its level (`tested`, with `kernel-test` or `oracle-test`), never `proved`.
