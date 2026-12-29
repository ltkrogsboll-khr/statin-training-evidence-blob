# 02 Sorting

Says where each reference belongs, first from the title and abstract. The papers these can't settle are sorted
[again on the full text](#the-second-pass-on-the-full-text), once it is [retrieved](../03_retrieve/README.md). In the code and
the files, the step on the abstract is called `screening`.

**Status, 2026-12-26:** redesigned, and run again on the same 221 references ([results](../../data/02_sort/summary.md)).
The first version asked the models whether a record bears on the claim (include, exclude or unsure), and by their majorities
the two models disagreed on whether to keep 41 of the 221. With the new questions, sorting by each model alone, they
disagree on 16. Now the models only describe the study, and code sorts it.

## How it works
1. **The models describe.** Each gets the title and abstract, and questions with fixed categories: whether the paper has
   data of its own, whether anything got the statin, and for each statin comparison what was given it, who trained, what it
   was compared with and whether the groups differed in anything else; then which outcomes were measured and in which
   tissue. Every answer has a quote. The questions are built from [`config/claim.yaml`](../../config/claim.yaml). The models
   are not told the claim, which answers count, or what the description is for.
2. **Code sorts** (`sort.py`), by [`RULES.md`](../../RULES.md), which also says how the answers of several models and prompts are
   combined.

Anyone who disagrees with what counts can change it: edit a mark in `config/claim.yaml`, for example so that muscle symptoms
are `accepted`, and run `python pipeline/update.py`. It sorts every reference again from the answers in `answers.csv` and
redraws the tables and figures, with no model, API key or cost. Changing a question or adding a category means asking the
models again.

## Corrections
Anyone can correct what the models read, by a row in
[`corrections.csv`](../../data/02_sort/corrections.csv) and a pull request ([how](../../CONTRIBUTING.md#correcting-an-error)).
Then run `python pipeline/update.py`: the rules sort the study again from the corrected answer, so nobody sets a tier by hand.

| Column | What it holds |
|---|---|
| `reference` | the id |
| `question` | `population`, `condition` (who trained), `comparison`, `outcome`, `differ` (the groups differ in more than the exposure), `exposed` or `own_data` |
| `models_said` | the answer it replaces, as in `papers.csv` for the four elements; `yes`, `no` or `unclear` for the other three |
| `correct` | the right answer: a category from [`config/claim.yaml`](../../config/claim.yaml), `unclear`, or `yes` or `no`. For `outcome`, all of them, separated by `;`, with the tissue in brackets where the category has one: `energy metabolism (liver)` |
| `reason`, `location` | why, and where in the paper it is found |
| `by`, `date` | who, and when |

For population, condition, comparison and `differ`, the answer is about the comparison closest to the target, as in rule 6 of
[the rules](../../RULES.md). The models' answers stay in `answers.csv` and in the reference's file, so how often they were
wrong can still be counted. A corrected paper is marked in the tables, and [the summary](../../data/02_sort/summary.md#corrections)
lists every correction. If the models are asked again and give another answer than `models_said`, the correction still counts
and `update.py` asks for another look at it.

## Input
The references waiting to be sorted ([`references/`](../../references/README.md)), whether one or thousands, from every
source alike. A reference waits until it is sorted, and again if its title, its abstract, the settings or the rules
change. If the abstract hasn't been found yet the reference is held back; if it has none, it is sorted on the title alone.
Comments often have the title of the study they are about, so one without an abstract is recognised by PubMed's label
(Comment or Editorial). Letters are not, since they can have data of their own.

## What is varied
- **Model:** two small ones from different companies. Nobody checks the answers by hand, so a disagreement between them is
  the main sign of an error, and both must agree before a study is out of scope.
- **Prompt:** three, one per way of working (in order, groups first, quotes first), all written by one model.
  A checker model reads each prompt against the questions and answers pass or fail; it never rewrites. The questions are
  added by the code word for word, so no prompt can change them. Prompts, rejected attempts and the checker's reasons are
  in `prompts/02_sort/describe/`.
- **Repeats:** none. In the pilot they varied least.

The first version had 18 prompts. In that run a change of model changed the answer more often (34%) than a change of framing
(23%) or of the model that wrote the prompt (21%), and the new questions mostly have an answer in the text.

## Output
- The reference's own file: where the study belongs and why, the four marks with what is behind them, tags (disease,
  strength training), what the models differ on, and how often each model gave each answer.
- `data/02_sort/answers.csv`: one row per record × model × prompt, with the whole answer (`answer`), and how
  many quotes are not in the text word for word. Sorting reads this file. Rows from earlier texts and questions stay.
- `data/02_sort/papers.csv`: one row per reference: where it is and why, what it studied, and what the models differ
  on. The place to look up single papers, or to sort and filter them.
- `data/02_sort/summary.md`: how many studies are where, how often the answers agree on each question, and where the
  models differ.
- `data/02_sort/out_of_scope.md`: every study out of scope with the reason, those the models differ on first. One
  that is there by mistake does not show up anywhere downstream, so the list is kept easy to browse for anyone who knows a study that
  should be there.
- `data/02_sort/corrections.csv`: [corrections](#corrections), written by people and never by the code.
- `data/02_sort/calls.csv`: one row per model call, with its fingerprint (`METHODS.md` section 4). The calls
  themselves are in `data/raw/02_sort.jsonl`, kept by the author.
- `data/02_sort/decisions.csv`: the answers of the first version, kept as they were.
- [`docs/overview/combinations.md`](../../docs/overview/combinations.md): the same as a figure, with the
  papers behind each combination.

## The second pass, on the full text
**Status, 2026-12-29:** built, not run.

For the papers that the abstract could not settle: the provisionally direct ones, and those with only a title. Direct ones
go straight to extraction, which records the same four elements, so one that isn't direct after all shows there. The questions
and the [rules](../../RULES.md) are the same. What differs:

- **Who reads:** the same two small models, three times each with [one prompt](../../prompts/02_sort/full_text/reader.md)
  ([settings](../../config/default.yaml), `sorting` under `full_text`).
- **Missing now means missing.** An abstract can leave an outcome out, so on the abstract a study with no outcome in scope
  can still be provisionally direct. Here it is out of scope. A study is provisionally direct only if something is unclear.
- **Location, not quote,** is what is published for each answer.

| The full text says | Then |
|---|---|
| direct or provisionally direct | [extraction](../04_extract/methods.md#extraction-from-full-texts) |
| indirect | included as indirect, with the extraction from its abstract if it has one |
| listed separately, no own data or out of scope | as on the abstract |

```bash
python pipeline/02_sort/sort_full_text.py          # shows the cost, sends nothing
python pipeline/02_sort/sort_full_text.py --yes
```

Its files in `data/02_sort/` end in `_fulltext`: `answers_fulltext.csv` has one row per paper, model and reading, and
`sorted_fulltext.csv` says where each paper belongs and why. Extraction reads the latter. The reference files, and so the
tables and the flow diagram, don't use it yet.

## This is an experiment
No human-labelled validation set is planned. Quality rests on the variation above and on everything being open:
errors are found downstream, by the author and by readers. Whether that is enough is one of the things this project
tests: we see how far variation and openness go, and whether systematic human validation turns out to be needed.
If it does, that is a result, and it is reported.

## Running
Settings live in `config/default.yaml`. The scripts that call models show the number of calls and an estimated cost, and
send nothing without `--yes`.

```bash
pip install -r requirements.txt
python -m unittest discover tests                    # calls no model
python pipeline/02_sort/generate_prompts.py   # write and check the prompts, when the questions have changed
python pipeline/references.py types                  # PubMed's labels, for references that lack them
python pipeline/02_sort/screen.py             # describe and sort what is waiting (--limit N for a few)
python pipeline/run_figure.py                        # draw what this run changed, before committing its results
python pipeline/02_sort/summarise.py          # summarise, and list what is out of scope
python pipeline/update.py                            # redraw the overview and the flow diagram
```

Credentials: Anthropic from `ANTHROPIC_API_KEY` or an `ant auth login` sign-in; OpenAI from `OPENAI_API_KEY` or, on a
Mac, the Keychain item `openai-evidence-blob`.

## Pilots of the first version
[`data/pilot/`](../../data/pilot/README.md) has two, on 56 records from the scoping collection. `--config
config/<pilot>.yaml` replays them from the cache; `combine.py` and `figure.py` are only for them.

## What may need adjusting
- The models agree least on whether the groups differ in more than the statin (76% of the references), then on who trained
  (85%) and on what the statin was compared with (87%).
- On 27 studies that Opus 5.6 had tagged in the extraction, the species agreed in all and who trained in 24. That is
  agreement between models, not accuracy.
- If the three prompts rarely differ, one may be enough.
- Which substitutes are accepted, once the combinations show what there is.
