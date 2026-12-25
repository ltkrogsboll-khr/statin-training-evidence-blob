# 03 Screening on title and abstract

**Status, 2026-12-25:** run with Haiku 5.5 and GPT-6 Luna, both piloted (below), on the 39 references from the scoping
collection that had an abstract or are known to have none. Not run on a search yet.

Decides for each record whether it is included on its abstract, unresolved or excluded. Full text is sought for the
first two. The question asked of every record is the inclusion rule in `METHODS.md` (section 1.1): would its result be
expected to differ depending on whether the claim is true or false?

## Input
The references waiting for screening ([`references/`](../../references/README.md)), whether one or thousands, from every
source alike. A reference waits until it is screened, and again if its title, its abstract or the screening settings
change. The model sees title and abstract. If the abstract hasn't been found yet the reference is held back; if it has
none, the title is screened alone. Reviews are screened like any other record; at eligibility they are routed to
citation searching rather than included as studies. Until then, a review that is a clear include counts as included.

## What is varied
A run is every combination of the first three; the fourth is applied afterwards.

1. **Model.** Provider, model, version and effort. Several model families, starting with one small model from
   each of two companies.
2. **Prompt.** Several generator models each write one prompt per framing (a way of leading the screener to the
   decision, such as weighing both sides or picturing the claim true and false), from the claim and `METHODS.md` section
   1.1. A checker model reads each prompt against the rule and answers pass or fail; it never rewrites. A failed
   prompt is set aside and the generator writes a fresh one without seeing the failure, up to a set number of
   attempts. The claim, the rule and the answer format are added by the code word for word, so no prompt can change
   them. Prompts, rejected attempts and the checker's reasons are stored in `prompts/03_screen_tiab/<run>/`.
3. **Repeats.** The same model and prompt run several times, so differences between models and prompts can be told
   apart from the noise of one model answering differently each time.
4. **Combining rule.** How the answers for one record become one decision, for example: forward if any answer says
   include or unsure; forward if most do. Applied to stored answers, with no new model calls. One rule decides, and
   results are shown under the others too. The deciding rule is `either_model`: each model goes by the majority of its
   own answers, and one model is enough to send a record on. Pooling the answers would hide a disagreement between the
   models, and wrongly sending a record on only costs a look at the next stage, while wrongly excluding it loses it.

## Outcome
| Outcome | When |
|---|---|
| `include` | sent on by the deciding rule, and more than half of **each** model's answers are include |
| `unresolved` | sent on, but not a clear include; or the title was screened alone |
| `exclude` | not sent on |

The screener answers the inclusion rule itself, so a clear include is an inclusion, resting on the abstract. The full
text can overturn it, and settles the unresolved ones.

## One answer
Each call returns a fixed format:

| Field | Content |
|---|---|
| `decision` | `include`, `exclude` or `unsure` |
| `reason` | one or two sentences |
| `quote` | the words in the title or abstract the decision rests on |

## Output
- The reference's own file: the decision, how many answers of each kind each model gave, and fingerprints of the text
  and the settings.
- `data/03_screen_tiab/decisions.csv`: one row per record × model × prompt × repeat (decision, reason, quote),
  with the fingerprints. Rows from earlier texts and settings stay.
- `data/03_screen_tiab/combined.csv`: one row per record (title, answer counts in all and per model, the decision
  under each combining rule, and the outcome). `title_only` marks records screened without an abstract.
- `docs/runs/<date>.svg` and `.md`: what one run added, with new and changed references in colour and the rest in
  grey, and a page that links to each of them.
- `data/03_screen_tiab/summary.md`: the figure of the latest run, counts per outcome and rule, the unresolved
  records, and the spread of answers.
- `data/03_screen_tiab/excluded.md`: every record excluded by the deciding rule, with title, link and the reasons given,
  most contested first, readable in the browser. A wrongly excluded study does not show up anywhere downstream, so the
  exclusions are kept easy to browse for anyone who knows a study that should be there.
- `data/03_screen_tiab/screening.svg`: the shape of the screening. Every record is a thin line, by outcome, with one
  panel per model.
- `data/03_screen_tiab/screening_closeup.svg`: the unresolved records with titles, and the 10 included and 10 excluded
  records nearest to them in the same order. Anyone can draw all the excluded ones from `combined.csv` (see Running).
- `data/03_screen_tiab/calls.csv`: one row per model call, with its fingerprint (`METHODS.md` section 4). The calls
  themselves are in `data/raw/03_screen_tiab.jsonl`, kept by the author.

## Cache and reproducibility
Each call is stored under a fingerprint of model, settings, prompt, record and repeat. Re-running replays from the cache
and calls no model. Running with the cache off is replication, and its differences are data on model variability.

## What is reported
- How far the answers spread, per record and overall, by model, prompt and repeat.
- How many records each combining rule forwards, and which records change with the rule.
- The flow-diagram counts (records screened, included on the abstract, unresolved, excluded).

## This is an experiment
No human-labelled validation set is planned. Quality rests on the variation above and on everything being open:
errors are found downstream, by the author and by readers. Whether that is enough is one of the things this project
tests: we see how far variation and openness go, and whether systematic human validation turns out to be needed.
If it does, that is a result, and it is reported.

## Running
Settings live in `config/default.yaml`; the pilots have their own files. Each script shows the number of calls
and an estimated cost, and sends nothing without `--yes`.

```bash
pip install -r requirements.txt
python pipeline/03_screen_tiab/screen.py       # screen what is waiting (--limit N for a few)
python pipeline/run_figure.py                  # draw what this run added, before committing its results
python pipeline/03_screen_tiab/combine.py      # summarise, and list the exclusions
python pipeline/03_screen_tiab/figure.py       # draw the results (--outcome exclude for the excluded records)
python pipeline/references.py flow             # redraw the flow diagram
```
`--config config/<pilot>.yaml` runs a pilot on its own table of records and leaves the references alone.
`generate_prompts.py` writes and checks new prompts; the current ones are the pilot's.

Credentials: Anthropic from `ANTHROPIC_API_KEY` or an `ant auth login` sign-in; OpenAI from `OPENAI_API_KEY` or, on a
Mac, the Keychain item `openai-evidence-blob`.

## Pilot
`config/pilot-03_screen_tiab.yaml` runs the stage on the scoping collection: 56 records (the 40 in the
evidence library and the 16 excluded at scoping that have a PMID), built by `pipeline/pilot/build_records.py`. Three
generators (Haiku 5.5, Sonnet 5.5, Opus 5.5) × six framings, checked by Opus 5.5; screening by Haiku 5.5 only, three
repeats. It tests the machinery and is not screening for the blob. Output and a note on the run:
[`data/pilot/`](../../data/pilot/README.md).

`config/pilot-two-models.yaml` adds GPT-6 Luna on the same records and prompts, to compare with Haiku: 45 clear
includes, 11 unresolved, none excluded ([corrected](../../data/pilot/README.md#second-pilot-two-models)).

## What may need adjusting
The inclusion rule, the cut-off for a clear include, the models, the prompts and the number of repeats are a first
version, and we expect to change some of them as results come in. Open points so far:
- Rejection of irrelevant records is untested; the pilots had almost none.
- Reviews and protocols are not told apart from studies, so they can count as included.
- A title alone is never a clear include, even when the models agree.
- The models use "unsure" differently, so one cut-off may not suit both, or a new model.

Changing the rule, the cut-off, the models, the prompts or the repeats makes the references screened before the change
due again, and git shows what changed.

## Before running on real data
The settings for the first run (models, prompts, repeats, combining rules) are declared in `config/default.yaml` and
committed before the run.
