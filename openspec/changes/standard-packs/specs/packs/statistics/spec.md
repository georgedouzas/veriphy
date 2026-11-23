## MODIFIED Requirements

### Requirement: Statistics pack
Veriphy SHALL ship a `statistics` pack, using pandas, SciPy and statsmodels, with the steps `reproduce`, `robustness`,
`check-p-value` and `check-mean`, the levels `recomputed` < `reproduced` < `robust` of the `reproduction` class, the
conventions `identification` and `sidedness`, the workflow `check-statistics`, the `statistics` and `reproduce`
playbooks, and the `reproduce` skill.

#### Scenario: Selecting the pack
- **WHEN** a workspace lists `packs: [statistics]`
- **THEN** `veriphy config check` passes, and the levels are `none` < `recomputed` < `reproduced` < `robust`
