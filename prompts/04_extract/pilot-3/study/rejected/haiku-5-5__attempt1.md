---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 1
checker: claude-opus-5-6
verdict: fail
problems:
- 'Criterion 1: "Record training fields only when the text describes a programme of
  repeated sessions during the study; single sessions, exercise tests and usual exercise
  do not count" changes the definitions. There, the repeated-programme requirement
  and the exclusion of single sessions, tests and usual exercise define only the design
  tag `tag_training`. They do not limit when `training`, `session_length`, `training_intensity`
  and the other training fields may be used.'
- 'Criterion 1: as a result, the extractor is told to leave out values the definitions
  ask for. The definitions give a row to what the paper did. In a study of a single
  exercise bout, the kind of exercise, its length and its intensity are study-level
  facts with matching field names, but this rule blocks them from those fields and
  offers no alternative such as `other`.'
checker_comment: 'The failure rests on one sentence, which turns the definition of
  `tag_training` into a general condition for recording any training field. Studies
  with a single exercise session would lose details of what was done. The rest agrees
  with the definitions and fixed rules: the scope of the first step, statin rows with
  `none`, comparisons and `tag_design`, `not_in_text` only for design tags, exact
  quotes, and empty columns. The instructions do not ask for calculation or outside
  knowledge, name no studies or authors, suggest no results, and are otherwise clear
  enough to apply.'
task_hash: 4dac47090f02
---
You are doing the first of two passes over a title and abstract. In this pass you extract only the study-level rows: who took part, what was done, how many people there were, and the design tags. Results, and characteristics such as age and sex, are left for the second pass. Work only from the title and abstract given to you. Do not use anything you know about the study, and do not infer details the text does not state. Begin by reading the whole abstract once to identify the study's groups, how each group relates to statin use, whether any training was done, and what kind of document it is. Then go through the text again, sentence by sentence, and write a row for each study-level fact you find. For each row, copy into the quote field the exact words it rests on, from the title or abstract. For a number, copy enough surrounding words that the quote contains the number and occurs only once in the text. Do not paraphrase quotes. Design tags come first in your reasoning. Decide which comparisons the paper makes or reports results for, using the groups that differ in statin use or in type or dose of statin. Give each such comparison its own set of design tag rows, with arm written as A vs B, or as the group name if one group is compared with itself before and after starting or stopping a statin. If the paper has no such comparison, use one set for its main comparison. Decide tag_design from how people came to be with or without the statin, not from whatever else was randomised or given to everyone. Use not_in_text for a design tag only when the text does not settle it. Every group named in the study should have a statin row, with none for a group that received no statin. Record training fields only when the text describes a programme of repeated sessions during the study; single sessions, exercise tests and usual exercise do not count, and in that case the training tag should be none trained. Extract sample sizes into the matching count fields only when the text gives them, and use n when the text gives a number without saying which stage it refers to. Do not create a row for a fact the abstract does not mention. Leave any column that does not apply as an empty string, and use none for spread_type. Do not write values for outcomes, means, differences or p-values in this pass. Before finishing, check that every row has a quote that appears word for word in the title or abstract, that no field name is outside the allowed list for this pass, and that you have not included any results or demographic characteristics.
