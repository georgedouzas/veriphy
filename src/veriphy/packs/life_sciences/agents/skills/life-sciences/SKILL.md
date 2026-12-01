---
name: life-sciences
description: Check life science claims with Veriphy's life-sciences pack: sequences checked with Biopython, and terms against ontologies such as the Gene Ontology with pronto. Follows the check-life-sciences workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the life-sciences pack checks.
---

# Check life science claims

Check claims about sequences with Biopython, such as a sequence's length, GC content, motif or translation. This skill
works at layer 4: it drives the `check-life-sciences` workflow of layer 3, which runs the steps of layer 1, and reports
from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `life-sciences`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[life-sciences]'` and stop.

```yaml
version: 1
packs: [life-sciences]
```

## Method

### Finding the claims

A life-sciences claim this pack checks is a property of a sequence: its length, its GC content, a motif it holds, or
the protein it translates to. Look in the methods, in figure legends and in supplementary tables, and find the
sequence file the source publishes, in FASTA.

### Turning a claim into inputs

- Give the FASTA file, and `--record <id>` when the file holds more than one sequence.
- Give each property the claim states: `--length 720`, `--gc 0.39` as a fraction, `--motif GCTAGCAAAGGA`, or
  `--protein <sequence>` for the translation in the standard code, to the first stop.
- For a claim that a protein takes part in a process, such as a Gene Ontology term, use the `ontology` pack's
  `check-concepts` with the ontology file.

### A worked example

The examples' `claims.md` says the GFP coding sequence is 720 bases long, with GC content 0.39:

```text
veriphy layers step record-claims claims.md --claim gfp-length --by <your name>
veriphy layers workflow run check-life-sciences gfp-length --fasta sequences.fasta --length 720 --gc 0.39
```

`check-sequence` accepts it. Claiming 717 bases instead is refused, naming the length it found.

### Reading the result

- `accepted`: every property given matches the record.
- `refused`: the step names the property, what it found and what the claim says. A length off by three often means
  the source counted the sequence without its stop codon.

## Layer 3: the workflow

The `check-life-sciences` workflow runs `record-claims`, `check-sequence`. Work on one claim at a time, named by a short
label such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-life-sciences <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-life-sciences <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-sequence`

Check a sequence's length, GC fraction, motifs or translation, as a claim gives them.

```text
veriphy layers step check-sequence <fasta>
```

- `<fasta>` (required): the sequences
- `--record` (optional): the record's identifier (default: the first record)
- `--length` (optional): the claimed length
- `--gc` (optional): the claimed GC fraction, as reported: 0.52
- `--motif` (optional): a motif the claim says the sequence contains
- `--protein` (optional): the claimed translation, standard code, to the first stop

It grants `sequence-checked` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-sequence` | `seq.check` |

## Layer 2: the claims

`veriphy layers claims list` prints each claim the records name, with its highest level and that level's trust class.
Report from it, not from memory. If the workspace also selects the `ontology` pack, `veriphy layers claims levels` shows
how far each claim is verified once the claims it rests on count, and `veriphy layers claims clashes` the claims resting
on conventions that exclude each other.

For each claim, report:

- the claim and where the source states it,
- each step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the
  claim says,
- the level with its trust class, as `claims list` prints it,
- the records' paths, from the steps' output.

## Rules

- Never change a claim, a number or an input to make a check agree. A check that differs is a finding: report both
  values.
- Never call a claim true or proved unless its level is of the `kernel` class.
- Never write in `.veriphy/runs/`: the steps write the records.
