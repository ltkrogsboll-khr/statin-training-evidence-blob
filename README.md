# Do statins blunt the fitness gains from aerobic training?

An open-source evidence blob for one claim, built by LLM agents and kept up to date:

> **Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.**

**Status (2026-12-20):** protocol draft v0.3. No pipeline stage has run yet.

| | |
|---|---|
| **Protocol** | [`protocol/protocol.md`](protocol/protocol.md) (git history = amendment log) |
| **Pipeline** | [`pipeline/`](pipeline/README.md), one folder per PRISMA stage |
| **Run settings** | [`config/`](config/) |
| **Results** | `data/` (none yet) |
| **Flow diagram** | [`docs/prisma-flow.md`](docs/prisma-flow.md) (draft sketch) |
| **Author vs agents** | [`docs/disagreements.md`](docs/disagreements.md): where they disagree, and what was decided |
| **Glossary** | [`docs/glossary.md`](docs/glossary.md): review methods ↔ ML terms |

## Repository layout
```
protocol/          the protocol
config/            settings of each run
prompts/           versioned prompts, one folder per stage
pipeline/NN_stage/ code and methods for each stage
data/NN_stage/     output of each stage, committed
data/raw/          cached model calls (JSON Lines), kept by the author; each stage commits a trace (calls.csv)
docs/              flow diagram, disagreement log, glossary
```

To report an error or propose a variant, see [CONTRIBUTING.md](CONTRIBUTING.md).
