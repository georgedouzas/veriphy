## MODIFIED Requirements

### Requirement: Particle-physics pack
Veriphy SHALL ship a `particle-physics` pack, requiring `physics`, with the level `prediction-recomputed`
(reproduction) above `dimensionally-consistent`, the conventions `operator-basis` and `ckm-input`, and the workflow
`check-particle-physics`.

#### Scenario: Selecting the pack
- **WHEN** a workspace lists `packs: [particle-physics]`
- **THEN** the packs are `core`, `physics` and `particle-physics`, and `veriphy config check` passes
