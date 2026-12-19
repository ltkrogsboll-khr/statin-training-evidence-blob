# Do statins blunt the fitness gains from aerobic training?

An **open-source, agent-conducted living review** of one claim:

> Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.

Everything is here: the protocol, the pipeline code, the prompts, every model call and its raw output, search results,
screening decisions, extraction sheets, risk-of-bias judgements and analysis tables. Fork it, rerun it, change a
step, and see what happens to the answer.

**Status (2026-12-19):** protocol draft v0.2. No stage has run yet.

## How it works
- **One fixed claim**, then a pipeline that takes it forward in PRISMA order: search → deduplication → title/abstract
  screening → full-text retrieval → eligibility → extraction → risk of bias → synthesis → certainty → report.
- **LLM agents do the work.** Quality comes from redundancy (several model families × prompt phrasings × repeated
  runs) with the spread of their answers measured and reported, not from people re-checking the output.
- **Methodological choices are parameters.** The result is reported as a default estimate plus a specification curve
  across reasonable alternatives (models, prompts, thresholds, eligibility variants, analysis models).
- **Living.** Searches are re-run; each reported analysis is a tagged release.

Read [`protocol/protocol.md`](protocol/protocol.md) for the details and its git history for how it changed.

## Layout
```
protocol/          the protocol (git history = amendment log)
config/            declared defaults (default.yaml) and named variants
prompts/           versioned prompts, one file per stage and phrasing
pipeline/NN_stage/ code for each stage
data/NN_stage/     output of each stage (committed)
data/raw/          cached raw model responses, JSON Lines (committed)
prior-knowledge/   what the author knew before the protocol (disclosure + recall benchmark)
```
Full texts of papers are not committed (copyright); the repository stores identifiers and file hashes.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Variants of the review (other criteria, searches, models or analyses) are
welcome as branches or forks.

## Licence
Code: MIT ([LICENSE](LICENSE)). Protocol, prompts, data and results: CC BY 4.0 ([LICENSE-content](LICENSE-content)).

## Author
Lasse T. Krogsbøll. No financial conflicts of interest.
