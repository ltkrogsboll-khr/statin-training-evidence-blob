# Pilot: three approaches to extraction
**Run 2026-12-25.** Can cheap models do the work if there are many readings, or if the task is split? Settings:
[`config.yaml`](config.yaml).

## What ran
- **Input:** 15 abstracts drawn at random from the 37 in the scoping collection that had not been used.
- **One strong reader:** Opus 5.6, the whole task, 2 readings.
- **Many cheap readings:** Haiku 5.5 and GPT-6 Luna, the whole task, 12 readings.
- **Many cheap readings, split task:** the same models, 12 readings of each step: first the study, its groups and design
  tags, then the results, given the list of groups. Both steps see the whole abstract.
- **Prompts:** 8 of 9 passed the check. Haiku failed 12 of 14 attempts, most often by telling the reader to skip spreads
  without a named type, and never passed for the first step, which therefore had two prompts.
  [`prompts/`](prompts/).
- All 570 calls gave a usable answer. Cost $3.09, and $1.02 for the prompts.

## What it showed
Results: [`approaches.md`](results/approaches.md),
[`disagreements.csv`](results/disagreements.csv) and
[`consensus.csv`](results/consensus.csv). Iterations 1 and 2 were looked at in the same way
([1](../04_extract-abstracts-1/results/approaches.md), [2](../04_extract-abstracts-2/results/approaches.md)).

Claude Opus 5.6 read every place where the approaches differed against the abstract, with the names of the approaches
hidden. Of 89 differences, 42 had one right answer under the definitions; for the rest, more than one answer was
acceptable, most often about the time. [`verdicts.csv`](results/verdicts.csv), other figures from
[`findings.py`](results/findings.py).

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
