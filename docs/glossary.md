# Glossary: review methods ↔ ML

The same idea often has two names. This table maps them, so clinicians and engineers can read the same files.

| Review methods term | ML / engineering term | Meaning here |
|---|---|---|
| Claim / review question (PICO) | task specification | the claim is fixed for the life of the blob; its elements are filled in in `config/claim.yaml` |
| Eligibility criteria | labelling schema + decision rules | models describe, code sorts by [`RULES.md`](../RULES.md) |
| Indirectness | distribution shift between study and question | here: which elements of a study are a substitute for the target |
| Primary outcome | single evaluation metric | deliberately absent: the totality of evidence is described |
| Estimand | target quantity | chosen by each analysis, for example the difference in training-induced VO2max change, statin minus no statin |
| Methods (in place of a frozen protocol) | design doc | `METHODS.md`; run settings in `config/` |
| Pre-registration | — (replaced) | replaced by provenance: every run records its settings, git shows when |
| Change to the methods | config change commit | visible in git history, with a reason |
| Search strategy | retrieval queries | `pipeline/01_search/` |
| Deduplication | entity resolution | merging the same paper found in several databases |
| Title/abstract screening | structured labelling, then high-recall rules | the first pass of sorting (`pipeline/02_sort/`), on every record |
| Full-text eligibility | classification with evidence span | the second pass of sorting, for papers the abstract couldn't settle: where the paper belongs + where in it that rests |
| Data extraction | structured information extraction | values + where in the paper they are |
| Double screening / double extraction | ensemble of independent annotators | here: model families × prompts × runs |
| Inter-rater agreement (κ) | ensemble agreement / dispersion | reported for every stage |
| Consensus / third reviewer | aggregation rule / adjudicator model | majority, median, or adjudicator agent, then author |
| Risk of bias (RoB 2, ROBINS-I) | rubric used as a checklist, without scores | what was done and why it matters, per comparison and domain |
| Meta-analysis | weighted aggregation with uncertainty | random effects, REML + HKSJ |
| Heterogeneity (τ², I²) | between-study variance | how much true effects differ between studies |
| Prediction interval | range for a new study's effect | not the same as the confidence interval |
| Sensitivity analysis | ablation / hyperparameter sweep | choices a reasonable reviewer could make differently, varied across runs |
| Specification curve (multiverse) | results across the full config grid | every combination, sorted by estimate |
| Certainty of evidence (GRADE) | calibrated confidence rating | high / moderate / low / very low |
| Living review | continuously re-run pipeline | not promised: searches are re-run when someone does it |
| Vote counting | — (don't) | tallying studies by direction or p-value; not used |
