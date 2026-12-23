# 06 Extraction

**Status, 2026-12-23:** draft of the value format, tried on three papers. The stage itself is not built.

The draft is in [`data/pilot/06_extract/`](../../data/pilot/06_extract/): 320 values taken out by Claude Opus 5.6 in one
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
| `field` | what the value is: `mean`, `change_pct`, `p_between`, `n_randomised`, `dose`, … |
| `value`, `unit` | as reported; nothing is calculated or converted here |
| `spread`, `spread_type` | the spread reported with the value (SD, SE), or `not stated` |
| `n` | number of participants behind the value, if clear |
| `source` | `abstract`, `text`, `table`, `figure` or `supplement` |
| `location` | where in the source |
| `conflict` | a short label shared by rows in one paper that cannot all be true; empty otherwise |
| `note` | in the agent's own words |
| `by` | who extracted it |

- Values from the abstract and the full text are separate rows; neither replaces the other. Filtering on
  `source = abstract` gives the abstract-only dataset.
- Values read off a figure have `source = figure` and are approximate.
- `not_in_text`: looked for, not in the text we have. `no_number`: the paper reports the result but gives no number.
- Every group has a `statin` row, with `none` for a group that got no statin. That tells code which group is which.
- `outcome_shared` is a judgement, so agents can disagree on it, and the spread is measured like any other. A vague name
  in an abstract may be settled by the full text: Mikus's abstract says only "cardiorespiratory fitness".
- A conflict is kept, not resolved: all versions stay, and an analysis says which it uses. `p < 0.05` in one place and
  `p < 0.005` in another is not a conflict, since both can be true.
- Every outcome reported per arm is extracted, not only fitness.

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

## Corrections
A correction ([`METHODS.md`](../../METHODS.md) section 6) is a row of its own in `corrections.csv`, with the same
columns plus date, reason and the value it replaces, so a re-run doesn't wipe it out. If a re-run or a new version of
the paper gives a different value from the one that was corrected, the correction is flagged for another look.
