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
