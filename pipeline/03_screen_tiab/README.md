# 03 Screening on title and abstract

**Status: design, 2026-12-20. No code yet; not run on real data.**

Decides for each record whether it goes on to full-text eligibility. The question asked of every record is the
inclusion rule ([README](../../README.md) section 1.1): would its result be expected to differ depending on whether the claim is
true or false?

## Input
`data/02_dedup/unique.csv`: one row per unique record, from every source (databases and other sources alike).
The model sees title and abstract. Reviews are screened like any other record; at eligibility they are routed to
citation searching rather than included as studies.

## What is varied
A run is every combination of the first three; the fourth is applied afterwards.

1. **Model.** Provider, model, version and settings (such as temperature). Several model families. Small models
   first; larger ones where the small ones disagree.
2. **Prompt.** Several prompts, each written by a different model from the README's claim and inclusion rule, so
   that no single phrasing or framing decides. The claim and rule are inserted unchanged into every prompt. Prompts
   are stored as text files in `prompts/03_screen_tiab/`, with the model and instruction that wrote each one.
3. **Repeats.** The same model and prompt run several times, so differences between models and prompts can be told
   apart from the noise of one model answering differently each time.
4. **Combining rule.** How the answers for one record become one decision, for example: forward if any answer says
   include or unsure; forward if most do. Applied to stored answers, with no new model calls. Results are shown under
   each rule.

## One answer
Each call returns a fixed format:

| Field | Content |
|---|---|
| `decision` | `include`, `exclude` or `unsure` |
| `reason` | one or two sentences |
| `quote` | the words in the title or abstract the decision rests on |

## Output
- `data/03_screen_tiab/decisions.csv`: one row per record × model × prompt × repeat (decision, reason, quote).
- `data/03_screen_tiab/combined.csv`: one row per record × combining rule (decision, share of answers for each
  option).
- `data/03_screen_tiab/excluded.md`: every excluded record with title, link and the reasons given, readable in the
  browser. A wrongly excluded study does not show up anywhere downstream, so the exclusions are kept easy to browse
  for anyone who knows a study that should be there.
- `data/raw/03_screen_tiab.jsonl`: every model call (README section 4).

## Cache and reproducibility
Each call is stored under a fingerprint of model, settings, prompt and record. Re-running replays from the cache
and calls no model. Running with the cache off is replication, and its differences are data on model variability.

## What is reported
- How far the answers spread, per record and overall, by model, prompt and repeat.
- How many records each combining rule forwards, and which records change with the rule.
- The flow-diagram counts (records screened, excluded, forwarded).

## This is an experiment
No human-labelled validation set is planned. Quality rests on the variation above and on everything being open:
errors are found downstream, by the author and by readers. Whether that is enough is one of the things this review
tests: we see how far variation and openness go, and whether systematic human validation turns out to be needed.
If it does, that is a result, and it is reported.

## Before running on real data
The settings for the first run (models, prompts, repeats, combining rules) are declared in `config/` and committed
before the run.
