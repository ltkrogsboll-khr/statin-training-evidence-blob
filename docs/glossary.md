# Glossary: review methods ↔ ML

The same idea often has two names. This table maps them, so clinicians and engineers can read the same files.

| Review methods term | ML / engineering term | Meaning here |
|---|---|---|
| Claim / review question (PICO) | task specification | fixed for the life of the review, with the inclusion rule |
| Eligibility criteria | inclusion rule | evidence whose result would differ depending on whether the claim is true or false |
| Primary outcome | single evaluation metric | deliberately absent: the totality of evidence is described |
| Estimand | target quantity | difference in training-induced VO2 change, statin minus no statin |
| Protocol | design doc | `protocol/protocol.md`; run settings in `config/` |
| Pre-registration | — (replaced) | replaced by provenance: every run records its settings, git shows when |
| Protocol amendment | config change commit | visible in git history, with a reason |
| Search strategy | retrieval queries | `pipeline/01_search/` |
| Deduplication | entity resolution | merging the same paper found in several databases |
| Title/abstract screening | binary classification, high-recall | first pass on every record |
| Full-text eligibility | classification with evidence span | decision + the quote it rests on |
| Data extraction | structured information extraction | values + source span + location |
| Double screening / double extraction | ensemble of independent annotators | here: model families × prompts × runs |
| Inter-rater agreement (κ) | ensemble agreement / dispersion | reported for every stage |
| Consensus / third reviewer | aggregation rule / adjudicator model | majority, median, or adjudicator agent, then author |
| Risk of bias (RoB 2, ROBINS-I) | rubric-based judgement | per study, per domain, with quotes |
| Reference standard | ground truth / external labels | extractions from earlier reviews, registry results |
| Known relevant studies | held-out test set for recall | `prior-knowledge/scoping-collection.csv` |
| Meta-analysis | weighted aggregation with uncertainty | random effects, REML + HKSJ |
| Heterogeneity (τ², I²) | between-study variance | how much true effects differ between studies |
| Prediction interval | range for a new study's effect | not the same as the confidence interval |
| Sensitivity analysis | ablation / hyperparameter sweep | the specification space in protocol section 7 |
| Specification curve (multiverse) | results across the full config grid | every combination, sorted by estimate |
| Certainty of evidence (GRADE) | calibrated confidence rating | high / moderate / low / very low |
| Living review | continuously re-run pipeline | scheduled searches, tagged releases |
| Vote counting | — (don't) | tallying studies by direction or p-value; not used |
