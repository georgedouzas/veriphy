# The `ontology` pack

The `ontology` pack checks how a source's claims fit together. You write the claims down as a graph: what each claim
states, which claims it uses, and which conventions it assumes, such as how a quantity is measured. The pack then
works out what follows, and an independent checker, `oo-horn`, checks every step of that reasoning. It reports each
claim's effective level, the claims that rest on two conventions that exclude each other, and what a change would
affect. The graph is written in RDF, with rdflib, pySHACL and pyoxigraph.

## Examples

### Writing the claims down

The example study's chapter 3 makes three claims. An agent extracted them into `chapter3.agent.ttl`, which goes in
the workspace's `.veriphy/graph/sources/`. A file ending in `.agent.ttl` holds what an agent wrote, and one ending in
`.human.ttl` what a person confirmed:

```console
$ mkdir -p .veriphy/graph/sources && mv chapter3.agent.ttl .veriphy/graph/sources/
$ veriphy layers step validate
validate: conforms
  record: .veriphy/runs/validate/….json
$ veriphy layers step check-concepts thesaurus.ttl
check-concepts thesaurus.ttl: conforms
  concepts: education is "educational attainment", social-trust is "social trust"
  record: .veriphy/runs/check-concepts/….json
```

`validate` checks that every claim has a statement and a source. `check-concepts` checks that each concept the claims
use is in the field's thesaurus, here a SKOS file. It also reads OWL ontologies, and OBO files with pronto.

### Reasoning, checked

Claim 1 measures trust as the mean of three questions, and claim 2 by the first question alone. Those are two
conventions for one aspect, so they exclude each other. Confirm that, then reason:

```console
$ veriphy layers claims excludes --confirm
trust-index excludes trust-single-item
wrote 1 triples as human assertions
$ veriphy layers step reason
reason: entailed: oo-horn accepted the derivation
  record: .veriphy/runs/reason/….json
$ veriphy layers claims clashes
1 clash (run …: entailed):
- policy assumes trust-index and trust-single-item
```

The policy claim rests on both measures, so it clashes. `entailed` means `oo-horn` accepted every line of the
derivation. The first command that needs the checker downloads it on Linux x86_64, and builds it with Lean elsewhere.

### What a claim rests on

```console
$ veriphy layers claims levels --source chapter3
Run …: entailed

| claim | own | effective | capped by | Lean |
|---|---|---|---|---|
| policy | none | none |  |  |
| trust-education | none | none |  |  |
| trust-item | none | none |  |  |

none: 3
$ veriphy layers claims impact chapter3 trust-index
Impact of trust-index (run …: entailed)

## chapter3

- policy via trust-education
- trust-education
```

No claim has a level yet, since no step has checked one. With the `statistics` pack, `reproduce --claim
trust-education` would give claim 1 its level, and `levels` would show how far it carries to the policy claim. The
[tutorial](../overview/tutorial.md) does exactly that.

### The appendix

```console
$ veriphy layers step appendix chapter3
appendix chapter3: recorded
  wrote .veriphy/graph/appendix/chapter3.md
  record: .veriphy/runs/appendix/….json
```

The appendix lists each claim with its levels, what caps it, and its clashes, with the command that rechecks the run.
`--format latex` writes it for a paper.
