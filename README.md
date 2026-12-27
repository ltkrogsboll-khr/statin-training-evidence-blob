# Do statins blunt the fitness gains from aerobic training?

An open-source evidence blob for one claim, built by LLM agents and kept up to date:

> **Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.**

It delivers the evidence as data that you, or your agent, can build your own tables and analyses from.

<!-- status: written by pipeline/update.py, don't edit by hand -->
**Status, 2026-12-27.** There is no answer to the claim yet. Everything rests on the abstract.

| Step | Status |
|---|---|
| [Search](pipeline/01_search/README.md) | 222 references: 182 from 1 database search, 40 from other sources |
| [Screening](data/03_screen_tiab/summary.md) | 221 done on title and abstract, 1 waiting; 91 papers included ([flow diagram](docs/prisma-flow.md)); 3 [corrected](data/03_screen_tiab/summary.md#corrections) |
| [Extraction](pipeline/06_extract/README.md) | 91 of the 91 included papers: 34 in detail, 57 in short form; 4 with [corrected values](docs/overview/corrections.md) |
| Full texts | not started |
| Risk of bias | not started |
| Synthesis | not started |

## What evidence there is

|  | Papers | What they are |
|---|---|---|
| Direct | 11 | People, all of them training, on a statin or not, with cardiorespiratory fitness measured |
| Provisionally direct | 7 | The same, but the abstract names no outcome in scope or leaves something unclear |
| Indirect | 73 | Differs on at least one point: animals or cells, no training, another comparison or another outcome |
| Listed separately | 5 | The groups differ in more than the statin |

Sorted by code from what models read in the abstracts ([the rules](RULES.md)). A paper is sorted by its comparison closest to the claim, so it can also have groups that didn't train. Direct does not mean good evidence.

[![What the papers studied](docs/overview/combinations.svg)](docs/overview/combinations.md)
<!-- end of status -->

## Look closer
- [Studies](docs/overview/studies.md): people, numbers, statin and training in each
- [Designs](docs/overview/designs.md): what each study's design has and lacks
- [Statin comparisons](docs/overview/comparisons.md): who trained, and how people came to be on the statin
- [What the papers studied](docs/overview/combinations.md): the papers behind the figure above
- The extracted values: [in detail](data/06_extract/values_corrected.csv) and [in short form](data/06_extract/values_short_corrected.csv)
  ([format](pipeline/06_extract/README.md)), with [corrections](docs/overview/corrections.md) put in

## How it works
- [`METHODS.md`](METHODS.md): the claim, what counts as evidence, and how the work is done
- [`RULES.md`](RULES.md): how studies are sorted, filled in for this claim by [`config/claim.yaml`](config/claim.yaml)
- [`references/`](references/README.md): one file per reference
- [`pipeline/`](pipeline/README.md): code and methods, one folder per PRISMA stage; [`data/`](data/) has the output of each,
  [`prompts/`](prompts/) the prompts, [`config/`](config/) the settings of each run and [`tests/`](tests/) the tests
- [`docs/runs/`](docs/runs/): what each run added
- [`docs/disagreements.md`](docs/disagreements.md): where author and agents disagree, and what was decided
- [`docs/glossary.md`](docs/glossary.md): review methods ↔ ML terms
- [`docs/tuning-a-stage.md`](docs/tuning-a-stage.md): how to get a stage to work for another claim

To report an error or propose a variant, see [CONTRIBUTING.md](CONTRIBUTING.md).
