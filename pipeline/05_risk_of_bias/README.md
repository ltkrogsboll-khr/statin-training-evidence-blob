# 05 Risk of bias

**Status, 2026-12-29:** draft of the format, tried on three papers. The stage itself is not built.

Each study is described, not rated. For every domain the blob records what was done and why it matters for this claim,
so that readers and their agents can weigh the study themselves.

## Why descriptions and not ratings
- **A rating drops what a reader's agent needs.** "Some concerns" doesn't say what the concern is, or which way it could
  move the result.
- **A rating already decides part of the weight**, and the blob leaves that to the reader.
- **Ratings can be made from descriptions, but not the other way round.** Categories are a way of presenting the data,
  and different users may want different ones.

## Two parts
- **The frame**, on this page, suits any claim that one thing affects another.
- **The guide** says what to look for given this blob's claim. It is in [`config/default.yaml`](../../config/default.yaml)
  under `quality_guide`. An agent drafts it, the author edits it, and it is committed before the stage runs.

## Domains
From RoB 2 ([Sterne 2019](https://doi.org/10.1136/bmj.l4898)) and ROBINS-I
([Sterne 2016](https://doi.org/10.1136/bmj.i4919)), merged where they overlap. The facts to collect follow the questions
the tools ask, in our own words, so that a formal rating can be made without going back to the paper. The last one,
`can_show`, is our addition: it is not about bias, and a formal rating leaves it out.

| Domain | Applies when | Facts to collect |
|---|---|---|
| `randomisation` | exposure randomised | how the sequence was made; whether allocation was concealed; differences between the groups at the start |
| `confounding` | exposure not randomised | why people had the exposure or not; differences at the start; what was adjusted for and how; changes over calendar time |
| `selection` | exposure not randomised | how people came into the study; whether being included could depend on the exposure or the outcome; whether they had the exposure before follow-up began |
| `classification` | exposure not randomised | how and when exposure was established; whether the outcome could have influenced it |
| `deviations` | all | who knew the assignment; adherence; other treatment that differed between groups; whether people were analysed in the group they belonged to |
| `missing_data` | all | how many started, finished and were analysed, per group; reasons for loss; how missing data were handled |
| `measurement` | all | method, and whether it was the same in all groups; whether those measuring knew the group; whether that could affect the result |
| `reporting` | all | registration or protocol; outcomes measured but not reported in full; several measures or analyses to choose from |
| `can_show` | all | what the comparison can and can't show about the claim, even if done without bias: what was compared with what, and when; who was studied; whether it was large enough to detect a difference that matters |

- Whether the exposure was randomised is read from the comparison's tag ([04 Extraction](../../prompts/04_extract/definitions.md#design-tags)), not
  from the study's design: a trial that randomised something else is observational here.
- In a cross-over trial, `deviations` also covers carry-over between periods.
- For designs the tools were not made for (animals, cells, case reports), every domain still gets a row, with
  `not_applicable` where it makes no sense.
- A conflict within a paper is described under the domain it concerns.

## One row per description: `descriptions.csv`
| Column | Content |
|---|---|
| `id`, `reference` | id of the row and of the reference |
| `comparison` | the two groups compared (`A vs B`), named as in `values.csv` |
| `outcome_shared` | the outcome it concerns; empty if it concerns all of them |
| `domain` | one of the domains above |
| `what_was_done` | the facts, in the agent's own words, including what the text does not say; `not_in_text` if it says nothing at all |
| `source`, `location` | as in `values.csv` |
| `why_it_matters` | one to three sentences: what it could do to this result, and in which direction if that can be said |
| `by` | who wrote it |

- Every domain that applies gets a row for every comparison, so it is visible that the text is silent, and not that
  nobody looked.
- `why_it_matters` is interpretation, and agents will differ. Their descriptions are published side by side, not merged.
- It is a reading of its own, apart from extraction, which only copies. How many models read, and how the facts are checked,
  is decided after the pilot of [extraction from full texts](../04_extract/methods.md#extraction-from-full-texts). There is a
  [draft of the instructions](../../prompts/05_risk_of_bias/reader.md).

## Using the descriptions
`reference` and `comparison` match `reference` and `arm` in `values.csv`, so an agent can put a result, its design tags
and its descriptions together. For example:
- **Pick studies, then read about them:** take the comparisons where the statin was randomised and all groups trained,
  and go through what is said about each.
- **Follow one question across studies:** read `measurement` for every comparison to see where fitness was estimated
  and not measured.
- **Make your own categories:** have an agent apply RoB 2, ROBINS-I or a simpler scheme to `what_was_done`, and state
  the rule it used. `not_in_text` means that the text is silent, not that the study did it badly.

## Draft
[`pilots/05_risk_of_bias-draft/descriptions.csv`](../../pilots/05_risk_of_bias-draft/descriptions.csv): the same three papers
as the extraction draft, described by Claude Opus 5.6 in one session to test the format. Not descriptions for the blob.
