# Do statins blunt the fitness gains from aerobic training?

An open-source, agent-conducted living review of one claim:

> **Statins blunt the improvement in cardiorespiratory fitness produced by aerobic exercise training.**

**Version 0.3 (draft), 2026-12-20.** This README is the protocol. Its git history is the amendment log; each reported
run is a tagged release. No pipeline stage has run yet.

**Author:** Lasse T. Krogsbøll. The work is done by large-language-model (LLM) agents under the author's supervision;
the author is responsible for every judgement reported. Anyone may reproduce, fork, extend or improve the review
(section 6).

This document states only what needs saying before the work starts: the claim, what counts as evidence, and the
principles the work follows. Methods are documented next to the code as each stage is built
(`pipeline/<stage>/README.md`), and git shows how they change.

| | |
|---|---|
| **Pipeline** | [`pipeline/`](pipeline/README.md), one folder per PRISMA stage |
| **Run settings** | [`config/`](config/) |
| **Results** | `data/` (none yet) |
| **Flow diagram** | [`docs/prisma-flow.md`](docs/prisma-flow.md) (draft sketch) |
| **Glossary** | [`docs/glossary.md`](docs/glossary.md): review methods ↔ ML terms |

---

## 0. What kind of review this is

This is not a conventional systematic review with a frozen protocol. It is an **open-source living review**:

1. **One claim is fixed** (section 1). Everything else is a pipeline that takes the claim forward one step at a time,
   in PRISMA order: search, deduplication, screening, full-text eligibility, extraction, risk of bias, synthesis.
2. **Every method is code and configuration**, and every intermediate result is a file in a public repository: search
   results, screening decisions, the list of included studies, full extraction sheets, risk-of-bias judgements,
   analysis tables, and the raw output of every model call.
3. **The work is done by LLM agents.** Quality is not assured by people re-checking agent output. It is assured by
   **redundancy and measured dispersion**: each step is run by several model families, with several prompt phrasings
   and repeated runs, and the spread of their answers is measured and reported (section 3).
4. **Methodological choices are varied, not hidden.** Choices that a reasonable reviewer could make differently are
   parameters of the pipeline, and results are shown across them.
5. **The review is never finished.** Searches may be re-run; each run that changes the result is a tagged release.
   Others can run their own variants on branches and forks, and those variants are as visible as the main one.

### Why
Conventional systematic reviews pay a high price striving for objectivity. Double screening, double extraction and a
frozen protocol make each review slow, so few reviews are updated and many questions are covered by one snapshot, or
by many near-identical snapshots of the same trials. Reviewers are not blank slates: they often know the main studies
before they search. The author group decides the question, the criteria and the analyses, and readers can see those
choices but not what would have happened under others.

The motivation for this approach is that, for most questions, the gain from that ceremony is small compared with its
cost, and that an open pipeline with built-in variation shows the reader more about how solid the answer is than one
author group's single analysis does.

**What the review claims, and what it does not.** It makes no claim to objectivity. It aims for completeness (all
evidence with a bearing on the claim) and shareability (everything open, reproducible and free to reuse).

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
totality and present it transparently, so readers can make up their own minds.

**Inclusion rule (bearing).** Evidence is included if its result would be expected to differ depending on whether the
claim is true or false. Mean annual rainfall in Oman would not; a randomised trial of statin vs no statin in people
doing aerobic training would; a retrospective cohort of statin users and non-users in a training programme would also,
even though most readers will give it less weight. Other evidence with a bearing includes, among others, statin vs no
statin without training, cross-sectional comparisons, human muscle studies, animal and cell studies, case reports and
people's own accounts. Agents rate bearing, and their disagreement is reported, so that borderline cases are visible
rather than settled silently. No restriction on language, date or publication status.

**Weight is described, not decided.** For each piece of evidence the review describes what determines how much it
should count (for example design, comparison, size, risk of bias, and how directly it addresses the claim). The author
will arrive at their own conclusion, weighting the various pieces of evidence subjectively; it is one take among
possible others. Others might weight them differently, and they should add a branch with their take.

### 1.2 Principles for the analysis
- **Statistics follow best practice and are kept as simple as the question allows:** no naive pooling (for example
  randomised with non-randomised evidence, or single arms across studies), no vote counting, and no tests or models
  that don't fit the data. Advanced methods only where a simpler one would mislead, explained in plain words.
- **Meta-analysis is done where the pooled result has a reasonable interpretation:** across interventions (statins,
  doses, training programmes) and populations when that holds, and across different measures of the same phenomenon,
  but not across different phenomena (for example, estimated exercise capacity from treadmill time is a different
  phenomenon from VO2 measured by gas analysis).
- **Provenance, not pre-declaration.** No variant is fixed in advance as the main result. Every run records its full
  configuration (settings, models, prompts) in `config/`, and the git history shows when each was run and what
  changed. The settings a stage first runs with are a starting point, not a claim to be the right ones. Trust comes
  from provenance, traceability and transparency, combined with comprehensiveness, redundancy and variability in
  methods.

## 2. How the work is done
The pipeline follows the PRISMA stages. Each stage reads the previous stage's output files and writes its own; its
methods, starting settings and what is varied are documented in its folder under `pipeline/` when it is built. Where
agents disagree beyond what a stage tolerates, an adjudicator agent proposes a resolution with quotes from the source,
and the author decides what remains.

## 3. Quality control without manual re-checking
People do not routinely re-check agent output. This is an experiment: the review tests how far redundancy, measured
dispersion and openness go, and whether systematic human validation turns out to be needed. Either answer is a
result and is reported. Instead of re-checking, the pipeline measures how reliable it is:
- **Dispersion.** The spread of answers across models, prompts and runs is stored for every item and reported as a
  result in itself.
- **Adversarial challenge.** LLM agents are tasked with finding errors, taking on different roles, at every stage of
  the pipeline and in the final write-up. Examples: an author of studies in the field who is sceptical of this method
  and looks for faults; an editor looking for spin or bias in the interpretation; a methodologist checking the
  statistics. Roles, prompts and models are varied. Every challenge and its answer is logged. The author reads the
  challenges and judges which are real errors and which are not, with a reason for each. Real errors are fixed through
  the pipeline, not by hand, and all challenges, the author's judgements and what came of them are reported.

## 4. Reproducibility
Reproducibility is key, and it covers the human steps too.
- **Human judgement is explicit and logged.** A human steers the process and exercises judgement at several stages
  (for example adjudicating disagreements, judging adversarial challenges, deciding what to run next). Every such
  judgement is logged with what was decided, why, and what it was based on, so the whole review, including the human
  steps, can be reproduced and questioned.
- **Every model call is recorded and cached** in `data/raw/<stage>.jsonl`: provider, model and version, date, full
  prompt, parameters and raw output. Re-running replays the cache, so anyone can reproduce every downstream number
  without API access. Running with the cache off is replication, and its differences from the cached run are data on
  model variability. A retired model stays in the record; replacing it is a new setting, not a silent swap.
- **Full texts** are not committed (copyright). The repository stores identifiers, retrieval source and a hash of the
  file used.

## 5. Reporting
Reported following PRISMA 2020 with the PRISMA-trAIce items for AI use. Planned outputs: a preprint and a blog post.

## 6. Open-source workflow
- **Repository:** everything lives in this public repository.
- **Branches and forks:** anyone can run the pipeline with their own configuration, searches, criteria or analyses,
  and propose it by pull request or publish it on their own fork. Variants proposed by others are run and shown
  alongside the others, labelled as such. See [CONTRIBUTING.md](CONTRIBUTING.md).
- **Releases:** each analysis run that is reported is a tagged release, archived with a DOI.
- **Living updates:** searches are re-run on a schedule and when someone reports a new study.
- **Issues:** errors in screening, extraction or analysis can be reported by anyone as GitHub issues. Fixes go through
  the pipeline, not by hand-editing outputs.
- **Licence:** code under MIT ([LICENSE](LICENSE)); this document, prompts, data and results under CC BY 4.0
  ([LICENSE-content](LICENSE-content)).

## 7. Ethics, funding and competing interests
- Published data only; no ethics approval needed. No funding.
- **Competing interests:** no financial conflicts.

## 8. Where the author and the agents disagree

The review is built by the author together with LLM agents, and they don't always agree. When the author decides
against an agent's advice on something that matters for the method, both views are written down here, with the
author's decision. Neither side is assumed to be right; some of these are open questions the review itself may answer.

**1. Checking accuracy against an outside reference (2026-12-20).**
*Author:* no human-labelled validation and no comparison with values extracted by others. Varying models, prompts,
repeats and combining rules is enough to see the truth, and LLMs with that much redundancy check better than humans
do. Errors that remain will show up downstream and in the open.
*Agent (Claude):* agreed that routine human re-checking isn't needed. Disagreed that variation alone is enough: an
error every model and prompt makes in the same way produces no disagreement, so it can't be seen from inside the
system. It suggested comparing results with independent data (for example, the trials in published reviews, or
values other reviewers extracted) as a cheap outside check, and noted that without one the review can't measure
whether human validation is needed, only wait for errors to be found.
*Decision:* no outside reference. Revisit if readers or later stages turn up errors.

## Repository layout
```
README.md          this document: the protocol (git history = amendment log)
config/            settings of each run
prompts/           versioned prompts, one folder per stage
pipeline/NN_stage/ code and methods for each stage
data/NN_stage/     output of each stage, committed
data/raw/          cached raw model responses (JSON Lines), committed
docs/              flow diagram, glossary and notes
```
