---
name: genomics
description: Check genomics claims with Veriphy's genomics pack: variant calls and genotypes in VCF files, and read depth in SAM, BAM or CRAM alignments, with pysam. Follows the check-genomics workflow, records what the agent writes, and reports each claim's level with its trust class. Use when a source makes claims that the genomics pack checks.
---

# Check genomics claims

Check claims about variants and reads with pysam: a variant call and a sample's genotype in a VCF file, and the read
depth of a region in SAM, BAM or CRAM alignments.

## Set up

Check the workspace once per session. Its `veriphy.yaml` selects the pack:

```yaml
version: 1
packs: [genomics]
```

`veriphy config check` passes when the pack's libraries are installed. If it names a missing module, ask the user to run
`pip install 'veriphy[genomics]'` and stop.

## The workflow

The `check-genomics` workflow runs `record-claims`, `check-variant`. Work on one claim at a time, named by a short label
such as `eq-3` or `table-2-mean`:

1. `veriphy layers workflow next check-genomics <claim>` names the next step and the command to type.
2. Write the claim down in a file, in the source's words, with where it is stated. Record it with `veriphy layers step
   record-claims <file> --claim <claim> --by <your name>`.
3. `veriphy layers workflow run check-genomics <claim>`, with the inputs below as options, runs the remaining steps and
   records each.

The same records always give the same next step, so stop and resume at any point.

## Steps

### `check-coverage`

Recompute a region's mean depth from the alignments, and compare it with the claim.

```
veriphy layers step check-coverage <alignments> <region> --claim <claim>
```

- `<alignments>` (required): the alignments: SAM, BAM or CRAM
- `<region>` (required): the region, 1-based and inclusive: 'chr1:101-200'
- `--quality` (optional): the least mapping quality a read needs (default: 0)
- `--claimed` (optional): the mean depth the claim reports

It grants `genomic-data-checked` when it accepts.

### `check-variant`

Check that a variant is called in a VCF file, and a sample's genotype.

```
veriphy layers step check-variant <vcf> <variant> --claim <claim>
```

- `<vcf>` (required): the variant calls, as VCF
- `<variant>` (required): the variant, 1-based: 'chr17:7674220 C>T'
- `--sample` (optional): the sample the claim is about
- `--genotype` (optional): its claimed genotype: '0/1'

It grants `genomic-data-checked` when it accepts.

## Report

For each claim, report:

- the claim and where the source states it;
- the step's result in its own words (`agrees`, `differs`, `accepted`, `refused`), with what it found and what the claim
  says;
- the level with its trust class, as `veriphy layers claims list` prints it;
- the record's path, from the step's output.

Never call a claim true or proved unless its level is of the `kernel` class. A check that differs is a finding: report
both values, and do not change the claim to make it agree.
