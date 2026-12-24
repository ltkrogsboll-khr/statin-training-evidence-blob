# Pilot: title/abstract screening on the scoping collection

**Run 2026-12-20.** A test of the screening machinery, not screening for the blob. Settings:
[`config/pilot-03_screen_tiab.yaml`](../../config/pilot-03_screen_tiab.yaml).

## What ran
- **Input:** 56 records from the pre-protocol scoping collection (`records.csv`): the 40 in the evidence library and
  the 16 excluded at scoping that have a PMID.
- **Prompts:** three generators (Haiku 5.5, Sonnet 5.5, Opus 5.5) × six framings, each checked pass/fail by Opus 5.5.
  17 of 18 passed at the first attempt; Haiku 5.5's structured prompt passed at the third, after two attempts were
  rejected for widening the rule to training studies without statins. Prompts, rejected attempts and the checker's
  reasons: [`prompts/03_screen_tiab/pilot/`](../../prompts/03_screen_tiab/pilot/). Cost $0.60.
- **Screening:** Haiku 5.5 only, effort medium, 18 prompts × 3 repeats = 3,024 calls by batch. All answered; no
  refusals or cut-off answers. Cost $0.53.

![The pilot run: fan out, then back in](figures/fan.svg)

*Drawn by [`figures/fan.py`](figures/fan.py) from the run's files.*

## What it showed
Results: [`03_screen_tiab/summary.md`](03_screen_tiab/summary.md), [`excluded.md`](03_screen_tiab/excluded.md),
[`decisions.csv`](03_screen_tiab/decisions.csv) and [`combined.csv`](03_screen_tiab/combined.csv).
- Changing the framing or the generator changes an answer about two and a half times as often as asking the same
  prompt again (15.7% and 14.9% of pairs, against 6.4% for repeats), and it is the same ~30 borderline records each
  time. Table: [where the variation comes from](03_screen_tiab/summary.md#where-the-variation-comes-from), also in
  [`variation.csv`](03_screen_tiab/variation.csv).
- Answers split on the borderline records (fat oxidation on a statin, coenzyme Q10 in statin users, a single walk on
  beta-blockers and statins, position papers whose abstracts report no findings), and the reasons given are specific.
  Figure: [answers per record](figures/strip.svg), drawn by [`figures/strip.py`](figures/strip.py).
- Nearly every record was forwarded, including the records excluded at scoping under its narrower VO2max scope.
- The sample has no clear negatives, so the pilot does not show whether screening separates relevant from irrelevant
  records. A real search returns mostly irrelevant records.

## Choices fixed in this run
These were not varied and could be:
- The instructions given to the generators and the checker (in `generate_prompts.py`), written by Claude.
- The list of framings (in the settings), chosen by the author and Claude.
- Effort: medium for screening and generation, high for the checker.

One passed prompt is worth watching: Opus 5.5's sceptic prompt says to exclude records where "neither statins …
nor exercise or fitness responses are meaningfully involved", which read literally is looser than the rule. It was
kept; in this pilot it excluded 2% of answers, in line with the others.

## Second pilot: two models
**Submitted 2026-12-22, collected 2026-12-23.** GPT-6 Luna on the same 56 records and 18 prompts, once each (1,008 answers, $0.13), next to
Haiku's first repeat. Settings: [`config/pilot-two-models.yaml`](../../config/pilot-two-models.yaml). Results:
[`summary.md`](03_screen_tiab_two_models/summary.md), [`decisions.csv`](03_screen_tiab_two_models/decisions.csv) and
[`combined.csv`](03_screen_tiab_two_models/combined.csv).

![The shape of the screening: every record, one panel per model](03_screen_tiab_two_models/screening.svg)

![Close-up of the unresolved records and their nearest neighbours](03_screen_tiab_two_models/screening_closeup.svg)

*Drawn by [`figure.py`](../../pipeline/03_screen_tiab/figure.py) from `combined.csv`.*

- **Correction, 2026-12-23:** two papers without an abstract (PMID 24657681 and 26126054) had the words "No abstract in
  PubMed" in the abstract column and were treated as if they had one. By the rule, a title alone is unresolved, so the
  right counts are 45 clear includes and 11 unresolved. The result files, the figures and the counts below are as run.
- 47 records are clear includes, 9 are [unresolved](03_screen_tiab_two_models/summary.md#unresolved) and none is
  excluded. One of the 9 is unresolved only because it has no abstract.
- The models show doubt differently: Haiku answers unsure (11%, Luna 3%), Luna excludes (7%, Haiku 3%).
- Changing the model changes an answer about as often as changing the prompt (16% of pairs, against 14% for framing and
  13% for generator). Luna was asked once per prompt, so its own noise is not known.
- The models' majorities point opposite ways on one record, lovastatin and muscle damage after a single bout of
  exercise: Haiku sends it on, Luna excludes it.
- This sample has no clear negatives either, so rejection of irrelevant records is still untested.

# Pilot: extraction from abstracts, iteration 1
**Run 2026-12-23.** How much do agents differ when they take the data out of the same abstract, and does the choice of
model and prompt matter? A test of the method, not extraction for the blob. Settings:
[`config/pilot-06_extract.yaml`](../../config/pilot-06_extract.yaml). Method and definitions:
[`pipeline/06_extract/`](../../pipeline/06_extract/README.md); the definitions used here are in the commit that added this
section.

## What ran
- **Input:** 12 abstracts from the scoping collection, picked to be different and difficult.
- **Design:** 3 models (Haiku 5.5, GPT-6 Luna, Opus 5.6) × 3 prompts (one written by each model) × 2 repeats: 18 answers
  per abstract, 216 in all. One call takes out everything in an abstract. All models at effort medium.
- **Prompts:** checked pass/fail by Opus 5.6. Two passed at the first attempt; Haiku's passed at the third, after two were
  rejected for changing the rules. [`prompts/06_extract/pilot/`](../../prompts/06_extract/pilot/).
- All 216 calls gave a usable answer, 8,163 rows. Cost $6.24, of which Opus $5.95.

## What it showed
Results: [`summary.md`](06_extract_abstracts/summary.md), every number in every abstract with what the agents called it in
[`places.csv`](06_extract_abstracts/places.csv), and all rows in [`values.csv`](06_extract_abstracts/values.csv). Figures
below that are not in the summary come from [`findings.py`](06_extract_abstracts/findings.py).

- **The numbers are found; naming and classifying vary.** Two answers from different models find 90% of the same numbers
  and agree on the group for 95% of them, but use the same shared outcome name for 53%.
- **The model matters more than the prompt.** Of the 132 result numbers that at least a third of the answers found, Opus
  found all, Haiku 98.6% and Luna 96.0%. For Opus, changing the prompt changed little more than asking again. Luna did
  worse with the long prompt written by Opus (93.2%) than with its own short one (98.5%).
- **Errors, found by reading the disagreements against the abstracts:**
  - No abstract says that a spread is a standard deviation. Luna called it one in 194 rows and Haiku in 97; Opus never
    did. The summary misses this, since it compares only the numbers in a spread.
  - One abstract says that a decline was blunted to 0.6%. Haiku left out the minus sign in 5 of 6 answers.
  - Luna recorded background statements as rows in four abstracts (three studies and the meta-analysis), noting that
    they were background. Haiku and Opus did so only in the narrative review.
  - The quoted words were not in the abstract for 3% of Luna's rows, 1% of Haiku's and almost none of Opus's.
- **The narrative review** gave 12 to 34 rows, nearly all of them claims without a number. No numbers were made up.
- **Gaps in the definitions:** some agents wrote the words "as reported" as the time; it is not said what the time is when
  something is measured once; it is unclear what counts as training, which comparisons get design tags, and what in a
  review is a row.

## What it does not show
- Agreement is not accuracy. An error made by every agent would be seen only by reading the abstracts, which was done for
  the disagreements and not for everything.
- The abstracts were hand-picked and few, and the figures describe them, not models or prompts in general.
- None of the background statements recorded contained a number, so the risk of taking another study's numbers for the
  paper's own, which is larger in full texts, is untested.

## What was decided
- **Opus 5.6 for extraction.** One misunderstood value can spoil an analysis, and few papers will be included, so the
  strongest model is worth its price.
- **Assumption: stronger models will do at least as well.** The definitions are being improved on Opus's answers, and we
  expect them to work for later and stronger models too. That is untested. Anyone who wants to use another model can add
  it to the settings, run the pilot again and compare.
- **One prompt**, the one Opus writes, since the prompt mattered little for Opus. To be checked again on full texts.
- **Iteration 2:** clearer definitions, then the same abstracts and a few new ones, with all three models and two repeats.
