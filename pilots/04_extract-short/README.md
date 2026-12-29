# Pilot: short extraction for indirect studies

**Run 2026-12-26,** in two rounds. A test of the form, not extraction for the blob. Settings:
[`config.yaml`](config.yaml).

## What ran
- 16 abstracts chosen to be difficult, read twice each by Haiku 5.5 and GPT-6 Luna: 64 calls per round, all answered.
  Estimated cost $0.13 per round.
- Claude Opus 5.6 wrote [the right answers](right_answers.csv) before the first round: 26 places
  where a result belongs, so 52 over a model's two readings. Nobody else has checked them.
- After round 1 the wording of [the form](../../prompts/04_extract/short/form.md) was changed where the models went wrong.

## What it showed
Results: [round 1](results-round-1/right_answers.md) and [round 2](results/right_answers.md).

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
