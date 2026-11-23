---
name: research
description: Verify a research source (a LaTeX or Markdown draft, a chapter or a paper) with Veriphy's research claim graph — extract its claims, conventions and dependencies, triage them, prove or test them with their graph slices as context, export the Lean results, and report every claim's effective verification level, clashes and suspects in a verification appendix, with each graph conclusion checked by the Lean checker oo-horn. Use when asked to verify, check or audit a paper, a chapter or a set of results as a whole.
---

# Verify a research source with the claim graph

Agent-agnostic instructions. The Claude Code skill, `skills/research/` beside this file, points at it.

The caller supplies one source: a LaTeX or Markdown draft, a chapter, or a paper, and the workspace it belongs to.
The playbook records the source's claims in the research claim graph, proves or tests what it can, and ends by
reporting the verification of every claim. What happens to the report is the caller's decision.

Paths in this playbook are relative to its directory, which `veriphy layers agents path` prints. The
playbooks ship with the installed `veriphy` package, at the version of its toolkit.

## Setup

The claim graph is the `ontology` pack: the workspace's `veriphy.yaml` lists it in
`packs`, with `math` for the claims proved in Lean. The first `reason` sets up the
reasoner and the checker by itself and says so, which takes minutes where the
checker is built.

Sequence the work with the `verify-paper` workflow: `veriphy layers workflow next verify-paper <source>` names the next step, and
`veriphy layers workflow run verify-paper <source>` runs the steps that are not yours until it needs you.

## Preconditions

- The claim graph comes with every install. The first `reason` sets up the reasoner and the checker by itself and says
  so. When `VERIPHY_GRAPH_SETUP=off` forbids that, run
  `veriphy layers claims checker build` first.
- The workspace is a Lean workspace that requires Veriphy. Every graph command runs from inside it.
- Only step 4 needs Sage. Without a checker the playbook still runs, and every graph result is reported `unchecked`.

## Loop

1. **Extract.** Follow `extraction.md`, beside this file. Write the source's claims, conventions, concepts and
   dependencies to `.veriphy/graph/sources/<source>.agent.ttl`. Never write to a `.human.ttl` file: those are the
   caller's.

2. **Validate.** Run `veriphy layers step validate` and fix every violation in the agent file. The SHACL
   report is a measurement, so a clean report means the file is complete, not that it is right.

3. **Triage.** Follow `triage.md`, beside this file. Record each claim's group with `vp:triage`. Do not try to prove a
   `suspect` claim.

4. **Prove.** For each claim in the `recipe`, `test` or `formalize` group, in dependency order (a claim after the
   claims it uses):
   1. Print its context: `veriphy layers claims slice <source> <label>`. The slice names the conventions
      the
      claim assumes and the Lean definitions that realize them. State the claim in Lean under exactly those
      definitions. If the command refuses the slice, report the lost consequences to the caller and stop on this
      claim.
   2. Follow the `prove` skill (and the `certify` skill for certificates) to prove it, or `#veriphy test` it when no
      certificate is feasible.
   3. Link it: add `vp:formalizedBy <urn:veriphy:lean:<Lean name>>` to the claim in the agent file.

5. **Export.** In a Lean file of the workspace, run `#veriphy export <prefix>` for the prefix of the new declarations.
   It writes `.veriphy/graph/lean/<prefix>.nt` with the levels and dependencies Lean knows.

6. **Reason and report.** Run, in order:
   - `veriphy layers step reason`, which must print `verdict: entailed`, else report the status;
   - `veriphy layers claims excludes` and show the proposals to the caller, who confirms them with
     `--confirm`;
   - `veriphy layers claims clashes`;
   - `veriphy layers claims levels --source <source>`;
   - `veriphy layers step appendix <source> --format latex` (or `markdown`).

7. **Report to the caller.** Give the appendix path and, per claim, its group and effective level. Name every clash,
   every `suspect` claim with its counterexample, and every claim capped below its own level with the claim that caps
   it. Say whether the run was checked. Never report a claim as proved when its effective level is below
   `lean-proof`, and never call an unchecked result checked.

## Rules

- The agent writes only `.agent.ttl` files. Confirming an assertion, which moves it to the `.human.ttl` file, is the
  caller's act through `veriphy layers claims confirm`.
- A graph conclusion is reported with the checker's verdict word, or as `unchecked`. The absence of a clash is never
  reported as checked.
- `formalizedBy` claims that the Lean statement says what the prose says. Make that claim only after the round-trip
  check of the `prove` skill step 1.

## Hard rules

- Write only `.agent.ttl` files. Confirming an assertion is the user's act.
- Report a graph conclusion with the checker's verdict word, or as `unchecked`.
  Never report the absence of a clash as checked.
- Never report a claim as proved when its effective level is below `lean-proof`.
