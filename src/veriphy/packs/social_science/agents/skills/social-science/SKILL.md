---
name: social-science
description: Check social science claims with Veriphy's social-science pack: a study's scales and constructs: their reliability with pingouin, and their concepts against a thesaurus. Follows the check-social-science workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the social-science pack checks.
---

# Check social science claims

Check a study's scales and constructs: recompute a scale's reliability with pingouin, check that each construct is a
concept of the field's thesaurus, and reproduce the analysis with the statistics pack.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [social-science]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[social-science]'` and stop.

## The workflow

The `check-social-science` workflow runs `record-claims`, `check-concepts`, `reproduce`, `robustness`. Work on one claim
at a time, named by a short label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-social-science <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-social-science <claim>`, with the inputs below as options, runs the remaining
   steps and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-reliability`

Recompute a scale's Cronbach's alpha from its items, and compare it with the reported value.

```
veriphy layers step check-reliability <data> --item <items> --claim <claim>
```

- `<data>` (required): the survey data
- `--item` (required): a column of the scale; repeat for each
- `--claimed` (optional): the alpha the study reports

It reports evidence and grants no level.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
