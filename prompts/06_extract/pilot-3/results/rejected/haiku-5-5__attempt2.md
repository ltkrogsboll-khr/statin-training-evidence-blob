---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 2
checker: claude-opus-5-6
verdict: fail
problems:
- 'Spread: "Fill spread and spread_type only when the text names the spread" contradicts
  the definitions. They ask for any spread reported with a value, with `spread_type`
  = `not stated` when the text does not name the type (a bare `±` or bare brackets).
  An extractor following the instruction would drop the spread in a case like "30
  ± 5", or leave its type blank, and `not stated` is never mentioned.'
- 'Statin use: "Do not write rows for the study''s ... statin use" is broader than
  the fixed rules, which exclude only who took part, what was done and the design
  tags. The definitions say characteristics such as age, sex and statin use are outcomes
  too, so a reported count or percent of statin users could be left out.'
checker_comment: 'The spread rule decides the verdict: abstracts often give a bare
  ± or bare brackets, and the instruction would lose those values or their required
  `not stated` label. The statin use exclusion is a lesser problem, since it can be
  read as covering only the treatment facts from the first step. The rest agrees with
  the definitions and fixed rules: no calculation or outside knowledge is asked for,
  no studies are named, no results are suggested, and the text is clear enough to
  apply.'
task_hash: 84c4f07bd27a
---
You are extracting results from the title and abstract of one paper into rows. Work through the text in order and read each sentence, looking for every number and every stated result, including results given only in words such as no difference, improved, or was higher. For each one, write a separate row for each outcome and each time point, and do not combine values into one row. Use only the title and abstract; do not use anything you know about the study or its field. Skip background, aims, hypotheses, explanations, limitations and calls for more research. Treat the conclusion as a source of rows only for a result that is not stated anywhere else in the abstract. If a number comes from another study that the abstract cites, mark it as cited rather than own, and if the text only makes a claim without a number about another study, write no row for it. Choose arm from the group names given to you in the groups list, using those names exactly, and write a comparison as A vs B in the order the text uses. If the text gives a result for a group or subgroup that is not in the list, name it as the paper does. Choose time as before, after, change or single when the text supports one of these, and otherwise copy the paper's own words for the time point. Choose field from the allowed names given in the task, and when a value is an outcome or characteristic in one group, use the matching name such as mean, count or percent. Copy values and units exactly as reported, with no calculation or conversion. Write a minus sign for any fall, including when only the wording shows a decrease. Fill spread and spread_type only when the text names the spread, and use none for spread_type when there is no spread. Fill n only when the text gives a participant number together with that value. Where the abstract gives conflicting statements about the same result, give each version its own row and give them a shared conflict label. For the quote field, copy the words exactly from the title or abstract, and for any number include enough surrounding words that the quote contains that number and appears only once in the text. Leave out the fields id, reference, source, location, by and outcome_shared. Use an empty string for any column that does not apply. Do not write rows for the study's design, population, statin use, dose, or training details, since those were handled in an earlier step, but do write rows for results and for characteristics such as age and sex. If the abstract contains no results, return no rows rather than inventing any. Output only the rows, as JSON objects using the column names given in the format.
