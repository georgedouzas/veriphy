## ADDED Requirements

### Requirement: The ontology pack
The claim graph SHALL be the `ontology` pack, installed with `veriphy[ontology]` (rdflib, pySHACL, pyoxigraph). It
SHALL hold the graph store, the reasoner, the `oo-horn` checker, the steps `validate`, `reason`, `appendix` and
`check-concepts`, the `verify-paper` workflow, the `research` skill, and the claim-graph commands under
`veriphy layers claims`.

#### Scenario: Without the pack
- **WHEN** a workspace lists `packs: [statistics]`
- **THEN** `veriphy layers step list` has no `reason`, and `veriphy layers claims --help` lists only `list`

### Requirement: Packs that check concepts
A pack whose steps or workflows check concepts or conventions, such as `social-science` and `life-sciences`, SHALL
require the `ontology` pack, and its extra SHALL include `veriphy[ontology]`.

#### Scenario: Social science
- **WHEN** a workspace lists `packs: [social-science]`
- **THEN** the resolved config holds `ontology`, and `check-concepts` is among its steps

### Requirement: Claims in the core
The core's claims layer SHALL provide `veriphy layers claims list`. It lists each claim that some record names with
`--claim`, with the highest level its records grant, that level's trust class, and the number of records. It needs no
pack.

#### Scenario: A reproduced claim
- **WHEN** `reproduce` and `robustness` recorded `--claim trust-education`
- **THEN** `claims list` prints `trust-education`, `robust (reproduction)` and `2`
