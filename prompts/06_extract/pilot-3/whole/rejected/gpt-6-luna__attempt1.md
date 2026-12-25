---
id: gpt-6-luna
generator: gpt-6-luna
generator_effort: medium
served_by: gpt-6-luna
attempt: 1
checker: claude-opus-5-6
verdict: fail
problems:
- 'Criterion 1: The instructions say to include a statin row for each group, "using
  an empty value where the text does not identify the statin status". This adds a
  convention that the definitions and fixed rules do not contain. The fixed rules
  say to write a row only for what the text says, and they reserve empty strings for
  columns that do not apply. The definitions give `none` for a group that got no statin
  and provide no empty-value statin row. An extractor following this would produce
  statin rows that state nothing and have no words in the abstract to quote, although
  every row needs a supporting quote. Code that uses the statin row to tell the groups
  apart would also get blank entries with no defined meaning.'
checker_comment: The rest of the instructions is consistent with the supplied definitions
  and rules. They forbid calculation, guessing and outside knowledge, name no studies
  or authors, suggest no expected results, and are clear enough to apply. The only
  reason for failing is the added rule to write statin rows with an empty value when
  the statin status is not stated.
task_hash: f8964791ac5c
---
Extract evidence from the supplied title and abstract only. Follow the supplied definitions and fixed rules; do not use outside knowledge or infer facts the text does not establish.

Read the title and abstract carefully, then review them again specifically for results, group descriptions, study characteristics, numbers of participants, comparisons, time points, and design tags. Capture every eligible fact and result, including results stated only in words and every outcome reported per arm. Do not include background, aims, hypotheses, explanations, limitations, or calls for further research. Keep distinct values, outcomes, groups, comparisons, and time points in separate rows as required by the supplied rules. Do not duplicate a fact merely because it is repeated, except where the rules require retaining conflicting versions.

For each row, identify the group or comparison the statement applies to, the measured outcome when applicable, its time, and the appropriate field from the supplied closed list. Record study facts under the appropriate study field rather than as outcomes. Distinguish within-group results from between-group comparisons and from pooled time effects. Include reported participant counts, characteristics, training and treatment details, measurements, and statistical results when eligible. Do not restrict extraction to fitness outcomes. For each group, include the required statin row; record only what the text supports, using an empty value where the text does not identify the statin status.

Preserve reported values and units without calculating, converting, or adding precision. Record spread and participant number only as supported by the text. Apply the supplied conventions for direction, comparison arms, missing numbers, conflicts, and design tags. Assign design tags to the relevant comparison set or sets, and use `not_in_text` only as instructed for an unsettled design tag. Do not guess a tag from the study’s apparent purpose or from information outside the supplied text.

For every row, include `quote` copied exactly from the title or abstract and sufficient to support that row. For a numeric value, include enough surrounding words that the quote contains the number and occurs only once in the supplied text. Keep outcome wording close to the paper’s wording; do not create a shared outcome name.

Return one row per value using the supplied format, including `quote`. Leave out the columns the instructions say are filled in by code or a later step. Leave inapplicable columns empty, and follow the supplied instruction for `spread_type`. Before returning the rows, check that each eligible statement has been captured, each row has the correct arm, outcome, time, and field, and no value or detail has been invented.
