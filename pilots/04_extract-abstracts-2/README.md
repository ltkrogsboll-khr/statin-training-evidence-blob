# Pilot: extraction from abstracts, iteration 2
**Run 2026-12-25.** Do the new definitions help, and do they also work on abstracts they were not written for? Settings:
[`config.yaml`](config.yaml).

## What ran
- **Input:** the 12 abstracts of iteration 1 and four new ones.
- **Design:** the same 3 models × 1 prompt × 2 repeats, 96 answers, all usable. The prompt was written by Opus for the new
  definitions and passed its check at the first attempt:
  [`prompts/`](prompts/). Cost $2.72, of which Opus $2.54.
- **Right answers:** a [list](right_answers.csv) for places where the agents had gone wrong or disagreed, and for
  the likely traps in the new abstracts. Written by Claude Opus 5.6 before the run. The author read the part about the old
  abstracts, not the part about the new ones.

## What it showed
Share right, by [`check.py`](../../pipeline/04_extract/check.py). Iteration 1 is counted for the same prompt writer. Details:
[`right_answers.md`](results/right_answers.md).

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
  with itself on 99% of the numbers (96% before), and 93% on the new abstracts. From [`findings.py`](results/findings.py).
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
