# Do statins blunt the fitness gains from aerobic training?

An open-source, LLM-agent-conducted living systematic review of one claim:

> **Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.**

The claim traces mainly to one open-label RCT (Mikus 2013, PMID 23583255: VO2peak +10% with training alone vs +1.5%
with training plus simvastatin 40 mg). No published systematic review answers it directly.

**Status (2026-12-19):** protocol draft v0.2. No pipeline stage has run yet.

| | |
|---|---|
| **Protocol** | [`protocol/protocol.md`](protocol/protocol.md) (its git history is the amendment log) |
| **Run settings** | [`config/`](config/) |
| **Pipeline** | [`pipeline/`](pipeline/README.md), one folder per PRISMA stage |
| **Results** | `data/` (none yet) |
| **Glossary** | [`docs/glossary.md`](docs/glossary.md): review methods ↔ ML terms |

---

## For clinicians and review methodologists

**What is included.** Any evidence whose result would be expected to differ depending on whether the claim is true or
false: randomised trials and non-randomised comparisons of training with and without a statin, statin vs no statin
without training, cross-sectional comparisons, human muscle studies, animal and cell studies, case reports and
people's own accounts.

**No primary outcome, no threshold of importance.** Those choices are subjective. The review finds the totality of the
evidence and describes it, including what determines how much each piece should count, so readers can weigh it and
make up their own minds.

**Standard methods, run by agents:** PRISMA 2020 (with PRISMA-trAIce for AI use), RoB 2 and ROBINS-I, random-effects
meta-analysis (REML with Hartung–Knapp–Sidik–Jonkman intervals, prediction intervals), GRADE. No vote counting.

**What is different from a Cochrane-style review:**
- **Provenance instead of pre-registration.** The claim and the inclusion rule are fixed. Nothing else is fixed in
  advance, and no variant is the main result. Every run records its settings, models and prompts, and the git
  history shows what was run when. Trust comes from provenance, traceability and transparency, combined with
  comprehensiveness, redundancy and variability in methods.
- **No human double screening or double extraction.** Several LLM families, prompt phrasings and repeated runs do each
  step independently. Their agreement is measured and reported, as inter-rater agreement would be, and accuracy is
  checked against values extracted by earlier reviews and trial registries.
- **Sensitivity analysis across the methods themselves.** Choices a reasonable reviewer could make differently
  (eligibility variants, models, prompts, inclusion rules, meta-analytic model, SD imputation) are varied, and the
  result is shown under every combination.
- **Everything is open**, including every screening decision and every extracted value with the passage it came from.
  Anyone can rerun the review with other choices and publish their variant.

## For ML engineers

**The task:** a multi-stage document-processing pipeline (retrieve → dedupe → classify → extract → judge → aggregate)
whose final output is a meta-analytic estimate. Every LLM step is run as an ensemble and evaluated.

| Stage | ML framing | Evaluation |
|---|---|---|
| 01 Search | retrieval (query generation over bibliographic APIs) | recall on a held-out set of known relevant studies |
| 02 Dedup | entity resolution | precision/recall of duplicate links |
| 03 Title/abstract screening | binary classification, recall-weighted | ensemble agreement (Fleiss κ / Gwet AC1); recall on known set |
| 04 Retrieval | document fetching | coverage |
| 05 Full-text eligibility | classification with cited evidence span | agreement; adjudication rate |
| 06 Extraction | structured extraction with source spans | per-field exact-match and ICC across ensemble; accuracy vs external extractions; arithmetic re-derivation checks |
| 07 Risk of bias | rubric-based judgement | per-domain agreement |
| 08 Synthesis | deterministic statistics | — |
| 09 Certainty | rubric-based judgement | agreement |

**Ensembles, not single runs.** Starting point: 3 model families × 2 prompt phrasings × 2 runs per item. Dispersion is a
first-class output, not noise to be averaged away.

**Methods as hyperparameters.** Every methodological choice lives in config. There is no headline result: results are
shown as a specification curve over the grid, with a variance decomposition: how much does the answer move with the model, the
prompt, or the eligibility rule?

**Reproducibility.**
- Every model call is logged to `data/raw/<stage>.jsonl`: provider, model id and version, parameters, prompt hash,
  input hash, raw output.
- Re-runs replay from this cache, so every downstream number is bit-for-bit reproducible without API keys.
- Running with the cache off is replication; the diff measures model non-determinism.
- Retired models stay in the record; a replacement is a new config value, not a silent swap.

**Running it** *(planned, not implemented yet)*
```bash
python -m pipeline run --config config/<run>.yaml               # replay from cache
python -m pipeline run --config config/my-variant.yaml --stage 03_screen_tiab --no-cache
```

---

## Repository layout
```
protocol/          protocol (git history = amendment log)
config/            settings of each run
prompts/           versioned prompts, one file per stage and phrasing
pipeline/NN_stage/ code for each stage
data/NN_stage/     output of each stage, committed
data/raw/          cached raw model responses (JSON Lines), committed
prior-knowledge/   what the author knew before the protocol: disclosure, and the recall test set
docs/              glossary and notes
```
Full texts are not committed (copyright); the repo stores identifiers and file hashes.

## Contributing
Report errors as issues; propose variants (other criteria, searches, models, analyses) as branches or forks. See
[CONTRIBUTING.md](CONTRIBUTING.md).

## Licence
Code: MIT ([LICENSE](LICENSE)). Protocol, prompts, data and results: CC BY 4.0 ([LICENSE-content](LICENSE-content)).

## Author
Lasse T. Krogsbøll. No financial conflicts of interest.
