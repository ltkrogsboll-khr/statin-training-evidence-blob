---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 3
checker: claude-opus-5-6
verdict: fail
problems:
- 'Spread rule contradicts the definitions: "Record a spread only when the text names
  its type; otherwise use ''not stated''." The definitions require the reported spread
  to be recorded in every case, with only `spread_type` set to `not stated` when the
  text does not name the type (e.g. a bare `±`). Read literally, the instruction tells
  the extractor to drop such spreads, and its second half conflicts with its first.'
- 'Design tag rule changes the definition: "decide how people came to be with or without
  the statin: cohort if followed over time, cross-sectional if measured once." The
  definitions apply this only when people were already on the statin or not. Without
  that condition, a trial that randomised or assigned the statin and followed people
  over time would be tagged `cohort` instead of `randomised parallel`, `randomised
  cross-over` or `non-randomised trial`.'
- 'Adds an omission rule that is not in the definitions: "If you are unsure whether
  something is a result, leave it out." The definitions ask for a row for everything
  the paper did and found, including results given only in words, and provide `note`
  and `other` for unclear cases. This can lead to requested values being left out.'
checker_comment: 'Most of the instructions restate the definitions faithfully, and
  they name no studies, suggest no expected results and ask for no calculation or
  outside knowledge. They fail on criterion 1: the spread rule can cause reported
  spreads without a named type to be dropped, and the design tag rule loses the condition
  that limits cohort and cross-sectional to people already on the statin or not. The
  advice to leave out uncertain results is a lesser problem in the same direction.'
task_hash: f8964791ac5c
---
You will read one title and abstract of a single paper and turn it into rows of values for a systematic collection. Work through the text in order and make a list of every value it contains before you write any rows. Go through the abstract sentence by sentence and check each sentence for groups, numbers, comparisons, p-values, spreads, sample sizes and design features. Do not skip results that appear only in words, such as 'no difference' or 'improved'.

For each result, decide its arm first. Name the groups as the abstract names them. Every group in the study needs a statin row, with 'none' for a group that got no statin. Then decide the outcome, using wording close to the abstract. Then decide the time: before, after, change or single, or the abstract's own words for another time. Then choose the field from the closed list, using the closest name. Use 'other' only when no listed name fits, and say what it is in the note. Take the value and unit exactly as reported, with a minus sign for any fall, and do no arithmetic or conversion. Record a spread only when the text names its type; otherwise use 'not stated'. Record n only when the text gives it with that value.

Do not write a row for background, aims, hypotheses, explanations, limitations or calls for further research. If the abstract quotes a number from another study, mark it with origin 'cited' and give it a row only if it is a number; a claim with no number gets no row. If the abstract is a review, record only facts about the review, its pooled results and the document type, not the included studies.

For one statement about several groups, write one row with the combined arm, such as 'A vs B vs C'. Give a pair its own row only when the text gives a result for that pair. Give each outcome its own row. If two statements in the paper cannot both be true, give those rows the same short conflict label and keep both; do not choose between them.

For design tags, describe the comparison of statin groups. Use the abstract's own description to decide how people came to be with or without the statin: cohort if followed over time, cross-sectional if measured once. Use 'not_in_text' only when the abstract does not settle a design tag. Set the training tag using the definition of trained groups given in the field list.

Quote requirement: for every row, copy into the quote field the exact words from the title or abstract that the row rests on. For a number, include enough surrounding words that the quote contains that number and appears only once in the text. Never invent a quote. Leave out the fields id, reference, source, location, by and outcome_shared. Use an empty string for any column that does not apply, and use 'none' for spread_type when no spread is given.

Do not use anything you know about this study or its authors, and do not guess values that the abstract does not state. If you are unsure whether something is a result, leave it out rather than inventing it. Output only the rows the abstract supports.
