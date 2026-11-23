---
name: life-sciences
description: Check life science claims with Veriphy's life-sciences pack: sequences checked with Biopython, and terms against ontologies such as the Gene Ontology with pronto. Follows the check-life-sciences workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the life-sciences pack checks.
---

# Check life science claims

Check claims about sequences with Biopython, such as a sequence's length, GC content, motif or translation.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [life-sciences]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[life-sciences]'` and stop.

## The workflow

The `check-life-sciences` workflow runs `record-claims`, `check-sequence`. Work on one claim at a time, named by a short
label such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-life-sciences <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-life-sciences <claim>`, with the inputs below as options, runs the remaining steps
   and records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-sequence`

Check a sequence's length, GC fraction, motifs or translation, as a claim gives them.

```
veriphy layers step check-sequence <fasta> --claim <claim>
```

- `<fasta>` (required): the sequences
- `--record` (optional): the record's identifier (default: the first record)
- `--length` (optional): the claimed length
- `--gc` (optional): the claimed GC fraction, as reported: 0.52
- `--motif` (optional): a motif the claim says the sequence contains
- `--protein` (optional): the claimed translation, standard code, to the first stop

It grants `sequence-checked` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
