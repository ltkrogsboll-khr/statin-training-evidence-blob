# Do statins blunt the fitness gains from aerobic training?

An open-source evidence blob: studies on statins, VO2max and training adaptations, collected for one claim by LLM agents:

> **Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.**

It delivers the evidence as data that you, or your agent, can build your own tables and analyses from.

<!-- status: written by pipeline/update.py, don't edit by hand -->
**Status, 2026-12-29.** There is no answer to the claim yet. The tables and figures rest on the abstracts. 3 papers have also been read in full, with the values in [a file of their own](data/04_extract/values_fulltext.csv).

| Step | Status |
|---|---|
| [Search](pipeline/01_search/README.md) | 222 references: 182 from 1 database search, 40 from other sources |
| [Sorting](data/02_sort/summary.md) | 221 done on title and abstract, 1 waiting; 91 papers included ([flow diagram](docs/prisma-flow.md)) |
| [Extraction](pipeline/04_extract/README.md) | 91 of the 91 included papers: 34 in detail, 57 in short form |
| [Full texts](docs/overview/reading-depth.md) | 3 PDFs; values extracted from 3 |
| Risk of bias | not started |
| [Analyses](analyses/README.md) | none yet |

## What evidence there is

|  | Papers | What they are |
|---|---|---|
| Direct | 11 | People, all of them training, on a statin or not, with cardiorespiratory fitness measured |
| Provisionally direct | 7 | The same, but the abstract names no outcome in scope or leaves something unclear |
| Indirect | 73 | Differs on at least one point: animals or cells, no training, another comparison or another outcome |
| Listed separately | 5 | The groups differ in more than the statin |

Sorted by code from what models read in the abstracts ([the rules](RULES.md)). A paper is sorted by its comparison closest to the claim, so it can also have groups that didn't train. Direct does not mean good evidence.

[![What the papers studied](docs/overview/combinations.svg)](docs/overview/combinations.md)

## How deeply it has been read

[![One square per paper, by how deeply it has been read](docs/overview/reading-depth.svg)](docs/overview/reading-depth.md)
<!-- end of status -->

## Look closer
- [The website](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/): a page for each paper, with its design, the extracted
  values and the quotes they rest on
- [Studies](docs/overview/studies.md): people, numbers, statin and training in each
- [How deeply each paper has been read](docs/overview/reading-depth.md): abstract, PDF and what was extracted from each
- [Designs](docs/overview/designs.md): what each study's design has and lacks
- [Statin comparisons](docs/overview/comparisons.md): who trained, and how people came to be on the statin
- [What the papers studied](docs/overview/combinations.md): the papers behind the figure of the evidence
- The extracted values: [in detail](data/04_extract/values_corrected.csv) and [in short form](data/04_extract/values_short_corrected.csv)
  ([format](prompts/04_extract/definitions.md)), with [corrections](docs/overview/corrections.md) put in
- [Analyses](analyses/README.md): what people have made of the data, and how to add yours

## For agents
You don't need to clone anything. Join these files on `reference`:

- [`papers.csv`](data/02_sort/papers.csv): one row per paper. Start with those where `result` is `direct`.
- [`values_corrected.csv`](data/04_extract/values_corrected.csv): one row per extracted value, with the quote it rests on in
  `location`. Use only papers you picked from the first file, since it also has rows for papers that are out of scope.
- [`values_fulltext.csv`](data/04_extract/values_fulltext.csv): the same for the few papers read in full. `location` is the place in the
  paper, without a quote. Rows that the checks disputed have a `status` in [`checks_fulltext.csv`](data/04_extract/checks_fulltext.csv).

Before you tell anyone what a study found:

- **Count studies, not papers.** Papers with the same `study` appear to report the same people.
- **Read the comparison's tags.** In the rows of a comparison, `field` is `tag_training` for who trained and
  `tag_statin_assignment` for how people came to be on the statin. Give both with the result, along with the number of people.
- **Say that it rests on the abstract,** when `source` is `abstract`. For papers read in full, use the third file instead.
- **Don't count papers by direction or significance,** and don't give an answer to the claim as if it came from here.

## How it works
- [`METHODS.md`](METHODS.md): the claim, what counts as evidence, and how the work is done
- [`RULES.md`](RULES.md): how studies are sorted, filled in for this claim by [`config/claim.yaml`](config/claim.yaml)
- [`references/`](references/README.md): one file per reference
- [`pipeline/`](pipeline/README.md): code and methods, one folder per stage; [`data/`](data/) has the output of each,
  [`prompts/`](prompts/) the prompts, [`config/`](config/) the settings of each run and [`tests/`](tests/) the tests
- [`pilots/`](pilots/README.md): tests of the method, one folder each, apart from the blob's own data
- [`docs/runs/`](docs/runs/): what each run added
- [`docs/disagreements.md`](docs/disagreements.md): where author and agents disagree, and what was decided
- [`docs/glossary.md`](docs/glossary.md): review methods ↔ ML terms
- [`docs/tuning-a-stage.md`](docs/tuning-a-stage.md): how to get a stage to work for another claim

To report an error or propose a variant, see [CONTRIBUTING.md](CONTRIBUTING.md).
