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

- 47 records are clear includes, 9 are [unresolved](03_screen_tiab_two_models/summary.md#unresolved) and none is
  excluded. One of the 9 is unresolved only because it has no abstract.
- The models show doubt differently: Haiku answers unsure (11%, Luna 3%), Luna excludes (7%, Haiku 3%).
- Changing the model changes an answer about as often as changing the prompt (16% of pairs, against 14% for framing and
  13% for generator). Luna was asked once per prompt, so its own noise is not known.
- The models' majorities point opposite ways on one record, lovastatin and muscle damage after a single bout of
  exercise: Haiku sends it on, Luna excludes it.
- This sample has no clear negatives either, so rejection of irrelevant records is still untested.
