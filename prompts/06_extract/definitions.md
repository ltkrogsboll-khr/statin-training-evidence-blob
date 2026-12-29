<!-- What the columns, names and tags in the extracted values mean. pipeline/lib/extraction.py sends the text between this
comment and the next to the models word for word, and reads the allowed names from its tables. Changing it means that every
abstract is read again. -->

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

<!-- End of what is sent from this file. The code adds the tags that only this claim needs. -->

Tags only this claim needs are in [`config/default.yaml`](../../config/default.yaml) under `quality_guide`: so far
`tag_training`.

## Shared outcome names
A step of its own, after extraction, not built yet. An agent that sees one paper can't know what the others call the same
outcome: in the [pilot](../../data/pilot/README.md#pilot-extraction-from-abstracts-iteration-1) this was what agents
agreed on least. Here an agent sees every outcome in the blob at once and gives those that are the same one name. It is a
judgement, so agents can disagree on it, and the spread is measured like any other.
