# Do statins blunt the cardiorespiratory adaptation to aerobic training? Protocol for an open-source, agent-conducted living review

**Protocol version 0.2 (draft), 2026-12-19.** The git history of this file is the amendment log.

**Author:** Lasse T. Krogsbøll. The work is done by large-language-model (LLM) agents under the author's supervision;
the author is responsible for every judgement reported. Anyone may reproduce, fork, extend or improve the review (section 10).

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
Conventional systematic reviews tries to buy objectivity with time. Double screening, double extraction and a frozen
protocol make each review slow, so few reviews are updated and many questions are covered by one snapshot, or by many
near-identical snapshots of the same trials. Reviewers are not blank slates: they often know the main studies before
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

### 1.1 What evidence counts, and how it is weighed
The review does not reduce the claim to one outcome or set a threshold for what size of effect matters. Those choices
are subjective, and readers will differ on them. People form a view on a claim like this by looking at the totality of
the evidence and weighing it by quality and other factors they find important. The review's task is to find that
totality and describe it transparently, so readers can make up their own minds.

**Inclusion rule (bearing).** Evidence is included if its result would be expected to differ depending on whether the
claim is true or false. Mean annual rainfall in Oman would not; a randomised trial of statin vs no statin in people
doing aerobic training would; a retrospective cohort of statin users and non-users in a training programme would, with
less weight.

**Weight is described, not decided.** For each piece of evidence the review describes what determines how much it
should count (for example design, comparison, size, risk of bias, and how directly it addresses the claim). The review
does not combine these into a verdict on the claim.

### 1.2 What is fixed and what varies
| Fixed for the life of the review | Varied, with every variant reported |
|---|---|
| The claim (1) and the inclusion rule (1.1) | Every stage's eligibility details, prompts, models, thresholds and analysis choices (sections 3–7) |
| Weight is described, not decided by the reviewers (1.1) | |
| Statistics follow best practice and are kept as simple as the question allows: no naive pooling (for example randomised with non-randomised evidence, or single arms across studies), no vote counting, and no tests or models that don't fit the data. Advanced methods only where a simpler one would mislead, explained in plain words | |
| Meta-analysis is done where the pooled result has a reasonable interpretation: across interventions (statins, doses, training programmes) and populations when that holds, and across different measures of the same phenomenon, but not across different phenomena | |

**Provenance, not pre-declaration.** No variant is fixed in advance as the main result. Every run records its full
configuration (settings, models, prompts) in `config/`, and the git history shows when each was run and what changed.
The settings a stage first runs with are a starting point, not a claim to be the right ones. Trust comes from
provenance, traceability and transparency, combined with comprehensiveness, redundancy and variability in methods.

## 2. Prior knowledge (disclosure)
Before this protocol the author built an informal collection of human studies of statins and VO2max (PubMed search
2026-12-19, about 400 records screened, 37 kept, most read at abstract level) and searched for existing systematic
reviews. The author has therefore seen the headline results of several likely eligible studies. The list is published
in `prior-knowledge/` so readers can judge its influence.

That collection is **not** the set of included studies. It is used in one way only: as a **recall benchmark** for the
search and screening stages (section 6.3). Every study is found, screened and extracted afresh by the pipeline.

## 3. Eligibility
Any evidence that meets the inclusion rule in 1.1. This includes, among others:
- randomised trials of statin vs no statin or placebo in people doing aerobic training;
- non-randomised comparisons of statin users and non-users doing the same training (non-randomised trials,
  prospective and retrospective cohorts, statin-use subgroups of training trials);
- statin vs no statin on fitness without a training programme;
- cross-sectional comparisons of the fitness of statin users and non-users;
- human studies of skeletal muscle on a statin (for example mitochondrial function, biopsies), without a fitness outcome;
- animal and cell studies of the proposed mechanism;
- case reports, and people's own accounts (for example patient forums, athletes' reports).

Agents rate bearing as well as eligibility, and their disagreement is reported, so that borderline cases are visible
rather than settled silently.

### Other limits
No restriction on language (machine translation), date or publication status.

## 4. Outcomes
There is no primary outcome. Any outcome whose result would bear on the claim (1.1) is included and described. Each
phenomenon is analysed separately; different measures of the same phenomenon may be pooled (1.2). Examples:
- maximal aerobic capacity measured by gas analysis (VO2max/VO2peak);
- estimated exercise capacity (METs, workload-estimated VO2, peak power, time to exhaustion), which is a different
  phenomenon from measured VO2;
- submaximal measures (ventilatory and lactate thresholds, VO2 kinetics);
- skeletal-muscle mitochondrial markers (citrate synthase, respirometry, mitochondrial content, PCr recovery);
- tolerability during training (muscle symptoms, CK, dropout, adherence).

## 5. Pipeline
Each stage reads the previous stage's output files and writes its own. Every stage has a starting point and a
list of axes along which it is varied. File formats and paths are in `pipeline/README.md`.

| # | Stage | Output | Starting point | Varied along |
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

### 6.5 Adversarial challenge
LLM agents are tasked with finding errors, taking on different roles, at every stage of the pipeline and in the final
write-up. Examples: an author of studies in the field who is sceptical of this method and looks for faults; an editor
looking for spin or bias in the interpretation; a methodologist checking the statistics. Roles, prompts and models are
varied. Every challenge and its answer is logged. The author reads the challenges and judges which are real errors
and which are not, with a reason for each. Real errors are fixed through the pipeline, not by hand, and all challenges,
the author's judgements and what came of them are reported.

## 7. Built-in sensitivity analysis (the specification space)
The analysis is run across the combinations of choices below. The result is reported as:
1. a **specification curve**: the estimate and its interval under every combination, ordered by size;
2. a **decomposition** of how much of the spread comes from each axis (for example: does the answer depend more on
   which model extracted the data, or on which studies were eligible?).

| Axis | Starting point | Variants |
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
- **No threshold of importance** is set (1.1). Effect estimates are reported with their uncertainty, and readers judge
  what size matters to them.

## 9. Reproducibility
Reproducibility is key, and it covers the human steps too.
- **Human judgement is explicit and logged.** A human steers the process and exercises judgement at several stages
  (for example adjudicating disagreements, judging adversarial challenges, deciding what to run next). Every such
  judgement is logged with what was decided, why, and what it was based on, so the whole review, including the human
  steps, can be reproduced and questioned.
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
- Report: the specification curve, the dispersion metrics, external-anchor accuracy and recall, all adjudications,
  and the settings of every run.
- Planned outputs: a preprint (medRxiv, if accepted; otherwise OSF Preprints) and a blog post.

## 12. Ethics, funding and competing interests
- Published data only; no ethics approval needed. No funding.
- **Competing interests:** no financial conflicts.

## 13. Open decisions
1. ~~Threshold of importance~~ **Decided 2026-12-19:** none is set; readers judge (1.1).
2. **Model families and versions** for the first runs (proposal: one each from Anthropic, OpenAI and Google, plus one
   open-weights model as a variant). Budget per stage.
3. **Embase and SPORTDiscus access.**
4. **External archive:** Zenodo DOI per release (section 10), OSF, or both. PROSPERO is probably not a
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
`prompts/` and `config/`. Each prompt is versioned, and every run records which prompts and models it used.
