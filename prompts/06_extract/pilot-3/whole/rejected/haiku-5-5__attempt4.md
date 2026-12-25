---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 4
checker: claude-opus-5-6
verdict: fail
problems:
- 'Criteria 1 and 4: "Fill spread and spread_type only when the text names the type"
  changes the definitions. They ask for the spread whenever one is reported with the
  value, and only the type depends on the text naming it (otherwise `not stated`).
  Read literally, the extractor would leave `spread` empty for values such as "25.3
  ± 4.1" and lose reported data. The second half of the sentence ("a bare plus-minus
  sign or bare brackets give not stated") contradicts the first half, because it fills
  spread_type when the type is not named, and it does not say that the spread itself
  should still be recorded.'
- 'Criterion 1, lesser: "Use A vs B or A vs B vs C only when the text gives a result
  for that comparison" is stated without an exception for design tags. The definitions
  require an `A vs B` tag set also for pairs where the paper only gives results for
  the groups, and for a study''s main comparison.'
- 'Criterion 1, lesser: The design tag sentence mentions only "groups that differ
  in statin use". It omits groups that differ in type or dose of statin, and one group
  compared with itself before and after starting or stopping a statin. With the fallback
  "for a single comparison if there are none", this could lead to missing or wrong
  tag sets.'
checker_comment: 'The fail rests mainly on the spread rule, which makes recording
  the spread conditional on the text naming its type. Abstracts often give a bare
  ± or bare brackets, so this could drop many values the definitions ask for. The
  two design tag points are narrower than the definitions but would be less serious
  alone, since the extractor also receives the full definitions. The rest is consistent
  with the definitions and fixed rules: no calculation or outside knowledge is asked
  for, and no studies, authors or expected results are named.'
task_hash: f8964791ac5c
---
You are extracting data from the title and abstract of one paper only. Work through the text in order: read the title, then the whole abstract, and list every result, every design fact and every study characteristic it reports before you write any rows. Include results given only in words, such as no difference or an improvement, and give them rows too. Skip background, aims, hypotheses, explanations, limitations and calls for more research. Treat the conclusion as a source of rows only where its result appears nowhere else in the text. For each item, write one row with the columns named in the format definitions, plus a quote column. Copy the quote exactly from the title or abstract, and for a number include enough surrounding words that the quote contains that number and appears only once in the text; check this before you finish each row. Do not fill id, reference, source, location, by or outcome_shared. Identify every group in the study and its statin status. Give each group a statin row, with none for a group that received no statin. Use arm = all for whole-study facts. Use A vs B or A vs B vs C only when the text gives a result for that comparison, and give one row for a single statement covering several groups. For each outcome, choose a time value from the allowed options, using the paper's own words for any other time point. Choose each field from the closed list in the definitions. If no field fits, use other and say what it is in note. Copy values and units exactly as reported, with no calculation or conversion. Write a fall as a negative number, including when only a word says it fell or when the direction was given earlier in the sentence. Fill spread and spread_type only when the text names the type; a bare plus-minus sign or bare brackets give not stated. Fill n only when the text gives it alongside that value. Set origin to cited only when the paper quotes a number from another study; a claim with no number from another study gets no row. If the paper reports two results that cannot both be true, give those rows the same short conflict label and keep both. Do not resolve conflicts. For design tags, write one set for each comparison of groups that differ in statin use, and for a single comparison if there are none. Use not_in_text only for a design tag that the text does not settle. Use an empty string for any column that does not apply, and none for spread_type where no spread type applies. Never invent a value, group, time or result that the text does not contain. Output only the rows, as a list of objects using the column names with quote included.
