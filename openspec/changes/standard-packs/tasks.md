## 1. Core

- [x] 1.1 No default pack: `DEFAULT`, `DEFAULT_PACKS`, `installed()`, and the docstrings that name `math`
- [x] 1.2 The install gate in `_find_pack`; `description` and `install` in the pack schema; `pack list` shows the description
- [x] 1.3 Layer mounts: `layer:` in `commands`, the `LayerGroup` wrapper, and the `config check` clash
- [x] 1.4 The core `claims list` command
- [x] 1.5 `agents list/show/copy` search the workspace's packs; `path` requires `--pack`

## 2. Ontology pack

- [x] 2.1 Move `veriphy/claims` (graph) and `veriphy/primitives/graph` into `veriphy/packs/ontology`
- [x] 2.2 Move `check-concepts`, `validate`, `reason` and `appendix`, the `verify-paper` workflow and the `research` skill
- [x] 2.3 The `ontology` extra; the core depends on click, jsonschema and PyYAML alone
- [x] 2.4 `social-science` and `life-sciences` require `ontology`

## 3. Math through passagemath

- [x] 3.1 The `math` extra, the `veriphy-sage` script, and the `sage` tool's command
- [x] 3.2 The Lean bridge tries `VERIPHY_SAGE_CMD`, `veriphy-sage`, then `sage -python`
- [x] 3.3 nox and CI install every extra but `math` in the Sage venv; `all` excludes `math`

## 4. Standard packs

- [x] 4.1 Every `pack.yaml`: the key order, `description`, `install`
- [x] 4.2 A `check-<pack>` workflow in every pack
- [x] 4.3 A playbook `agents/<pack>.md` in every pack
- [x] 4.4 An examples directory for every pack (math, physics, chemistry, the math subfields, particle physics, general relativity, ontology)
- [x] 4.5 The generic `check` skill; the plugin lists every pack's skills
- [x] 4.6 `tests/packs/test_structure.py`

## 5. Docs

- [ ] 5.1 `docs/generate_packs.py`; every pack page rewritten to the standard; `math_guide.md`
- [ ] 5.2 The user guide around the layers
- [ ] 5.3 The agents page
- [ ] 5.4 README, install, getting started and tutorial: packs selected explicitly, the extras, the ontology pack
- [ ] 5.5 The docs test checks the hand-written pack pages' structure, and runs the agents page

## 6. Tests and gate

- [ ] 6.1 Fixtures that relied on the default write `veriphy.yaml`; the graph tests import `veriphy.packs.ontology`
- [ ] 6.2 Tests for the gate, the mounts, `claims list`, `agents` search, and the bridge's resolution order
- [ ] 6.3 `nox -s checks`, the docs build and the full suite pass
- [ ] 6.4 CI is green
