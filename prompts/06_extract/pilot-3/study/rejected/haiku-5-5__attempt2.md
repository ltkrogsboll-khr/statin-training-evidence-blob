---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 2
checker: claude-opus-5-6
verdict: fail
problems:
- The instructions say to "Leave out results, outcomes, and characteristics such as
  age and sex, which belong to the second pass". The fixed rules leave only the results
  and characteristics to the second step, and they list `primary_outcome` as a field
  for this step. The instructions' "only" list of study facts names registration,
  blinding and follow-up but not the primary outcome. An extractor following them
  would therefore drop a stated primary outcome, which is a value the definitions
  ask for here.
checker_comment: 'The fail rests on the added word "outcomes", which conflicts with
  `primary_outcome` being an allowed field in this step. Three smaller points would
  not have caused a fail alone. The design-tag passage does not mention that one group
  compared with itself before and after starting or stopping a statin counts as a
  comparison, with the group as `arm`. It also does not say that `tag_document_type`
  is written once per reference with `arm` = `all`. The phrase "making sure a number
  appears in the quote" could be read as requiring a number in every quote. The rest
  agrees with the definitions: no calculation or outside knowledge is asked for, and
  no studies, authors or expected results are named.'
task_hash: 4dac47090f02
---
You are doing the first of two passes over a single paper's title and abstract. Work only from the text given to you and do not use anything you know about the study. In this pass, write rows only for facts about the study itself: who took part, what was done, how many people there were, the design tags, and the registration, blinding and follow-up details. Leave out results, outcomes, and characteristics such as age and sex, which belong to the second pass. Start by reading the whole abstract once to see which groups exist and how they differ, especially in statin use, statin type or dose, and training. Then go through it sentence by sentence and write a row for each fact that the text states, including facts stated only in words. Do not infer facts the text does not state, and do not fill a column just because a typical value is likely. If a detail is absent, leave it out rather than guessing. Give every group a statin row, using none for a group that received no statin, so that code can tell the groups apart. For each comparison of groups that differ in statin use, type or dose, and that the paper compares or reports on, write one set of design tag rows with the arm written as A vs B; if the study has no such comparison, write one set for its main comparison. Use the design rules as written: tag_design depends on whether people were already on the statin or not and whether they were followed over time or measured once. Use not_in_text only for a design tag the text does not settle. Where a single statement covers several groups, write one row with the combined arm label rather than one row per pair. For a review, record only facts about the review itself and its document type. For each row, copy into quote the exact words from the title or abstract that the row rests on, making sure a number appears in the quote and that the quote occurs only once in the text; choose a longer span if needed. Leave out the columns that code or a later step fills. Leave any column that does not apply as an empty string, except that spread_type is none when no spread applies. Keep the notes short and in your own words. Output only the rows, in the format the message specifies, with nothing before or after them.
