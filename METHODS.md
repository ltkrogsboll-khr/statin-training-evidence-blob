# Do statins blunt the cardiorespiratory adaptation to aerobic training? Methods for an open-source evidence blob

**Early work, before the first release.** The git history of this file shows every change.

**Author:** Lasse T. Krogsbøll. The work is done by large-language-model (LLM) agents under the author's supervision;
the author is responsible for every judgement reported. Anyone may reproduce, fork, extend or improve the blob
(section 6).

This document states only what needs saying before the work starts: the claim, what counts as evidence, and the
principles the work follows. Methods are documented next to the code as each stage is built
(`pipeline/<stage>/README.md`), and git shows how they change.

---

## 0. What this is

This is not a systematic review. It is an **open-source evidence blob**: the evidence bearing on one claim, collected,
extracted and described in a public repository, with analyses of it kept apart from the data. It keeps the systematic search and
the PRISMA order of a systematic review, but not the frozen protocol, the single answer or the claim to objectivity.

**The main work is finding and collecting the evidence and presenting it as data that is easy to work with.** That
work ends with the description of each study's quality, which is not rated
([why](pipeline/05_risk_of_bias/README.md#why-descriptions-and-not-ratings)). Tables, analyses and conclusions are made
from the data: by the author, and by anyone else with their own agents, who may choose other outcomes, measures and
weights.

In the general sense, a blob is a lump of everything that bears on the claim, with no verdict attached; in the
computing sense, it is stored data that tools can read, version and build on. Both apply.

It follows five principles:

1. **One claim is fixed** (section 1). Everything else is a pipeline that takes the claim forward one step at a time,
   in the order search, sort, retrieve, extract, risk of bias.
2. **Every method is code and configuration**, and every intermediate result is a file in a public repository: search
   results, where each study was sorted and why, full extraction sheets, risk-of-bias descriptions,
   analysis tables, and a trace of every model call.
3. **The work is done by LLM agents.** Quality is not assured by people re-checking agent output. It is assured by
   **redundancy and measured dispersion**: work is repeated with different models, prompts, runs or whole approaches,
   as suits the step, and the spread of the answers is measured and reported (section 3).
4. **Methodological choices are varied, not hidden.** Choices that someone could reasonably make differently are
   parameters of the pipeline, and results are shown across them.
5. **The blob is never finished.** Searches may be re-run, and the data can change at any time ([releases](#6-open-source-workflow)).
   Others can run their own variants, and those merged here are shown alongside the main one.

### Why
Conventional systematic reviews pay a high price striving for objectivity. Double screening, double extraction and a
frozen protocol make each review slow, so few reviews are updated and many questions are covered by one snapshot, or
by many near-identical snapshots of the same trials. Reviewers are not blank slates: they often know the main studies
before they search. The author group decides the question, the criteria and the analyses, and readers can see those
choices but not what would have happened under others.

The motivation for this approach is that, for most questions, the gain from that ceremony is small compared with its
cost, and that an open pipeline with built-in variation shows the reader more about how solid the answer is than one
author group's single analysis does.

**What the blob claims, and what it does not.** It makes no claim to objectivity. It aims for completeness (all
direct and indirect evidence on the claim) and shareability (everything open, reproducible and free to reuse).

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
The blob does not reduce the claim to one outcome or set a threshold for what size of effect matters. Those choices
are subjective, and readers will differ on them. People form a view on a claim like this by looking at the totality of
the evidence and weighing it by quality and other factors they find important. Its task is to find that
totality and present it transparently, so readers can make up their own minds.

**What is included.** Models describe each study in fixed categories: what was given the statin, who trained, what the
statin was compared with and which outcomes were measured. Code then sorts it by general [rules](RULES.md) and by
[settings for this claim](config/claim.yaml), which say what the claim is about (the target) and which substitutes are
accepted, with a reason for each. A study is *direct* if it is the target on all four, such as a trial of statin vs no
statin in people doing aerobic training with VO2max measured, and *indirect* if it rests on a substitute, such as animals,
no training or exercise capacity. Both are included; a study with something that is neither is not. Direct does not mean
good evidence. No restriction on language, date or publication status.

**Weight is described, not decided.** For each piece of evidence the blob describes what determines how much it
should count (for example design, comparison, size, risk of bias, and how directly it addresses the claim). The author
will arrive at their own conclusion, weighting the various pieces of evidence subjectively; it is one take among
possible others. Others might weight them differently, and they should [add their take](analyses/README.md).

### 1.2 Principles for the analysis
These guide the author's own analyses.
- **Statistics follow best practice and are kept as simple as the question allows:** no naive pooling (for example
  randomised with non-randomised evidence, or single arms across studies), no vote counting, and no tests or models
  that don't fit the data. Advanced methods only where a simpler one would mislead, explained in plain words.
- **Meta-analysis is done where the pooled result has a reasonable interpretation:** across interventions (statins,
  doses, training programmes) and populations when that holds, and across different measures of the same phenomenon,
  but not across different phenomena (for example, estimated exercise capacity from treadmill time is a different
  phenomenon from VO2 measured by gas analysis).
- **All sensible variants are run.** When a result can be expressed in several ways (for example percent change or
  ml/kg/min), every way that makes sense is analysed, to see whether the conclusion changes.
- **Provenance, not pre-declaration.** No variant is fixed in advance as the main result. Every run records its full
  configuration (settings, models, prompts) in `config/`, and the git history shows when each was run and what
  changed. The settings a stage first runs with are a starting point, not a claim to be the right ones. Trust comes
  from provenance, traceability and transparency, combined with comprehensiveness, redundancy and variability in
  methods.

## 2. How the work is done
The pipeline is based on the PRISMA stages, with sorting in place of screening and eligibility. It is not a single pass: a
reference can be added at any time, and each stage works on the references waiting for it. A reference may skip a stage if a
reason is given, and the flow diagram shows it. Every stage works on the best text available, so a study is not left out
because its full text is missing: one that is direct or indirect on its abstract counts as that, marked as resting on the
abstract, until the full text is assessed. What rests on
an abstract alone is always shown as such, because abstracts leave out much and tend to report the striking results.
Each stage's methods, starting settings and what is varied are documented in its folder under `pipeline/` when it
is built. Where agents disagree beyond what a stage tolerates, an adjudicator agent proposes a resolution that
points to the place in the source, and the author decides what remains.

**A stage can have more than one approach.** Two or three ways of doing the same job, for example one strong model
reading a paper or many readings by cheaper ones, can stand side by side, and none is the official one. They use the same
definitions and output format, so they can be swapped and compared, and users can choose, improve or add one. The stage's
folder describes each in the same terms: what it was tested on, how much its answers vary, the errors it tends to make,
what it costs and what is not known. When several are run on the same references, the results are shown for each, and
where they differ is reported as dispersion.

## 3. Quality control without manual re-checking
People do not routinely re-check agent output. This is an experiment: the project tests how far redundancy, measured
dispersion and openness go, and whether systematic human validation turns out to be needed. Either answer is a
result and is reported. Instead of re-checking, the pipeline measures how reliable it is:
- **Dispersion.** The spread of answers across models, prompts, runs and approaches is stored for every item that is
  answered more than once, and reported as a result in itself. A step that asks only once says so, and rests on a pilot
  that measured the spread.
- **Adversarial challenge.** LLM agents are tasked with finding errors, taking on different roles, at every stage of
  the pipeline and in the final write-up. Examples: an author of studies in the field who is sceptical of this method
  and looks for faults; an editor looking for spin or bias in the interpretation; a methodologist checking the
  statistics. Roles, prompts and models are varied. Every challenge and its answer is logged. The author reads the
  challenges and judges which are real errors and which are not, with a reason for each. Real errors are corrected
  as described in section 6, and all challenges, the author's judgements and what came of them are reported.

## 4. Reproducibility
Reproducibility is key, and it covers the human steps too.
- **Human judgement is explicit and logged.** A human steers the process and exercises judgement at several stages
  (for example adjudicating disagreements, judging adversarial challenges, deciding what to run next). Every such
  judgement is logged with what was decided, why, and what it was based on, so the whole blob, including the human
  steps, can be reproduced and questioned.
- **Every model call is recorded and cached**: provider, model and version, date, full prompt, parameters and raw
  output. The cache is kept by the author and is available on request. The repository holds the results and a trace of
  every call (its fingerprint, time, model, outcome and what it was for), so any call can be asked for by its
  fingerprint. Re-running with the cache replays it and calls no model. Running with the cache off is replication, and
  its differences from the cached run are data on model variability. A retired model stays in the record; replacing
  it is a new setting, not a silent swap.
- **Full texts** are never committed, whatever their licence: the repository is not for sharing articles. It stores
  identifiers, retrieval source and a hash of the file used. **Titles and abstracts** are committed, as they appear in
  public databases, so every call can be replayed.
- **Extracted data: values, not prose.** Values from a study (numbers, design features, values read from figures) are
  stored in the project's own structure, each with its location in the paper. Values calculated from them without
  assumptions (for example a standard deviation from a standard error) are stored separately, with the formula and the
  values used; anything that needs an assumption belongs in an analysis. Judgements are published with a reason in the
  agent's own words. The agents quote the passages they rely on; quotes from full texts stay in the author's cache,
  and code checks that none has slipped into a published field.

## 5. Reporting
Reported following PRISMA 2020 with the PRISMA-trAIce items for AI use. Planned outputs: a preprint and a blog post.

## 6. Open-source workflow
- **Repository:** everything lives in this public repository.
- **Variants:** anyone can run the pipeline with their own configuration, searches or criteria, and propose the result
  by pull request or keep it on their own fork. Variants merged here are shown alongside the others, labelled by who made
  them. See [CONTRIBUTING.md](CONTRIBUTING.md).
- **Analyses:** anyone can add their own, signed, in [`analyses/`](analyses/README.md). The website lists them.
- **Releases:** the first release is version 1. Until then everything is early work, kept only in the git history. From
  then on, each version of the data that is reported is a tagged release, archived with a DOI.
- **Updates:** there is no schedule and no budget. Searches are re-run when the author or a contributor does it, and a
  new study can be added at any time. Whoever runs a step pays for its model calls.
- **Corrections:** anyone can correct, remove or add a value by pull request, giving the reason and where in the paper it is found.
  The correction takes precedence and the original value stays visible. Errors that recur across studies are fixed in
  the pipeline, and the stage is re-run. In sorting, what the models read is corrected and the rules then sort the study
  again. Risk-of-bias descriptions can be challenged the same way. The author decides which corrections are merged.
  [How to correct an error](CONTRIBUTING.md#correcting-an-error).
- **Licence:** code under MIT ([LICENSE](LICENSE)); this document, prompts, data and results under CC BY 4.0
  ([LICENSE-content](LICENSE-content)).

## 7. Ethics, funding and competing interests
- Published data only; no ethics approval needed. No funding.
- **Competing interests:** no financial conflicts.

## 8. Where the author and the agents disagree
The blob is built by the author together with LLM agents, and they don't always agree. When the author decides
against an agent's advice on the method, both views and the decision are logged in
[`docs/disagreements.md`](docs/disagreements.md).
