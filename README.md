# Do statins blunt the fitness gains from aerobic training?

An open-source evidence blob for one claim, built by LLM agents and kept up to date:

> **Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.**

It delivers the evidence as data that you, or your agent, can build your own tables and analyses from.

**Status (2026-12-23):** methods draft v0.3. The scoping references are in; no pipeline stage has run on them yet.

| | |
|---|---|
| **Methods** | [`METHODS.md`](METHODS.md) (the git history shows every change) |
| **Pipeline** | [`pipeline/`](pipeline/README.md), one folder per PRISMA stage |
| **Run settings** | [`config/`](config/) |
| **Results** | `data/` (none yet) |
| **References** | [`references/`](references/README.md), one file each |
| **Flow diagram** | [`docs/prisma-flow.md`](docs/prisma-flow.md), drawn from the references |
| **Author vs agents** | [`docs/disagreements.md`](docs/disagreements.md): where they disagree, and what was decided |
| **Glossary** | [`docs/glossary.md`](docs/glossary.md): review methods ↔ ML terms |

## Repository layout
```
METHODS.md         the claim, what counts as evidence, and how the work is done
references/        one YAML file per reference
config/            settings of each run
prompts/           versioned prompts, one folder per stage
pipeline/NN_stage/ code and methods for each stage
data/NN_stage/     output of each stage, committed
data/raw/          cached model calls (JSON Lines), kept by the author; each stage commits a trace (calls.csv)
docs/              flow diagram, disagreement log, glossary
```

To report an error or propose a variant, see [CONTRIBUTING.md](CONTRIBUTING.md).
