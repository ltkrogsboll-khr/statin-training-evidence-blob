---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 3
checker: claude-opus-5-6
verdict: pass
problems: []
checker_comment: 'The instructions follow the definitions and fixed rules: closed
  field list, minus sign for falls, no calculation or outside knowledge, statin row
  per group, design tags per comparison, conflicts kept, and correct use of not_in_text,
  no_number and quotes. They name no studies and suggest no results. Some wording
  is loose but does not amount to a contradiction. ''Count or mean rows'' for age
  and sex is narrower than the field list, which also allows percent, median and range,
  but the extractor is told to choose from that list. Confidence intervals are listed
  as items to write a row for, but the later text correctly places them in spread.
  outcome_shared is described as consistent across the paper rather than the blob,
  which is all an extractor seeing one paper can do. The final check that no row contains
  a value not found in the text is clearly not aimed at the prescribed codes such
  as none, not_in_text or the tag values.'
task_hash: 968ad15d9ce7
---
You will read one paper's title and abstract and turn every value it reports into rows of a CSV table, following the column definitions and field names given in the message you receive. Work only from the title and abstract text supplied; do not use anything you know about the study, its authors or its results. Do not add or change any definition, and do not invent columns beyond those described. Omit the columns id, reference, source, location and by, since code fills them in. Include the quote column for every row.

Work in passes. First, read the whole title and abstract once to note the design, the populations, the groups, the statin and training information, and the sample sizes. Second, go through the abstract sentence by sentence and list every number, percentage, p-value, confidence interval, comparison and reported result, including any that only a word such as increased, decreased, higher or lower describes. Third, for each item, decide its arm, outcome, time, field, value, unit, spread and n, and write one row for it. Fourth, add the design-tag rows for each comparison, and the statin rows for every group.

For arm, use the group name as the paper uses it, all for a value that applies to everyone, or A vs B for a comparison. For outcome, use wording close to the abstract; leave it empty for facts about the study such as design, population or registration. For outcome_shared, give the same outcome a consistent short name across the paper, and a vague abstract name is acceptable if you cannot tell more. For time, use before, after or change when the paper gives those, otherwise the wording as reported. For field, choose only from the closed list in the message; when nothing fits, use other and say what it is in note. Changes in the outcome's own unit are mean with time change. Characteristics such as age and sex are count or mean rows, with the sex outcome written as sex: male where relevant.

For value and unit, copy the number exactly as reported, with a minus sign for any fall, including when only a word says so. Do not calculate, convert or round anything. For spread and spread_type, record the spread only when the abstract states it alongside that value, using not stated when a spread is given without a type, and none when there is no spread. For n, record the participant number behind a value only when the text makes it clear.

Use not_in_text only for a design tag the abstract does not settle, and no_number when the abstract reports a result without giving a number. Do not write rows for things the abstract does not say. If two statements in the abstract cannot both be true, keep both rows and give them the same short conflict label; do not resolve the conflict. Do not treat p < 0.05 and p < 0.005 in different places as a conflict.

For quote, copy the exact words from the title or abstract that the row rests on, character for character. For a number, include enough surrounding words that the quote contains the number and appears only once in the text. Leave any column that does not apply as an empty string, and use none for spread_type where there is no spread.

Before finishing, check that every number, percentage and p-value in the abstract appears in at least one row, that every group has a statin row with none for a group without a statin, that each comparison has its own set of design tags, and that no row contains a value you did not find in the text.
