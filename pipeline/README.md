# Pipeline

One folder per stage ([`METHODS.md`](../METHODS.md) section 2); each documents its own methods when it is built. References live in
[`references/`](../references/README.md), one file each. A stage works on the references waiting for it, records the
result in their files and writes its bulk output, such as individual model answers, to `data/<this stage>/`.
Shared code is in `lib/`: model calls with their cache (`llm.py`), what the screeners are asked (`describe.py`), the
[rules](../RULES.md) (`directness.py`), what the extraction scripts share (`extraction.py`) and the first screening
question, kept for the pilots (`screening.py`). `pilot/` holds pilot-only helpers.
`update.py` sorts the screened references again if a mark or a rule has changed, and redraws the [overview tables](../docs/overview/)
the flow diagram and the status in the [README](../README.md), without calling a model.
`website.py` makes the [website](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/) from the README and the data;
every push to `main` publishes it again.
Formats will be fixed as each stage is built; the intended shape:

| Stage | Main output file | One row per |
|---|---|---|
| 01_search | `searches.csv` | search (source, query, date, number of hits) |
| 02_dedup | — (a `found_by` line in the reference) | — |
| 03_screen_tiab | `answers.csv` | record × model × prompt × run (the description, with quotes) |
| 04_retrieve | `fulltext.csv` | record (source, version, file hash, supplement, or not retrievable) |
| 05_eligibility | `answers.csv`; `sorted.csv` | study × model × run (the description, with locations); study (where it belongs, and why) |
| 06_extract | `values.csv`; with corrections put in, `values_corrected.csv`; from full texts, `values_fulltext.csv` | study × arm × outcome × time × field × pipeline (value, source, location); also `derived.csv` (calculated values) |
| 07_risk_of_bias | `descriptions.csv` | study × comparison × domain × pipeline (what was done, why it matters, location; no rating) |
| 08_synthesis | `estimates.csv`, `spec_curve.csv` | analysis specification |
| 09_certainty | `certainty.md` | body of evidence |
| 10_report | `report.md` | — |

Stages 01 to 07 produce the data. Stages 08 to 10 are the author's analysis of it, one of many that can be made.

Every model call is cached in `data/raw/<stage>.jsonl` (full request and response; kept by the author, not committed)
and replayed from there on re-runs. Each stage commits `calls.csv`, a trace of the cache with one row per call.

## Planned: animal and cell studies in the overview
Not built, since the blob has none yet. The two matrices in [`docs/overview/`](../docs/overview/)
([comparisons](../docs/overview/comparisons.md), [designs](../docs/overview/designs.md)) were made for studies in humans.
The idea is one panel for each kind of study, so that a randomised experiment in rats doesn't sit beside a trial in people:

| Panel | Comparisons matrix | Design matrix |
|---|---|---|
| Humans | as now | as now |
| Animals | same layout | same columns, with fitness also covering measures such as running capacity |
| Cells | axes of its own, for example whether the cells were stimulated to mimic exercise, against what was measured | columns of its own, for example how the statin concentration compares with levels in people |

`tag_subjects` in the extracted values says which panel a comparison belongs to. Until this is built, `update.py` gives a
warning when there are animal or cell studies, because they are then mixed with the human ones.
