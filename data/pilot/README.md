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

# Pilot: extraction from abstracts, iteration 2
**Run 2026-12-25.** Do the new definitions help, and do they also work on abstracts they were not written for? Settings:
[`config/pilot-06_extract-2.yaml`](../../config/pilot-06_extract-2.yaml).

## What ran
- **Input:** the 12 abstracts of iteration 1 and four new ones.
- **Design:** the same 3 models × 1 prompt × 2 repeats, 96 answers, all usable. The prompt was written by Opus for the new
  definitions and passed its check at the first attempt:
  [`prompts/06_extract/pilot-2/`](../../prompts/06_extract/pilot-2/). Cost $2.72, of which Opus $2.54.
- **Right answers:** a [list](06_extract_right_answers.csv) for places where the agents had gone wrong or disagreed, and for
  the likely traps in the new abstracts. Written by Claude Opus 5.6 before the run. The author read the part about the old
  abstracts, not the part about the new ones.

## What it showed
Share right, by [`check.py`](../../pipeline/06_extract/check.py). Iteration 1 is counted for the same prompt writer. Details:
[`right_answers.md`](06_extract_abstracts-2/right_answers.md).

| Model | Kind | Old abstracts, before | Old abstracts, after | New abstracts |
|---|---|---|---|---|
| Opus 5.6 | About a number | 76% | 95% | 91% |
| | No row where none belongs | 86% | 86% | 100% |
| | Design tags | 80% | 100% | 100% |
| Haiku 5.5 | About a number | 42% | 82% | 77% |
| | No row where none belongs | 86% | 100% | 100% |
| | Design tags | 43% | 73% | 75% |
| GPT-6 Luna | About a number | 47% | 76% | 73% |
| | No row where none belongs | 86% | 93% | 100% |
| | Design tags | 43% | 57% | 92% |

- **All models scored higher, and Opus is still ahead.** It did about as well on the new abstracts as on the old.
- **Nothing important got worse for Opus.** It found 99.6% of the result numbers it was compared on (100% before) and agreed
  with itself on 99% of the numbers (96% before), and 93% on the new abstracts. From [`findings.py`](06_extract_abstracts-2/findings.py).
- **Another study's number** ("39% of adults worldwide", in the introduction of a protocol) was marked `cited` by Opus both
  times. Haiku and Luna left it out. Nobody took it for the study's own.
- **Spreads called SD without support** fell from 47 rows to 8 for Haiku and from 55 to 0 for Luna. Opus had none.
- **What Opus still got "wrong":**
  - It gave the narrative review rows for its overall conclusions in words, though the definitions say not to.
  - It missed the follow-up time in HF-ACTION in one of two answers.
  - Two are matters of taste: an age limit given both as `range` and within `population`, and treatment length recorded as
    `statin_duration` for the groups on a statin and `other` for the rest.

## What it does not show
- The list covers chosen difficult places, so the shares are for comparing before and after and are not accuracy.
- The definitions and the list were both written with iteration 1's errors in view, by the same model that does best here.
  That may favour Opus. The new abstracts are only a partial answer to this, since they are few and hand-picked.
- One cited number in one abstract is a small test. Full texts hold many.

## What was decided
- **OpenAI's calls are sent directly**, not in batches: Luna's batches took four to nine hours, Anthropic's under four minutes.

# Pilot: three approaches to extraction
**Run 2026-12-25.** Can cheap models do the work if there are many readings, or if the task is split? Settings:
[`config/pilot-06_extract-3.yaml`](../../config/pilot-06_extract-3.yaml).

## What ran
- **Input:** 15 abstracts drawn at random from the 37 in the scoping collection that had not been used.
- **One strong reader:** Opus 5.6, the whole task, 2 readings.
- **Many cheap readings:** Haiku 5.5 and GPT-6 Luna, the whole task, 12 readings.
- **Many cheap readings, split task:** the same models, 12 readings of each step: first the study, its groups and design
  tags, then the results, given the list of groups. Both steps see the whole abstract.
- **Prompts:** 8 of 9 passed the check. Haiku failed 12 of 14 attempts, most often by telling the reader to skip spreads
  without a named type, and never passed for the first step, which therefore had two prompts.
  [`prompts/06_extract/pilot-3/`](../../prompts/06_extract/pilot-3/).
- All 570 calls gave a usable answer. Cost $3.09, and $1.02 for the prompts.

## What it showed
Results: [`approaches.md`](06_extract_approaches/approaches.md),
[`disagreements.csv`](06_extract_approaches/disagreements.csv) and
[`consensus.csv`](06_extract_approaches/consensus.csv). Iterations 1 and 2 were looked at in the same way
([1](06_extract_abstracts/approaches.md), [2](06_extract_abstracts-2/approaches.md)).

Claude Opus 5.6 read every place where the approaches differed against the abstract, with the names of the approaches
hidden. Of 89 differences, 42 had one right answer under the definitions; for the rest, more than one answer was
acceptable, most often about the time. [`verdicts.csv`](06_extract_approaches/verdicts.csv), other figures from
[`findings.py`](06_extract_approaches/findings.py).

| | One strong reader | Many cheap | Many cheap, split |
|---|---|---|---|
| Cost per abstract | $0.139 ($0.070 per reading) | $0.029 | $0.038 |
| Right in the 24 settled differences about numbers | 19 | 13 | 6 |
| Right in the 18 settled differences about design tags | 17 | 4 | 0 |
| Items all readings agree on | 99% | 54% | 60% |

- **All three got the same numbers.** Where two approaches had found the same number, its value was always the same.
  They differed on what the numbers were called and on the design tags.
- **Design tags are the weak spot of the cheap models.** They wrote `not_in_text` where no training was mentioned, gave
  tags to reviews, and overlooked that a group had started the statin in the study.
- **Splitting the task did not help.** The readings agreed more with each other but were right less often. One mistake in the
  first step carried over: the same controls, on and off statins, were listed as two groups.
- **Agreement between cheap readings is a useful sign.** Where all 12 agreed, the answer was the same as Opus's for 564 of
  567 items. Of the 11 settled differences about numbers that many-cheap did not get right, all 12 readings agreed in 2, both
  a cited number that was left out.
- **A second reading by Opus added little,** since it agreed with itself on 99% of the items.
- **Fields close to risk of bias** (blinding, registration, primary outcome, numbers of people, adherence) were too few to
  conclude from. One thing to watch: in the split task, some readings named a primary outcome in 11 abstracts, though only
  two state one.

## What it does not show
- The verdicts are by the same model as the strong reader, using definitions it helped to write. Hiding the names does not
  remove that. Two verdicts were added or corrected after the names were shown, and one more after a fault in the
  comparison was fixed; `verdicts.csv` says which.
- Mistakes that all approaches make don't show up as differences.
- Results given only in words were not compared.
- Full texts may give another picture.

# Pilot: short extraction for indirect studies

**Run 2026-12-26,** in two rounds. A test of the form, not extraction for the blob. Settings:
[`config/pilot-06_extract-short.yaml`](../../config/pilot-06_extract-short.yaml).

## What ran
- 16 abstracts chosen to be difficult, read twice each by Haiku 5.5 and GPT-6 Luna: 64 calls per round, all answered.
  Estimated cost $0.13 per round.
- Claude Opus 5.6 wrote [the right answers](06_extract_short_right_answers.csv) before the first round: 26 places
  where a result belongs, so 52 over a model's two readings. Nobody else has checked them.
- After round 1 the wording of [the form](../../prompts/06_extract/short/form.md) was changed where the models went wrong.

## What it showed
Results: [round 1](06_extract_short_round1/right_answers.md) and [round 2](06_extract_short/right_answers.md).

| | Round 1 | Round 2 |
|---|---|---|
| GPT-6 Luna: expected places found | 39 of 52 | 47 of 52 |
| GPT-6 Luna: too many | 5 | 8 |
| Haiku 5.5: expected places found | 35 of 52 | 44 of 52 |
| Haiku 5.5: too many | 7 | 6 |
| Places both models have | 16 of 32 | 25 of 36 |

- **"Independent of the statin" was read as no result.** In round 1 both models left out that trained mice improved as much
  with a statin as without. In round 2 three of four readings had it all.
- **Still missed by both:** an effect in trained muscle that the abstract gives only indirectly (pmid-22907227), and in
  most readings that cultured "myocytes" are muscle cells (pmid-22653988).
- **All readings in round 2 took fat use at rest** (pmid-36809770). The code sorts it as out of scope.

## What it does not show
- How the form does on new abstracts: the wording was changed after seeing the mistakes on these.
- Mistakes in the right answers. They are by a model of the same family as one of the two tested.
- The effect of the last change, made after round 2: for cells and tissue, how the statin was assigned is always `assigned,
  method not stated`. Luna had written `assigned without randomisation` for several.
