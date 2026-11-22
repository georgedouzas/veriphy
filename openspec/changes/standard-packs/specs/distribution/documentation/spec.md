## ADDED Requirements

### Requirement: Standard pack pages
Every pack page SHALL have the same sections, in this order:

- a one-paragraph introduction;
- Install;
- Examples;
- Steps, Levels, Conventions and Workflows;
- Agents.

Install, Steps, Levels, Conventions, Workflows and Agents SHALL be generated from the pack's `pack.yaml` at build time.
The introduction and the examples SHALL be written by hand, and the examples SHALL be executed by the documentation
test. A pack's further material SHALL go in a guide page of its own.

#### Scenario: A new step
- **WHEN** a pack's `pack.yaml` gains a step
- **THEN** the next build lists it in the pack page's Steps section without a hand edit

### Requirement: Layers guide
The user guide SHALL explain the five layers in order: primitives, steps, claims, workflows and agents. Each layer
SHALL get:

- what it is, in plain words;
- why it exists;
- an executed example;
- its commands;
- what a pack adds to it.

It SHALL then explain packs: choosing, combining and writing them.

#### Scenario: A reader learns what a primitive is
- **WHEN** a reader opens the user guide's chapter on primitives
- **THEN** it explains a primitive, shows `primitive run` with its output, and says how a pack declares one

### Requirement: Agents page
A page SHALL explain how to use Veriphy with agents through the skills:

- installing the plugin;
- each skill, with the packs and workflows it uses;
- a step-by-step account of what an agent runs, from `workflow next` to the report;
- how to write a playbook and a skill for a pack.

#### Scenario: A reader starts with Claude Code
- **WHEN** a reader follows the agents page
- **THEN** they install the plugin and run `/veriphy:check` on the example study, and the page names each command the
  agent runs
