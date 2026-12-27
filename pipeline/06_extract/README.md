# 06 Extraction

**Status, 2026-12-26:** draft of the value format, tried on three papers, and pilots on abstracts
([below](#pilot-on-abstracts)). Extraction from abstracts has been run on the 27 references that `extraction.select` picks;
`values.csv` also keeps rows for 20 that an earlier screening sent on. Full texts are not built.

The draft is in [`data/pilot/06_extract/`](../../data/pilot/06_extract/): 315 values taken out by Claude Opus 5.6 in one
session, to test the format. They are not extraction for the blob. The papers: Mikus 2013 (abstract and full text),
Rengo 2014 (a letter without an abstract) and Kuhlman 2022 (abstract only).

## Approach for abstracts: one call to a strong model
Claude Opus 5.6 reads each abstract once, with the definitions below. Settings: `extraction` in
[`config/default.yaml`](../../config/default.yaml). How full texts are read is not settled.

```bash
python pipeline/06_extract/extract_abstracts.py          # shows the number of calls and the cost, sends nothing
python pipeline/06_extract/extract_abstracts.py --yes
```

- **Which references:** those that `extraction.select` picks by [where screening put them](../../RULES.md): the direct and
  provisionally direct ones, and studies in people that compare a statin with no statin and measure fitness, whoever
  trained. The other indirect studies get the
  [short extraction](#short-extraction-for-the-other-indirect-studies). A reference is read again if
  its text, the definitions, the prompt or the model changes. If one turns out to be out of scope later, its rows stay, so check its file in
  [`references/`](../../references/) before using them.
- **What comes out,** in `data/06_extract/`: `values.csv`, `checks.csv` and `calls.csv`. In `values.csv`, `location` holds the
  words in the abstract that the row rests on, and an `a` in the `id` means abstract.
- **What the code checks:** the quote is in the abstract, the numbers in `value` and `spread` are in the quote, and a tag has an
  allowed value. Rows that fail stay in `values.csv` and are listed in `checks.csv`. An answer without rows is asked for
  once more, then listed.

- **Why:** in the [pilot of three approaches](../../data/pilot/README.md#pilot-three-approaches-to-extraction) it was right
  most often, and a second reading agreed with the first on 99% of the items. Many cheap readings found the same numbers
  but were weaker on what the numbers are and on the design tags.
- **Typical errors:** the time a value belongs to, and design tags in reviews.
- **Cost:** about $0.07 per abstract in batches.
- **What it lacks:** with one answer per abstract there is no spread to show which values are uncertain. The pilots give
  that for the method, not for each value. Readings by other models can be added later without redoing this one.

## Short extraction, for the other indirect studies
**Status, 2026-12-26:** run on the 65 indirect studies that the comprehensive extraction doesn't cover. The answers of an
earlier version of the form were replaced: they recorded changes in one group as differences between two.

Two small models, Claude Haiku 5.5 and GPT-6 Luna, each read the abstract once and fill in
[a form](../../prompts/06_extract/short/form.md): what was compared, with which statin and dose, who trained, and the results
for the outcomes in scope. Code turns the answers into rows. The categories come from
[`config/claim.yaml`](../../config/claim.yaml), as at screening. The models are not told how the categories are marked, the
claim, or what screening answered.

```bash
python pipeline/06_extract/extract_short.py          # shows the number of calls and the cost, sends nothing
python pipeline/06_extract/extract_short.py --yes
```

- **Why small models:** there are many of these studies, and a few scattered mistakes matter less among many. Mistakes that
  both models make every time matter more, since they don't show up as disagreement. The
  [pilot](../../config/pilot-06_extract-short.yaml) looks for those.
- **What comes out,** in `data/06_extract/`: `values_short.csv` has the columns of `values.csv`, plus `reading`, and keeps the
  rows from both models. `places.csv` says where each comparison and outcome belongs by [the rules](../../RULES.md):
  `agreed` if both models have it, `uncertain` if one does. Nothing is settled between them. `checks_short.csv` lists what the
  code could not confirm.
- **Fields that `values.csv` doesn't have:** `tag_population`, `tag_condition`, `tag_comparison`, `tag_outcome` and `tissue`.
  `tag_design` and `tag_statin_assignment` have a few more values, for experiments that don't say how animals were put into
  groups and for work on cells.
- **A short record is not weak evidence.** An outcome that is missing from it was not extracted, which doesn't mean that it
  wasn't measured. Tables that use the short rows must say so.
- **Looking closer:** any group of studies can be sent to the comprehensive extraction by adding a line to
  `extraction.select`. Choose the group by what the studies are, never by what they found, and take all of it. Use the
  comprehensive rows for them from then on; `places.csv` and the short rows stay as they were.

## One row per value: `values.csv`
| Column | Content |
|---|---|
| `id` | id of the row |
| `reference` | id of the reference |
| `arm` | the group, `all`, or a comparison (`A vs B`) |
| `outcome` | what was measured, close to the paper's wording; empty for facts about the study |
| `outcome_shared` | the same outcome under one name across the blob, so rows can be compared. Left empty at extraction and filled in by a [later step](#shared-outcome-names) |
| `time` | `before` (the start of the study or treatment), `after` (the end), `change`, or `single` (measured only once, as in a cross-sectional study). For any other time, the paper's own words, such as `3 months`. Empty for facts about the study |
| `field` | what the value is, from the [list below](#names-for-field) |
| `value`, `unit` | as reported; nothing is calculated or converted here |
| `spread`, `spread_type` | the spread reported with the value; the type is `SD`, `SE`, `CI95`, `IQR` or `range` only if the text says so, otherwise `not stated`. A bare `±` or bare brackets do not say |
| `n` | number of participants behind the value, only if the text gives it with that value. Otherwise empty, also when the size of the group is known: that has its own row, and code can look it up |
| `origin` | `own` for this paper's own facts and results, `cited` for a number it quotes from another study |
| `source` | `abstract`, `text`, `table`, `figure` or `supplement` |
| `location` | where in the source |
| `conflict` | a short label shared by rows in one paper that cannot all be true; empty otherwise |
| `note` | in the agent's own words |
| `by` | who extracted it |

- Values from the abstract and the full text are separate rows; neither replaces the other. Filtering on
  `source = abstract` gives the abstract-only dataset.
- **What gets a row:** what the paper did and what it found, including results given only in words. Not background, aims,
  hypotheses, explanations, limitations or calls for more research. The conclusion gets a row only for a result that is
  not given elsewhere.
- **Other people's results** are the easiest to take for the paper's own, above all in an introduction or discussion. A
  number from another study gets a row with `origin` = `cited`; a claim without a number gets none.
- **Reviews:** only facts about the review itself, its pooled results and `tag_document_type`. The studies it describes
  are extracted from their own papers.
- A fall gets a minus sign, also when only a word says so, or when the direction is given earlier in the sentence: "fell
  by 7%" is `-7`. In `A vs B`, a minus sign means
  that A is lower.
- **One statement about several groups is one row:** "no difference between the three groups" gets `arm` = `A vs B vs C`,
  not a row per pair. A pair gets its own row only if the text gives a result for that pair. Each outcome still gets its
  own row.
- Values read off a figure have `source = figure` and are approximate.
- `not_in_text`: looked for, not in the text we have. `no_number`: the paper reports the result but gives no number.
- Every group in a study has a `statin` row, with `none` for a group that got no statin. That tells code which group is which.
- A conflict is kept, not resolved: all versions stay, and an analysis says which it uses. `p < 0.05` in one place and
  `p < 0.005` in another is not a conflict, since both can be true.
- Every outcome reported per arm is extracted, not only fitness.

## Names for `field`
A closed list, so that agents differ on what a paper says and not on what to call it.

| About | `field` |
|---|---|
| The study | `population`, `blinding`, `primary_outcome`, `registration`, `data_collection_period`, `follow_up` (how long people were followed) |
| Statin | `statin`, `dose` (of the statin), `statin_duration` (how long they took it, before or during the study), `co_intervention` (any other treatment, with its dose) |
| Training | `training` (what kind), `duration` (of the programme), `training_frequency`, `session_length`, `training_intensity`, `sessions_prescribed`, `training_adherence` |
| Numbers of people | `n_screened`, `n_randomised`, `n_completed`, `n_analysed`; `n` if the text does not say which; `n_studies` in a review |
| An outcome or characteristic in one group | `mean`, `median`, `range`, `count`, `percent`, `change_pct`; `measurement` (how it was measured) |
| Two groups compared | `difference`, `difference_adjusted` (what for goes in `note`), `difference_pct`, `ratio` |
| p-values | `p_within` (one group, before against after; one row per group if the text says "both groups"), `p_between` (groups compared; with `time` = `change`, whether they changed differently), `p_time` (a test of all groups pooled, such as a main effect of time), `p_trend` |
| Anything else | `other`, with what it is in `note` |

- A change in the outcome's own unit is `mean` with `time` = `change`.
- Use `mean` for a group's level unless the text says median. If the text doesn't say what the number is, note that.
- Characteristics such as age, sex and statin use are outcomes too: `count` with outcome `sex: male`.
- Many `other` rows of the same kind mean that a name is missing from the list.

## Design tags
Rows in `values.csv` with fixed values, for finding subsets of studies. They describe a comparison, not the paper, since
one study can hold several: a trial that randomised exercise is observational about statins.

- **Which comparisons:** one set for each pair of groups that differ in statin use (or in type or dose of statin) and that
  the paper compares or gives results for. `arm` is `A vs B`. If one group is compared with itself before and after
  starting or stopping a statin, that is a comparison too, and `arm` is the group. If a study has none of these, one set
  for its main comparison.
- **`tag_design` follows from how people came to be with or without the statin.** If they were already on it or not, it is
  `cohort` when they were followed over time and `cross-sectional` when they were measured once, whatever else was
  randomised or given to everyone.

| `field` | Values |
|---|---|
| `tag_subjects` | humans, animals, cells |
| `tag_design` | randomised parallel, randomised cross-over, non-randomised trial, cohort, case-control, cross-sectional, single group before–after, case report |
| `tag_statin_assignment` | randomised, assigned without randomisation, already on it or not, no comparison without statin |
| `tag_document_type` | study, review, protocol, guideline (one per reference, `arm` is `all`) |

Tags only this claim needs are in [`config/default.yaml`](../../config/default.yaml) under `quality_guide`: so far
`tag_training`.

## Calculated values: `derived.csv`
Written by `derive.py`, never by hand or by a model, and rebuilt when `values.csv` changes. Same columns, plus `formula`
and `from` (the id of the row it was calculated from). Only calculations that need no assumptions; so far, standard
deviation from standard error and n.

## One row per reference: `texts.csv`
| Column | Content |
|---|---|
| `have` | `abstract only`, `full text only` (it has no abstract) or `both` |
| `supplement` | `none found`, `have it`, `exists but missing` or `unknown` |
| `version` | which version of the full text, for example the author manuscript |

## Shared outcome names
A step of its own, after extraction, not built yet. An agent that sees one paper can't know what the others call the same
outcome: in the [pilot](../../data/pilot/README.md#pilot-extraction-from-abstracts-iteration-1) this was what agents
agreed on least. Here an agent sees every outcome in the blob at once and gives those that are the same one name. It is a
judgement, so agents can disagree on it, and the spread is measured like any other.

## Example of use
[`example_vo2max.md`](../../data/pilot/06_extract/example_vo2max.md) is a table made from the draft by a short script. It
shows how the data can be used and is not a result.

## Pilot on abstracts
Measures how much agents differ when they extract from the same abstract. It tests the method and is not extraction for
the blob. Settings, with the abstracts and why each was chosen, and what it showed:
- Iteration 1: [settings](../../config/pilot-06_extract.yaml),
  [results](../../data/pilot/README.md#pilot-extraction-from-abstracts-iteration-1)
- Iteration 2, with the definitions above except the rules for `n` and for one statement about several groups, which came
  out of it: [settings](../../config/pilot-06_extract-2.yaml),
  [results](../../data/pilot/README.md#pilot-extraction-from-abstracts-iteration-2)
- Three approaches, with the definitions above: [settings](../../config/pilot-06_extract-3.yaml),
  [results](../../data/pilot/README.md#pilot-three-approaches-to-extraction)

How it works:

- **Varied:** three models, two repeats and, in iteration 1, three prompts (one written by each model). The definitions above are read
  from this page and sent word for word, so a prompt only says how to go about the work.
- **Not told the claim:** neither the extractors nor the prompt writers see it, so it can't steer what they find.
- **Quotes:** every row comes with the words it rests on, copied from the abstract. Code checks that they are there.
- **Matching:** two agents have found the same value if they point at the same number in the abstract, whatever they
  call it. How far they agree on the field, group, time, outcome and `outcome_shared` is then measured separately.
  Groups are compared twice: by name, and by whether they are the same group under different names. Rows without a number
  are compared on whether the field was filled in, and the design tags on their value.
- **Numbers nobody extracted** are listed, since an omission shared by all agents gives no disagreement.

```bash
python pipeline/06_extract/generate_prompts.py --config config/pilot-06_extract-2.yaml   # write and check the prompts
python pipeline/06_extract/extract.py --config config/pilot-06_extract-2.yaml            # extract
python pipeline/06_extract/compare.py --config config/pilot-06_extract-2.yaml            # compare the answers
python pipeline/06_extract/check.py --config config/pilot-06_extract-2.yaml              # check them against the right answers
```
The first two show the number of calls and the cost, and send nothing without `--yes`.

`approaches.py` runs several approaches on the same abstracts and `compare_approaches.py` sets them side by side, with
`config/pilot-06_extract-3.yaml`.

## Corrections
Anyone can correct an extracted value, by a row in [`corrections.csv`](../../data/06_extract/corrections.csv) and a pull
request ([how](../../CONTRIBUTING.md#correcting-an-error)). Then run `python pipeline/update.py`. `values.csv` and
`values_short.csv` stay as the models wrote them. `values_corrected.csv` and `values_short_corrected.csv` are the same with the
corrections put in, and a last column, `corrected`, that says what was changed and why. Use those two; the tables and the
website do.

A correction has the columns of `values.csv`, and three more:

| Column | What it holds |
|---|---|
| `replaces` | the value the model gave; empty if the row is new |
| `reason` | why |
| `date` | when |

| To | `id` | `value` | `replaces` |
|---|---|---|---|
| change a row | the row's own | the right one | the model's |
| remove a row | the row's own | empty | the model's |
| add a row | a new one: `pmid-…-c001`, or `pmid-…-s-c001` in the short extraction | the value | empty |

- Copy the other columns from the row and change what is wrong. `reference`, `arm`, `outcome` and `field` say what a row is about and
  must stay; to change one of those, remove the row and add another.
- `by` is who corrected it. An abstract's words go in `location`, and the code checks that they are there. For a full text, give the
  place and no quote.
- To add a comparison, add all its [design tags](#design-tags).
- If a new run gives an id to another row or another value, the correction is not used until someone has looked at it again, since
  it could end up on the wrong row. `update.py` lists those.
- Every correction in use is in [the overview](../../docs/overview/corrections.md).
