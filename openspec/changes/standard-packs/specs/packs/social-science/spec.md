## MODIFIED Requirements

### Requirement: Social-science pack
Veriphy SHALL ship a `social-science` pack, needing no Lean and no SageMath and requiring `statistics` and `ontology`,
with the step `check-reliability`, which recomputes a scale's Cronbach's alpha with pingouin and compares it with the
claim as evidence, the convention `sampling`, and the workflow `check-social-science`.

#### Scenario: Selecting the pack
- **WHEN** a workspace lists `packs: [social-science]`
- **THEN** `veriphy config check` passes, the packs are `core`, `statistics`, `ontology` and `social-science`, and no
  `lean.*` or `sage.*` primitive is configured
