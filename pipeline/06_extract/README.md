# 06 Extraction

**Status, 2026-12-23:** draft of the value format, tried on three papers, and a pilot on 12 abstracts, run
on 2026-12-23 ([below](#pilot-on-abstracts)). The stage itself is not built.

The draft is in [`data/pilot/06_extract/`](../../data/pilot/06_extract/): 315 values taken out by Claude Opus 5.6 in one
session, to test the format. They are not extraction for the blob. The papers: Mikus 2013 (abstract and full text),
Rengo 2014 (a letter without an abstract) and Kuhlman 2022 (abstract only).

## One row per value: `values.csv`
| Column | Content |
|---|---|
| `id` | id of the row |
| `reference` | id of the reference |
| `arm` | the group, `all`, or a comparison (`A vs B`) |
| `outcome` | what was measured, close to the paper's wording; empty for facts about the study |
| `outcome_shared` | the same outcome under one name across the blob, so rows can be compared |
| `time` | `before`, `after`, `change`, or as reported |
| `field` | what the value is, from the [list below](#names-for-field) |
| `value`, `unit` | as reported; nothing is calculated or converted here |
| `spread`, `spread_type` | the spread reported with the value; the type is `SD`, `SE`, `CI95`, `IQR`, `range` or `not stated` |
| `n` | number of participants behind the value, if clear |
| `source` | `abstract`, `text`, `table`, `figure` or `supplement` |
| `location` | where in the source |
| `conflict` | a short label shared by rows in one paper that cannot all be true; empty otherwise |
| `note` | in the agent's own words |
| `by` | who extracted it |

- Values from the abstract and the full text are separate rows; neither replaces the other. Filtering on
  `source = abstract` gives the abstract-only dataset.
- A fall gets a minus sign, also when only a word says so: "decreased by 4.5%" is `-4.5`. In `A vs B`, a minus sign means
  that A is lower.
- Values read off a figure have `source = figure` and are approximate.
- `not_in_text`: looked for, not in the text we have. `no_number`: the paper reports the result but gives no number.
- Every group has a `statin` row, with `none` for a group that got no statin. That tells code which group is which.
- `outcome_shared` is a judgement, so agents can disagree on it, and the spread is measured like any other. A vague name
  in an abstract may be settled by the full text.
- A conflict is kept, not resolved: all versions stay, and an analysis says which it uses. `p < 0.05` in one place and
  `p < 0.005` in another is not a conflict, since both can be true.
- Every outcome reported per arm is extracted, not only fitness.

## Names for `field`
A closed list, so that agents differ on what a paper says and not on what to call it.

| About | `field` |
|---|---|
| The study | `population`, `blinding`, `primary_outcome`, `registration`, `data_collection_period` |
| Statin | `statin`, `dose`, `statin_duration` (how long they had taken it, also before the study), `co_intervention` |
| Training | `training` (what kind), `duration`, `training_frequency`, `session_length`, `training_intensity`, `sessions_prescribed`, `training_adherence` |
| Numbers of people | `n_screened`, `n_randomised`, `n_completed`, `n_analysed`; `n` if the text does not say which; `n_studies` in a review |
| An outcome or characteristic in one group | `mean`, `median`, `range`, `count`, `percent`, `change_pct`; `measurement` (how it was measured) |
| Two groups compared | `difference`, `difference_adjusted` (what for goes in `note`), `difference_pct`, `ratio` |
| p-values | `p_within` (one group, before against after), `p_between` (groups compared; with `time` = `change`, whether they changed differently), `p_time` (all groups together, before against after), `p_trend` |
| Anything else | `other`, with what it is in `note` |

- A change in the outcome's own unit is `mean` with `time` = `change`.
- Characteristics such as age and sex are outcomes too: `count` with outcome `sex: male`.
- Many `other` rows of the same kind mean that a name is missing from the list.

## Design tags
Rows in `values.csv` with fixed values, for finding subsets of studies. One set per comparison (`arm` is `A vs B`), since
one study can hold several: a trial that randomised exercise is observational about statins.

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

## Example of use
[`example_vo2max.md`](../../data/pilot/06_extract/example_vo2max.md) is a table made from the draft by a short script. It
shows how the data can be used and is not a result.

## Pilot on abstracts
Measures how much agents differ when they extract from the same abstract. It tests the method and is not extraction for
the blob. Settings, with the 12 abstracts and why each was chosen:
[`config/pilot-06_extract.yaml`](../../config/pilot-06_extract.yaml). What it showed:
[`data/pilot/`](../../data/pilot/README.md#pilot-extraction-from-abstracts-iteration-1).

- **Varied:** three models, three prompts (one written by each model) and two repeats. The definitions above are read
  from this page and sent word for word, so a prompt only says how to go about the work.
- **Not told the claim:** neither the extractors nor the prompt writers see it, so it can't steer what they find.
- **Quotes:** every row comes with the words it rests on, copied from the abstract. Code checks that they are there.
- **Matching:** two agents have found the same value if they point at the same number in the abstract, whatever they
  call it. How far they agree on the field, group, time, outcome and `outcome_shared` is then measured separately.
  Groups are compared twice: by name, and by whether they are the same group under different names. Rows without a number
  are compared on whether the field was filled in, and the design tags on their value.
- **Numbers nobody extracted** are listed, since an omission shared by all agents gives no disagreement.

```bash
python pipeline/06_extract/generate_prompts.py --config config/pilot-06_extract.yaml   # write and check the prompts
python pipeline/06_extract/extract.py --config config/pilot-06_extract.yaml            # extract
python pipeline/06_extract/compare.py --config config/pilot-06_extract.yaml            # compare the answers
```
The first two show the number of calls and the cost, and send nothing without `--yes`.

## Corrections
A correction ([`METHODS.md`](../../METHODS.md) section 6) is a row of its own in `corrections.csv`, with the same
columns plus date, reason and the value it replaces, so a re-run doesn't wipe it out. If a re-run or a new version of
the paper gives a different value from the one that was corrected, the correction is flagged for another look.
