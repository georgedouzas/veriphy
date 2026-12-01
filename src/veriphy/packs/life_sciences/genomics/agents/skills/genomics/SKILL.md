---
name: genomics
description: Check genomics claims with Veriphy's genomics pack: variant calls and genotypes in VCF files, and read depth in SAM, BAM or CRAM alignments, with pysam. Follows the check-genomics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the genomics pack checks.
---

# Check genomics claims

Check claims about variants and reads with pysam: a variant call and a sample's genotype in a VCF file, and the read
depth of a region in SAM, BAM or CRAM alignments. This skill works at layer 4: it drives the `check-genomics` workflow
of layer 3, which runs the steps of layer 1, and reports from the claims of layer 2.

## Workspace

Check the workspace once per session. `veriphy pack list` names its packs: it must list `genomics`, selected in
`veriphy.yaml`. `veriphy config check` must pass. If it names a missing module, ask the user to run `pip install
'veriphy[genomics]'` and stop.

```yaml
version: 1
packs: [genomics]
```

## Method

### Finding the claims

A genomics claim this pack checks is a variant call, a sample's genotype, or the read depth of a region. Look in
results tables and supplementary material, and find the files the source publishes: variant calls in VCF, and reads
in SAM, BAM or CRAM.

### Turning a claim into inputs

- Give a variant as `<chromosome>:<position> <reference>><alternative>`, such as `"chr1:120 C>T"`, with the same
  chromosome names and coordinates the VCF uses.
- Give a genotype as the VCF writes it, such as `1/1` or `0/1`, with the sample's name from the VCF's header.
- Give a region as `<chromosome>:<start>-<end>`, and the claimed depth. `--quality` keeps only reads of at least that
  mapping quality, when the source says it filtered them.

### A worked example

The examples' `claims.md` says the patient is homozygous for the C>T variant at chr1:120:

```text
veriphy layers step record-claims claims.md --claim homozygous --by <your name>
veriphy layers workflow run check-genomics homozygous --vcf variants.vcf --variant "chr1:120 C>T" \
  --sample patient --genotype 1/1
```

`check-variant` accepts it. Check a depth with the step directly:
`veriphy layers step check-coverage reads.sam chr1:101-200 --claimed 20 --claim depth`.

### Reading the result

- `accepted` or `agrees`: the file holds what the claim says.
- `refused`: the step names what the file holds instead, such as the sample's real genotype.
- A depth that differs with `--quality` and agrees without it means the source counted every read: say which.

## Layer 3: the workflow

The `check-genomics` workflow runs `record-claims`, `check-variant`. Work on one claim at a time, named by a short label
such as `eq-3` or `table-2-mean`:

```text
veriphy layers workflow next check-genomics <claim>
veriphy layers step record-claims <file> --claim <claim> --by <your name>
veriphy layers workflow run check-genomics <claim> --<input> <value> …
```

`workflow next` names the next step and the command to type. When it is `record-claims`, an agent step, write the claim
down in a file, in the source's words, with where the source states it, and record it with `record-claims`. Then
`workflow run` runs every step that needs no agent, with the inputs of layer 1 below as options, and stops at the next
agent step or at the end. The same records always give the same next step, so stop and resume at any point.

## Layer 1: the steps

Each step is one recorded check. The workflow runs them, and you can run one yourself with its command. Every step also
takes `--claim <claim>`, so its record counts towards the claim.

### `check-variant`

Check that a variant is called in a VCF file, and a sample's genotype.

```text
veriphy layers step check-variant <vcf> <variant>
```

- `<vcf>` (required): the variant calls, as VCF
- `<variant>` (required): the variant, 1-based: 'chr17:7674220 C>T'
- `--sample` (optional): the sample the claim is about
- `--genotype` (optional): its claimed genotype: '0/1'

It grants `genomic-data-checked` when it agrees with the claim.

### `check-coverage`

Recompute a region's mean depth from the alignments, and compare it with the claim.

```text
veriphy layers step check-coverage <alignments> <region>
```

- `<alignments>` (required): the alignments: SAM, BAM or CRAM
- `<region>` (required): the region, 1-based and inclusive: 'chr1:101-200'
- `--quality` (optional): the least mapping quality a read needs (default: 0)
- `--claimed` (optional): the mean depth the claim reports

It grants `genomic-data-checked` when it agrees with the claim.

## Layer 0: the primitives

Each step runs one primitive, an operation that records nothing. You never need to run one, but `veriphy layers
primitive describe <primitive>` shows what a step runs, and `veriphy layers primitive run <primitive> --input <file>`
runs it by hand on a JSON input.

| Step | Primitive |
|---|---|
| `check-variant` | `vcf.variant` |
| `check-coverage` | `sam.coverage` |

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
