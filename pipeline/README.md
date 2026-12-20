# Pipeline

One folder per stage (protocol section 2); each documents its own methods when it is built. Each stage reads `data/<previous stage>/` and writes `data/<this stage>/`.
Shared code is in `lib/`: model calls with their cache (`llm.py`) and the claim and inclusion rule read from the
protocol (`protocol.py`). `pilot/` holds pilot-only helpers.
Formats will be fixed as each stage is built; the intended shape:

| Stage | Main output file | One row per |
|---|---|---|
| 01_search | `records.csv` | retrieved record (source, query id, retrieval date, ids, title, abstract) |
| 02_dedup | `unique.csv`, `duplicates.csv` | unique record / duplicate link |
| 03_screen_tiab | `decisions.csv` | record × model × prompt × run (decision, reason) |
| 04_retrieve | `fulltext.csv` | record (source, file hash, or not retrievable) |
| 05_eligibility | `decisions.csv` | study × model × prompt × run (decision, criterion, quote) |
| 06_extract | `values.csv` | study × arm × outcome × field × pipeline (value, quote, location) |
| 07_risk_of_bias | `judgements.csv` | study × domain × pipeline (judgement, quote) |
| 08_synthesis | `estimates.csv`, `spec_curve.csv` | analysis specification |
| 09_certainty | `certainty.md` | body of evidence |
| 10_report | `report.md`, `prisma.svg` | — |

Every model call is cached in `data/raw/<stage>.jsonl` (full request and response; kept by the author, not committed)
and replayed from there on re-runs. Each stage commits `calls.csv`, a trace of the cache with one row per call.
