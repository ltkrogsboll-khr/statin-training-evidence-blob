# Do statins blunt the fitness gains from aerobic training?

An open-source evidence blob for one claim, built by LLM agents and kept up to date:

> **Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.**

It delivers the evidence as data that you, or your agent, can build your own tables and analyses from.

**Status (2026-12-26):** methods draft v0.3. The scoping references and the hits of a first,
[focused search](pipeline/01_search/README.md) are in and screened on title and abstract.

| | |
|---|---|
| **Methods** | [`METHODS.md`](METHODS.md) (the git history shows every change) |
| **What is included** | [`RULES.md`](RULES.md), filled in for this claim by [`config/claim.yaml`](config/claim.yaml) |
| **Pipeline** | [`pipeline/`](pipeline/README.md), one folder per PRISMA stage |
| **Run settings** | [`config/`](config/) |
| **Results** | [`data/`](data/), so far the [screening](data/03_screen_tiab/summary.md) |
| **Overview** | [studies](docs/overview/studies.md), [designs](docs/overview/designs.md), [statin comparisons](docs/overview/comparisons.md), [combinations](docs/overview/combinations.md) |
| **References** | [`references/`](references/README.md), one file each |
| **What each run added** | [`docs/runs/`](docs/runs/), one figure and list per run |
| **Flow diagram** | [`docs/prisma-flow.md`](docs/prisma-flow.md), drawn from the references |
| **Author vs agents** | [`docs/disagreements.md`](docs/disagreements.md): where they disagree, and what was decided |
| **Glossary** | [`docs/glossary.md`](docs/glossary.md): review methods ↔ ML terms |
| **For another claim** | [`docs/tuning-a-stage.md`](docs/tuning-a-stage.md): how to get a stage to work, and what we learned doing it |

## Repository layout
```
METHODS.md         the claim, what counts as evidence, and how the work is done
RULES.md           how studies are sorted into direct, indirect and out of scope
references/        one YAML file per reference
config/            what is specific to the claim (claim.yaml), and the settings of each run
prompts/           versioned prompts, one folder per stage
pipeline/NN_stage/ code and methods for each stage
data/NN_stage/     output of each stage, committed
data/raw/          cached model calls (JSON Lines), kept by the author; each stage commits a trace (calls.csv)
tests/             tests that call no model
docs/              overview tables, flow diagram, what each run added, disagreement log, glossary
```

To report an error or propose a variant, see [CONTRIBUTING.md](CONTRIBUTING.md).
