## MODIFIED Requirements

### Requirement: Default Sage session command
With no overrides set, the bridge SHALL start the Sage session as `veriphy-sage`, the console script Veriphy
installs, which runs the session in the Python Veriphy is installed in. That Python is either passagemath's, from
`veriphy[math]`, or a SageMath distribution's. When `veriphy-sage` is not on `PATH`, the bridge SHALL fall back to
`sage -python -m veriphy.packs.math.primitives.sage`. The math pack's `sage` tool SHALL run the session in the Python
that runs Veriphy. Neither SHALL need a repository path, a working directory or an environment variable.

#### Scenario: Proving outside the Veriphy repo
- **WHEN** a Lake project that requires Veriphy runs `sage_lincomb`, with Veriphy installed in a Python with Sage and
  no Veriphy environment variables
- **THEN** the tactic reaches the Sage session and closes the goal

#### Scenario: passagemath
- **WHEN** a Lake project that requires Veriphy runs `veriphy certify`, with `pip install 'veriphy[math]'` in an
  active virtual environment and no `sage` program
- **THEN** the bridge starts `veriphy-sage` and the tactic closes the goal

#### Scenario: A SageMath distribution
- **WHEN** Veriphy is installed with `sage -pip install veriphy` and `veriphy-sage` is not on `PATH`
- **THEN** the bridge starts `sage -python -m veriphy.packs.math.primitives.sage`
