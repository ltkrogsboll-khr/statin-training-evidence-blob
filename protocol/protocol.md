# Do statins attenuate the cardiorespiratory response to aerobic exercise training? Protocol for a systematic review and meta-analysis conducted with large-language-model agents

**Protocol version 0.1 (draft), 2026-12-19.** Not yet frozen. To be registered on OSF (and optionally PROSPERO) before
any screening or data extraction under this protocol starts.

**Author:** Lasse T. Krogsbøll. Conduct by LLM agents under the author's supervision; the author is responsible for
every judgement reported.

---

## 1. Background and rationale

Statins are among the most prescribed drugs in the world, and regular aerobic exercise is a cornerstone of
cardiovascular prevention. Many people who are advised to take a statin are also advised to exercise.

A claim circulates in research and in popular health media that statins **blunt the adaptations to aerobic exercise
training**, so that a person who starts a statin gains less cardiorespiratory fitness from the same training. The claim
traces mainly to one open-label randomised trial in which VO2peak rose by about 10% with training alone and about 1.5%
with training plus simvastatin 40 mg (Mikus 2013, PMID 23583255), supported by a proposed mechanism (impaired
mitochondrial adaptation).

The claim matters in both directions:
- **If it is false or the effect is small**, it may make people who would benefit from a statin hesitate to start it,
  or feel that taking it undermines their training.
- **If it is true**, its size needs to be known, so that patients and clinicians can weigh it against the
  cardiovascular benefit of the drug.

No published systematic review addresses this question directly. Existing systematic reviews compare statin plus
exercise with statin alone (Gui 2017, PMID 28436720), statin with placebo without a training programme (Gadowski 2019,
PMID 30747563), or statin-associated muscle symptoms (Mangone 2024, PMID 38384718). A review registered in 2017 with
essentially this question (PROSPERO CRD42017058744) completed screening but no publication was found.

**Objective:** to estimate how much, if at all, statin treatment changes the improvement in cardiorespiratory fitness
produced by aerobic exercise training in adults, and how certain that estimate is.

## 2. Prior knowledge of the literature (disclosure)

Before writing this protocol the author built an informal collection of human studies of statins and VO2max
(PubMed search 2026-12-19, about 400 records screened by title/abstract, 37 records kept, most read at abstract level),
and ran a supplementary search for systematic reviews on the same day. The author has therefore seen the headline
results of several eligible studies.

To limit the influence of this:
- the collection is **not** used as the set of included studies; all screening and extraction is redone from new
  searches under this protocol;
- eligibility, outcomes, effect measures, analyses and the threshold for interpreting results are fixed here before
  any extraction under the protocol;
- any change after registration is reported with its date and reason (section 13).

## 3. Eligibility criteria

### 3.1 Participants
Adults (≥18 years), with or without disease (healthy, dyslipidaemia, metabolic syndrome, diabetes, coronary heart
disease, heart failure, other conditions). Athletes included.

### 3.2 Exposure
Statin treatment (any statin, any dose) taken during the training period, either started for the study or taken
long-term.

### 3.3 Training
A structured aerobic exercise training programme (continuous, interval or combined aerobic and resistance training),
supervised or prescribed, lasting **at least 4 weeks**, **with the same programme in the statin and comparison groups**.

### 3.4 Comparator
The same training without a statin: placebo, no treatment, or people not taking statins.

Co-interventions are allowed only if they are the same in both groups, so that the comparison differs only by the
statin. In factorial designs, every pair of arms that differs only by the statin is eligible (for example, statin +
supplement vs supplement alone).

### 3.5 Study designs

| Stream | Designs | Use |
|---|---|---|
| **A. Randomised** | Trials that randomise people to statin or no statin/placebo, with training in both groups (parallel, factorial or crossover) | Primary analysis |
| **B. Non-randomised** | Statin users vs non-users who complete the same training programme: non-randomised controlled trials, prospective or retrospective cohorts (for example cardiac rehabilitation), statin-use subgroups within training trials | Secondary analysis, never pooled with stream A |

**Excluded:** studies without a training programme (fitness on the drug alone); cross-sectional comparisons of users
and non-users; uncontrolled before-after studies; statin vs statin comparisons with no statin-free group; statin
withdrawal studies; animal and cell studies; narrative reviews, editorials and letters without original data.
Conference abstracts and trial registrations with results are eligible; they are flagged and tested in a sensitivity
analysis.

### 3.6 Other limits
No restriction on language (machine translation), publication date or publication status.

## 4. Outcomes

### 4.1 Primary outcome
**Change in VO2max or VO2peak from before to after training, measured by gas analysis** (mL/kg/min; L/min if only
that is reported).

### 4.2 Secondary outcomes
1. **Estimated exercise capacity:** METs or VO2 estimated from treadmill or cycle workload, peak power, time to
   exhaustion. Analysed separately from measured VO2.
2. **Submaximal cardiorespiratory measures:** ventilatory or lactate threshold, VO2 kinetics.
3. **Skeletal muscle mitochondrial adaptations (surrogate, mechanistic):** citrate synthase activity, mitochondrial
   respiratory capacity (high-resolution respirometry), mitochondrial content (mtDNA, protein markers), phosphocreatine
   recovery by 31P-MRS. Each marker analysed separately; these are interpreted as mechanism, not as outcomes that matter
   to people.
4. **Tolerability during training:** muscle symptoms, creatine kinase, withdrawal from training, adherence to training.

## 5. Information sources and search
- **Databases:** MEDLINE (PubMed), Embase (if accessible; otherwise noted as a limitation), Cochrane CENTRAL, Europe PMC
  including preprints (medRxiv, bioRxiv, SportRxiv), SPORTDiscus (if accessible).
- **Trial registries:** ClinicalTrials.gov, WHO ICTRP (for unpublished and ongoing trials, and results posted in registries).
- **Citation searching:** reference lists of included studies and relevant reviews; forward citation searching of
  included studies (OpenAlex or Europe PMC).
- **Search concepts:** (statins, by class and drug name, free text and subject headings) AND (exercise training, aerobic,
  endurance, interval training, cardiac rehabilitation, physical training) AND (VO2, oxygen uptake, cardiorespiratory
  fitness, aerobic capacity, exercise capacity, METs, mitochondria, citrate synthase). No study-design filter.
  Full strategies for every source go in Appendix A before registration.
- The date of every search is recorded; searches are re-run before the final analysis.

## 6. Agent-based conduct and verification

### 6.1 Principles
- Every judgement (include/exclude, extracted value, risk-of-bias rating) is made by at least **two independent
  pipelines** using **different model families**. They have no access to each other's output.
- Every judgement is logged with the model name and version, date, prompt, settings, and **the verbatim source text
  it relies on** (page, table or figure).
- The author writes the protocol and prompts, settles disagreements that the agents cannot resolve, and is responsible
  for all interpretation. Routine manual double-checking of agent output is **not** done. Instead the error rate is
  **measured and reported** (6.5).

### 6.2 Screening
- **Titles and abstracts:** two pipelines screen every record against section 3. A record goes to full-text review if
  either pipeline includes it.
- **Full texts:** two pipelines assess eligibility, each giving the reason for exclusion with a quote.
- **Disagreements:** a third agent with access to both decisions and the source text proposes a resolution with
  verbatim evidence; the author makes the final decision on any that remain. The number of disagreements at each stage
  is reported.

### 6.3 Data extraction
- Two pipelines extract independently from the full text using a structured form (Appendix B): study design,
  population, statin and dose, training programme (type, frequency, intensity, duration, supervision, adherence),
  comparator, co-interventions, and for each outcome the number of participants, baseline and post-training means and
  SDs, change scores, and any between-group effect estimates with confidence intervals.
- Each value is stored with its verbatim source passage and location.
- Values read from figures are extracted with a digitising tool and flagged.

### 6.4 Consistency checks run by agents
- **Re-derivation:** where reported values allow it, change scores, SDs, confidence intervals and p-values are
  recalculated from other reported values; values that do not reproduce are flagged.
- **Unit and scale checks:** SE vs SD, mL/kg/min vs L/min, per-protocol vs randomised numbers.
- Flagged values go to the third agent and then to the author, as in 6.2.

### 6.5 Measuring agent accuracy (external reference)
Because agreement between models measures consistency, not accuracy, extraction is also checked against data that
other people extracted independently:
- values reported in published systematic reviews that extracted data from the same studies (for example Gui 2017,
  Gadowski 2019, Mangone 2024);
- headline values in abstracts and in trial-registry result postings.

Discrepancy rates against these references are reported for screening (where a reference exists) and for extraction.

### 6.6 Missing data
Missing statistics are requested from study authors by email (drafted by an agent, sent by the author). If they are
not available, SDs of change are imputed from a correlation coefficient taken from included studies that report enough
data (or 0.5 if none do), and the choice is tested in a sensitivity analysis.

## 7. Risk of bias
- **Stream A:** RoB 2 (Cochrane risk-of-bias tool for randomised trials), for the effect of assignment.
- **Stream B:** ROBINS-I (or ROBINS-E), with confounders specified in advance: age, sex, baseline fitness, baseline
  disease and cardiovascular risk, body mass, training adherence.
- Assessed by two agent pipelines with verbatim support for each signalling question; disagreements resolved as in 6.2.

## 8. Effect measures
- **Primary:** mean difference between groups in the change in VO2 (mL/kg/min), statin minus comparator. A negative
  value means a smaller fitness gain with the statin.
- **Also reported:** the same difference as a ratio of means (relative change), so that studies of people with
  different baseline fitness can be compared.
- **Crossover trials:** paired analysis if data allow; otherwise the first period only.
- **Mitochondrial markers:** standardised mean difference in change (units differ between laboratories), each marker
  separately.

## 9. Synthesis
- **Stream A and stream B are analysed separately and never pooled together.**
- **Meta-analysis:** random-effects (REML with Hartung–Knapp–Sidik–Jonkman confidence intervals), with 95% CIs and a
  95% prediction interval when there are at least 3 studies. Heterogeneity reported as tau² and I².
- **Studies that cannot be pooled** are described by their effect estimates and confidence intervals, not by
  direction or significance.
- **No vote counting.** Results are not summarised by counting studies that did or did not find an effect.
- **Overlapping populations:** when several reports share a cohort, one report per outcome is used (the most complete).

### 9.1 Pre-specified subgroups (exploratory, reported descriptively if fewer than 10 studies)
- Lipophilic (atorvastatin, simvastatin, lovastatin, fluvastatin) vs hydrophilic (rosuvastatin, pravastatin) statins
- Statin intensity (high vs moderate/low)
- Population: without vs with established cardiovascular disease
- Training type: interval vs continuous
- Statin started for the study vs taken long-term

### 9.2 Sensitivity analyses
- Excluding open-label trials (stream A)
- Excluding studies at high risk of bias
- Excluding conference abstracts and registry-only results
- Alternative correlation for imputed SDs (0.3, 0.7)
- Fixed-effect model
- Studies where VO2 values were read from figures excluded

### 9.3 Small-study effects
Funnel plot and Egger's test only if there are at least 10 studies in an analysis.

## 10. Interpretation and certainty
- Certainty of evidence for the primary outcome is graded with GRADE, separately for streams A and B.
- **Threshold of importance:** an attenuation of **1.75 mL/kg/min (0.5 MET)** in the training-induced gain is taken as
  the smallest effect that would matter to a person deciding about a statin [open decision, see section 14]. The
  confidence interval is interpreted against this threshold, so that the conclusion can say whether an important
  attenuation is likely, unlikely, or cannot be ruled out.

## 11. Reporting and sharing
- Reported following PRISMA 2020, with the PRISMA-trAIce items for the use of AI.
- PRISMA flow diagram generated from the decision logs.
- Shared publicly (OSF): protocol and any amendments, search strategies and results, all prompts, model versions and
  settings, all agent output and decision logs, extraction data, analysis code.
- Planned publication as a preprint (medRxiv, if accepted; otherwise OSF Preprints).

## 12. Ethics, funding and competing interests
- Uses published data only; no ethics approval needed.
- No funding.
- **Competing interests:** no financial conflicts.

## 13. Amendments
Any change after registration is listed with its date, what changed, and why, and reported in the review.

## 14. Open decisions before the protocol is frozen
1. **Threshold of importance** (section 10): 1.75 mL/kg/min (0.5 MET) is a placeholder. Alternatives: 1 mL/kg/min, or
   a relative threshold (for example, losing a third of the training gain).
2. **Stream B scope:** include retrospective cohorts and statin-use subgroups of training trials (as drafted), or
   only prospective comparisons?
3. **Minimum training duration:** 4 weeks (as drafted), or 8?
4. **Resistance-only training:** excluded as drafted (the question is aerobic adaptation). A separate review could
   address strength.
5. **Embase and SPORTDiscus access:** available or not.
6. **Registration:** OSF only, or OSF plus PROSPERO (PROSPERO accepts registration before data extraction starts).
7. **Contacting the 2017 PROSPERO team** (CRD42017058744) before registration.

---

## Appendix A. Search strategies
To be written and tested before registration.

## Appendix B. Data extraction form
To be written before registration.

## Appendix C. Agent pipelines
Models, versions, prompts and settings for each step; to be fixed before registration.
