# Do statins blunt the cardiorespiratory adaptation to aerobic training? Protocol for an open-source, agent-conducted living review

**Protocol version 0.2 (draft), 2026-12-19.** The git history of this file is the amendment log.

**Author:** Lasse T. Krogsbøll. The work is done by large-language-model (LLM) agents under the author's supervision;
the author is responsible for every judgement reported. Anyone may reproduce, fork or extend the review (section 10).

---

## 0. What kind of review this is

This is not a conventional systematic review with a frozen protocol. It is an **open-source review**:

1. **One claim is fixed** (section 1). Everything else is a pipeline that takes the claim forward one step at a time,
   in PRISMA order: search, deduplication, screening, full-text eligibility, extraction, risk of bias, synthesis,
   certainty.
2. **Every method is code and configuration**, and every intermediate result is a file in a public repository: search
   results, screening decisions, the list of included studies, full extraction sheets, risk-of-bias judgements,
   analysis tables, and the raw output of every model call.
3. **The work is done by LLM agents.** Quality is not assured by people re-checking agent output. It is assured by
   **redundancy and measured dispersion**: each step is run by several model families, with several prompt phrasings
   and repeated runs, and the spread of their answers is measured and reported (section 6).
4. **Methodological choices are varied, not hidden.** Choices that a reasonable reviewer could make differently
   (model, prompt wording, screening threshold, eligibility variants, analysis model, imputation) are parameters of the
   pipeline. The review reports how much the answer depends on each of them (section 7).
5. **The review is never finished.** Searches are re-run; each run that changes the result is a tagged release.
   Others can run their own variants on branches and forks, and those variants are as visible as the main one.

### Why
Conventional systematic reviews buy objectivity with time. Double screening, double extraction and a frozen
protocol make each review slow, so few reviews are updated and many questions are covered by one snapshot, or by many
near-identical snapshots of the same trials. Reviewers are not blank slates: they know the main studies before
they search. The author group decides the question, the criteria and the analyses, and readers can see those choices
but not what would have happened under others.

The bet here is that, for most questions, the gain from that ceremony is small compared with its cost, and that an
open pipeline with built-in variation shows the reader more about how solid the answer is than one author group's
single analysis does.

## 1. The claim

> **Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.**

The claim circulates in research and in popular health media. It traces mainly to one open-label randomised trial in
which VO2peak rose by about 10% with training alone and about 1.5% with training plus simvastatin 40 mg
(Mikus 2013, PMID 23583255), supported by a proposed mechanism (impaired mitochondrial adaptation).

It matters both ways. If it is false or the effect is small, it may make people who would benefit from a statin hesitate
to start it, or feel that it undermines their training. If it is true, its size needs to be known so it can be weighed
against the cardiovascular benefit of the drug.

No published systematic review addresses the question directly. Existing reviews compare statin plus exercise with
statin alone (Gui 2017, PMID 28436720), statin with placebo without training (Gadowski 2019, PMID 30747563), or
statin-associated muscle symptoms (Mangone 2024, PMID 38384718). A review registered in 2017 with essentially this
question (PROSPERO CRD42017058744) completed screening but no publication was found.

### 1.1 Estimand
The **difference in the training-induced change in VO2max/VO2peak (mL/kg/min) between adults training on a statin and
adults doing the same training without one**, statin minus comparator. A negative value means a smaller gain with the
statin.

The claim is supported if this difference is negative and large enough to matter (section 8); refuted if an
important attenuation can be ruled out; and unresolved otherwise.

### 1.2 What is fixed and what varies
| Fixed for the life of the review | Declared default, varied in sensitivity analyses |
|---|---|
| The claim and the estimand (1, 1.1) | Every stage's eligibility details, prompts, models, thresholds and analysis choices (sections 3–7) |
| The core eligibility frame: adults, statin vs no statin, same aerobic training in both groups, VO2 by gas analysis as primary outcome | Which variants are reported as the main result is fixed in `config/default.yaml` before the stage runs |
| Randomised and non-randomised evidence are never pooled together | |
| No vote counting | |

**Declaring defaults before running.** Before a stage is first run on real data, its default configuration is
committed and pushed, and a timestamped snapshot is archived (Zenodo release or OSF registration) so that the
timestamp does not depend on git alone. Changing a default after that is allowed, but it is a visible commit with a
reason, and the result under the original default stays in the report.

## 2. Prior knowledge (disclosure)
Before this protocol the author built an informal collection of human studies of statins and VO2max (PubMed search
2026-12-19, about 400 records screened, 37 kept, most read at abstract level) and searched for existing systematic
reviews. The author has therefore seen the headline results of several likely eligible studies. The list is published
in `prior-knowledge/` so readers can judge its influence.

That collection is **not** the set of included studies. It is used in one way only: as a **recall benchmark** for the
search and screening stages (section 6.3). Every study is found, screened and extracted afresh by the pipeline.

## 3. Eligibility (declared defaults)

### 3.1 Participants
Adults (≥18 years), with or without disease. Athletes included.

### 3.2 Exposure
Any statin, any dose, taken during the training period, started for the study or taken long-term.

### 3.3 Training
A structured aerobic programme (continuous, interval, or combined aerobic and resistance) lasting **≥4 weeks**
*(variant: ≥8 weeks)*, the **same programme in the statin and comparison groups**. Resistance-only training is
outside this claim.

### 3.4 Comparator
The same training without a statin: placebo, no treatment, or non-users. Co-interventions only if the same in both
groups; in factorial designs every pair of arms that differs only by the statin is eligible.

### 3.5 Designs
| Stream | Designs | Use |
|---|---|---|
| **A. Randomised** | Statin vs no statin/placebo, training in both groups (parallel, factorial, crossover) | Primary |
| **B. Non-randomised** | Users vs non-users completing the same programme: non-randomised trials, cohorts (for example cardiac rehabilitation), statin-use subgroups of training trials | Secondary, never pooled with A *(variant: prospective only)* |

**Excluded:** no training programme; cross-sectional comparisons; uncontrolled before-after studies; statin vs statin
without a statin-free group; withdrawal studies; animal and cell studies; reviews and commentary without original data.
Conference abstracts and registry results are eligible and flagged *(variant: excluded)*.

### 3.6 Other limits
No restriction on language (machine translation), date or publication status.

## 4. Outcomes
- **Primary:** change in VO2max/VO2peak measured by gas analysis (mL/kg/min; L/min if only that is reported).
- **Secondary:** (1) estimated exercise capacity (METs, workload-estimated VO2, peak power, time to exhaustion),
  analysed separately; (2) submaximal measures (ventilatory/lactate threshold, VO2 kinetics); (3) skeletal-muscle
  mitochondrial markers (citrate synthase, respirometry, mitochondrial content, PCr recovery), each separately and
  read as mechanism; (4) tolerability during training (muscle symptoms, CK, dropout, adherence).

## 5. Pipeline
Each stage reads the previous stage's output files and writes its own. Every stage has a declared default and a
list of axes along which it is varied. File formats and paths are in `pipeline/README.md`.

| # | Stage | Output | Default | Varied along |
|---|---|---|---|---|
| 1 | **Search** | records per source and query, with retrieval date | Hand-written strategies for PubMed, CENTRAL, Europe PMC (incl. preprints), ClinicalTrials.gov, WHO ICTRP; Embase/SPORTDiscus if accessible | Query formulations written independently by several models; with/without forward and backward citation searching (OpenAlex) |
| 2 | **Deduplication** | one row per unique record, with its source rows | DOI/PMID match, then fuzzy title+year | Matching threshold |
| 3 | **Title/abstract screening** | per record: every model×prompt×run decision with reason | 3 model families × 2 prompt phrasings × 2 runs; record goes forward if **any** run includes it | Inclusion rule (any / majority / estimated probability ≥ threshold); models; prompts |
| 4 | **Full-text retrieval** | full text or "not retrievable" per record; files are not committed (copyright), only identifiers and hashes | Open-access sources first (PMC, Unpaywall, Europe PMC), then the author's institutional access | — |
| 5 | **Full-text eligibility** | per study: decision, criterion failed, verbatim quote | As stage 3; include if the **majority** includes, items without majority go to adjudication | Inclusion rule; eligibility variants from section 3 |
| 6 | **Extraction** | per study, per value: every pipeline's value with verbatim source passage and location | 3 model families × 2 runs, structured form (`pipeline/06_extract/form.yaml`); consensus value = median of agreeing values | Consensus rule; models; prompts; figure-digitised values in/out |
| 7 | **Risk of bias** | per study, per domain: every pipeline's judgement with quotes | RoB 2 (stream A), ROBINS-I (stream B, confounders: age, sex, baseline fitness, disease and CV risk, body mass, adherence); 3 families; modal judgement | Models; consensus rule |
| 8 | **Synthesis** | effect estimates, forest plots, specification curve | Random effects, REML with HKSJ intervals, 95% prediction interval if ≥3 studies; MD in mL/kg/min | Section 7 |
| 9 | **Certainty and interpretation** | GRADE-style judgement per stream with reasons | 3 model families + author | — |
| 10 | **Report** | PRISMA flow diagram, tables and text generated from the files | — | — |

**Adjudication.** Where pipelines disagree beyond a stage's tolerance, an adjudicator agent sees all answers and the
source text and proposes a resolution with quotes. The author decides what remains and every such decision is logged
with a reason. The count of adjudicated items per stage is reported.

**Consistency checks (stage 6).** Change scores, SDs, CIs and p-values are re-derived from other reported values where
possible; SE/SD confusion, units (mL/kg/min vs L/min) and randomised vs analysed numbers are checked. Values that do not
reproduce are flagged and go to adjudication.

**Missing data.** Missing statistics are requested from study authors (email drafted by an agent, sent by the author).
Otherwise SDs of change are imputed with a correlation taken from studies that allow it (0.5 if none), and the
correlation is a sensitivity axis.

## 6. Quality control without manual re-checking
People do not routinely re-check agent output. Instead the pipeline measures how reliable it is.

### 6.1 Dispersion
For every item at every stage the spread across models, prompts and runs is stored and summarised:
- screening and eligibility: agreement (Fleiss' kappa or Gwet's AC1) across pipelines, and per-record share of
  include votes;
- extraction: per-value agreement (exact match rate, and ICC for continuous values) and the range across pipelines;
- risk of bias: agreement per domain.

Disagreement is reported as a result in itself, by stage, by model family and by prompt.

### 6.2 External anchors
Agreement between models measures consistency, not accuracy. Accuracy is estimated against values other people
extracted: published reviews that extracted from the same studies (for example Gui 2017, Gadowski 2019, Mangone 2024),
headline values in abstracts, and results posted in trial registries.

### 6.3 Recall benchmark
The pre-protocol collection (section 2) and studies included in earlier reviews are used to estimate the recall of
search and screening. A known relevant study the pipeline misses is reported, and the stage is fixed in the open, not
by hand-adding the study.

### 6.4 Audit sample (optional)
The author may audit a random sample of items at a stage, to estimate the error rate. This is a measurement, reported
with its sample size, not a correction pass: errors found are reported and then fixed by changing the pipeline.

## 7. Built-in sensitivity analysis (the specification space)
The analysis is run across the combinations of choices below. The result is reported as:
1. the **default** estimate (the declared defaults);
2. a **specification curve**: the estimate and its interval under every combination, ordered by size;
3. a **decomposition** of how much of the spread comes from each axis (for example: does the answer depend more on
   which model extracted the data, or on which studies were eligible?).

| Axis | Default | Variants |
|---|---|---|
| Screening/eligibility models | all 3 families | each family alone |
| Prompt phrasing | both | each alone |
| Inclusion rule | any (T/A), majority (full text) | majority / unanimous |
| Minimum training duration | 4 wk | 8 wk |
| Stream B scope | all non-randomised designs | prospective only |
| Abstracts and registry-only results | included | excluded |
| Extraction consensus | median of agreeing pipelines | each family alone |
| Figure-digitised values | included | excluded |
| Imputed SD correlation | from data, else 0.5 | 0.3, 0.7 |
| Meta-analytic model | REML + HKSJ | DerSimonian–Laird; fixed effect; Bayesian with weakly informative prior on τ |
| Effect measure | MD (mL/kg/min) | ratio of means |
| Risk of bias | all studies | low/some concerns only |
| Open-label trials (A) | included | excluded |
| Crossover trials | paired if possible, else first period | first period only |

Stream A and stream B are never pooled together under any combination. Mitochondrial markers use SMD of change.
Small-study effects (funnel plot, Egger) only with ≥10 studies. Pre-specified subgroups, descriptive if fewer than
10 studies: lipophilic vs hydrophilic statin; high vs moderate/low intensity; with vs without established CVD;
interval vs continuous training; statin started for the study vs long-term.

**No vote counting.** Studies that cannot be pooled are described by their effect estimates and intervals, never by
direction or significance, and results are never summarised by counting studies.

## 8. Interpretation
- Certainty is graded GRADE-style per stream for the primary outcome.
- **Threshold of importance:** an attenuation of **1.75 mL/kg/min (0.5 MET)** in the training gain is the smallest
  effect taken to matter for a person deciding about a statin *(open decision, section 13)*. The interval, and the
  share of the specification curve beyond it, are read against this threshold: important attenuation likely, unlikely,
  or not ruled out.

## 9. Reproducibility
- **Pinned models.** Every call records provider, model identifier and version, date, full prompt, parameters, input
  hash and raw output.
- **Response cache.** Raw responses are stored (`data/raw/`, JSON Lines) keyed by a hash of model, parameters,
  prompt and input. Re-running the pipeline replays the cache, so anyone can reproduce every downstream number exactly
  without API access. Running with the cache off is **replication**, and its differences from the cached run are
  themselves data on model variability.
- **Model retirement.** When a model is withdrawn, its cached output remains the record; a replacement model is a new
  axis value, not a silent swap.
- **Full texts** are not committed (copyright). The repository stores identifiers, retrieval source and a hash of the
  file used, and scripts to fetch open-access versions.

## 10. Open-source workflow
- **Repository:** everything in sections 5–9 lives in the public repository. Code under MIT licence; protocol, data,
  prompts and results under CC BY 4.0.
- **Branches and forks:** anyone can run the pipeline with their own configuration (`config/<name>.yaml`), their own
  searches, criteria or analyses, and propose it by pull request or publish it on their own fork. Variants proposed by
  others are run and shown in the specification curve, labelled as such.
- **Releases:** each analysis run that is reported is a tagged release, archived with a DOI.
- **Living updates:** searches are re-run on a schedule (default every 6 months) and when someone reports a new study.
  A new release is made when the included studies or the estimate change.
- **Issues:** errors in screening, extraction or analysis can be reported by anyone as GitHub issues. Fixes go through
  the pipeline, not by hand-editing outputs.

## 11. Reporting
- PRISMA 2020 with the PRISMA-trAIce items for AI use; the flow diagram is generated from the decision files.
- Report: the default result, the specification curve, the dispersion metrics, external-anchor accuracy and recall,
  all adjudications and changes to defaults.
- Planned outputs: a preprint (medRxiv, if accepted; otherwise OSF Preprints) and a blog post.

## 12. Ethics, funding and competing interests
- Published data only; no ethics approval needed. No funding.
- **Competing interests:** no financial conflicts.

## 13. Open decisions
1. **Threshold of importance:** 1.75 mL/kg/min (0.5 MET) as placeholder; alternatives 1 mL/kg/min, or a relative
   threshold (for example a third of the training gain).
2. **Model families and versions** for the defaults (proposal: one each from Anthropic, OpenAI and Google, plus one
   open-weights model as a variant). Budget per stage.
3. **Embase and SPORTDiscus access.**
4. **External timestamp:** Zenodo release per declared default, OSF registration, or both. PROSPERO is probably not a
   fit for a review without a frozen protocol.
5. **Contacting the 2017 PROSPERO team** (CRD42017058744).
6. **Audit sample (6.4):** whether to do one, and at which stages.
7. ~~Repository visibility~~ **Decided 2026-12-19:** public from the first commit, so the protocol's full history is
   visible before any result exists.

---

## Appendix A. Search strategies
`pipeline/01_search/`. To be written and tested before stage 1 runs.

## Appendix B. Extraction form
`pipeline/06_extract/form.yaml`. To be written before stage 6 runs.

## Appendix C. Prompts and models
`prompts/` and `config/default.yaml`. Each prompt is versioned; the default prompt set for a stage is declared before
the stage runs.
