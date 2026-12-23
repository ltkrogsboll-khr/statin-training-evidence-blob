# Pipeline

One folder per stage ([`METHODS.md`](../METHODS.md) section 2); each documents its own methods when it is built. References live in
[`references/`](../references/README.md), one file each. A stage works on the references waiting for it, records the
result in their files and writes its bulk output, such as individual model answers, to `data/<this stage>/`.
Shared code is in `lib/`: model calls with their cache (`llm.py`) and the claim and inclusion rule read from the
methods (`methods.py`), and what the screening scripts share (`screening.py`). `pilot/` holds pilot-only helpers.
Formats will be fixed as each stage is built; the intended shape:

| Stage | Main output file | One row per |
|---|---|---|
| 01_search | `searches.csv` | search (source, query, date, number of hits) |
| 02_dedup | — (a `found_by` line in the reference) | — |
| 03_screen_tiab | `decisions.csv` | record × model × prompt × run (decision, reason) |
| 04_retrieve | `fulltext.csv` | record (source, file hash, or not retrievable) |
| 05_eligibility | `decisions.csv` | study × model × prompt × run (decision, criterion, reason, location) |
| 06_extract | `values.csv` | study × arm × outcome × time × field × pipeline (value, source, location); also `derived.csv` (calculated values) and `texts.csv` (one row per reference) |
| 07_risk_of_bias | `descriptions.csv` | study × comparison × domain × pipeline (what was done, why it matters, location; no rating) |
| 08_synthesis | `estimates.csv`, `spec_curve.csv` | analysis specification |
| 09_certainty | `certainty.md` | body of evidence |
| 10_report | `report.md` | — |

Stages 01 to 07 produce the data. Stages 08 to 10 are the author's analysis of it, one of many that can be made.

Every model call is cached in `data/raw/<stage>.jsonl` (full request and response; kept by the author, not committed)
and replayed from there on re-runs. Each stage commits `calls.csv`, a trace of the cache with one row per call.
