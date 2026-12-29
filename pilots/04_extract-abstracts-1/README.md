# Pilot: extraction from abstracts, iteration 1
**Run 2026-12-23.** How much do agents differ when they take the data out of the same abstract, and does the choice of
model and prompt matter? A test of the method, not extraction for the blob. Settings:
[`config.yaml`](config.yaml). Method and definitions:
[`pipeline/04_extract/`](../../pipeline/04_extract/README.md); the definitions used here are in the commit that added this
section.

## What ran
- **Input:** 12 abstracts from the scoping collection, picked to be different and difficult.
- **Design:** 3 models (Haiku 5.5, GPT-6 Luna, Opus 5.6) × 3 prompts (one written by each model) × 2 repeats: 18 answers
  per abstract, 216 in all. One call takes out everything in an abstract. All models at effort medium.
- **Prompts:** checked pass/fail by Opus 5.6. Two passed at the first attempt; Haiku's passed at the third, after two were
  rejected for changing the rules. [`prompts/`](prompts/).
- All 216 calls gave a usable answer, 8,163 rows. Cost $6.24, of which Opus $5.95.

## What it showed
Results: [`summary.md`](results/summary.md), every number in every abstract with what the agents called it in
[`places.csv`](results/places.csv), and all rows in [`values.csv`](results/values.csv). Figures
below that are not in the summary come from [`findings.py`](results/findings.py).

- **The numbers are found; naming and classifying vary.** Two answers from different models find 90% of the same numbers
  and agree on the group for 93% of them (corrected from 95% on 2026-12-25), but use the same shared outcome name for 53%.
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
