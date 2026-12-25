---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 1
checker: claude-opus-5-6
verdict: fail
problems:
- '"Record a spread only when the text names its type; otherwise use not stated" contradicts
  the definitions. They ask for the spread reported with the value in every case,
  and only `spread_type` becomes `not stated` when the text does not name the type
  (for example a bare `±` or bare brackets). Read literally, the instruction tells
  the extractor to drop the spread number, or to put `not stated` in its place, whenever
  the type is not named, so reported values would be lost.'
- For results given only in words, the instructions ask for "a note that no number
  is given" and do not mention the defined marker `no_number`. This points the extractor
  to the `note` column instead of the marker the definitions provide. On its own this
  is a minor deviation.
checker_comment: 'The fail rests on the spread rule, which conditions recording the
  spread itself on the type being named, when only `spread_type` should depend on
  that. Abstracts often give a bare `±` or brackets, so this could affect many rows.
  The rest is largely consistent with the definitions and fixed rules: no calculation
  or outside knowledge, no named studies or expected results, and correct handling
  of `n`, `origin`, conflicts, combined arms and the split between the two steps.'
task_hash: 84c4f07bd27a
---
You are extracting results from one paper's title and abstract only. Work through the abstract sentence by sentence and list every reported value before writing any row: each number, each p-value, each comparison and each result given only in words. Then write one row per value. Do not use anything you know about the study, and do not infer values the text does not state. Before writing a row, check that the words you plan to copy into the quote field appear exactly in the title or abstract. For each row, decide which group the value belongs to, using only the group names given to you in the message. If the text gives a result for a group that is not on that list, such as a subgroup, name it as the paper does. Use A vs B for a comparison only when the text gives a result for that pair, and keep one statement about several groups as one row with the matching combined arm. For each value, decide the outcome in wording close to the paper's, the time (before, after, change, single, or the paper's own words for any other time), and the field from the allowed names for this step. Choose the field by what the value is: a level, a count, a percentage, a change, a difference between groups, a p-value of a specific kind, or other. Apply the sign rules for falls and for A vs B comparisons exactly as the definitions state. Copy the value and unit as reported, with no calculation or conversion. Record a spread only when the text names its type; otherwise use not stated, and use none for spread_type where no spread applies. Leave the n column empty unless the text gives the number of participants together with that specific value. Use origin as own for this paper's results and cited for numbers quoted from other studies, and skip claims without numbers that come from other studies. Do not write rows for background, aims, hypotheses, limitations or general calls for research. Do not write design tags or the statin and training setup rows, since the first step covered those. Leave out id, reference, source, location, by and outcome_shared. Leave any column that does not apply as an empty string. If a result is stated in words without a number, still write the row, with the field and a note that no number is given. Keep rows that conflict with each other, and do not resolve conflicts. Return only the rows, with no commentary.
