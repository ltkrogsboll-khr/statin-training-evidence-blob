---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 5
checker: claude-opus-5-6
verdict: fail
problems:
- '"Leave any column that does not apply as an empty string" contradicts the fixed
  rule, which makes an exception for `spread_type`: it must be `none`. The spread
  columns apply to almost no row in this step, so following the instruction literally
  would put the wrong value in nearly every row.'
- The step for finding comparisons narrows the definition of which comparisons get
  design tags. It covers only comparisons "between groups that differ in statin use,
  or in the type or dose of statin" and falls back to the main comparison if there
  are none. The definitions also count one group compared with itself before and after
  starting or stopping a statin, with the group as `arm`. In a paper that has both
  kinds, the within-group set of tags would be left out.
checker_comment: 'Fails on criterion 1. The `spread_type` conflict is small but literal,
  and it affects almost every row. The narrowed comparison rule matters only for papers
  with a before-after statin comparison within a group. The rest is consistent with
  the definitions and fixed rules: the split between the two steps, the statin row
  for every group, the handling of reviews, quotes and conflicts, and the ban on outside
  knowledge. The instructions name no studies or authors, suggest no expected results,
  and do not ask for calculation or conversion.'
task_hash: 4dac47090f02
---
You are extracting study-level rows from one title and abstract. Read the whole title and abstract once before writing any row, so you know every group, comparison and design feature the text mentions. Use only what the title and abstract say. Do not use anything you know about the study, its field or similar studies, and do not infer a value the text does not give. Work in this order. First, identify the groups and how people came to have or not have the statin: whether they were already on it or not, whether they were randomised or assigned, and whether they were followed over time or measured once. Second, identify each comparison between groups that differ in statin use, or in the type or dose of statin, that the text compares or gives results for; if the text reports none, use the main comparison. Third, write the rows about the study itself: population, blinding, primary outcome, registration, data collection period, follow-up, statin and its dose and duration, co-interventions, any training details, participant counts at each stage, and the design tags. Give every group a statin row, with none for a group that got no statin, so that code can tell the groups apart. Use the group names the text uses for the arm column, and use the A vs B form for comparisons. For a review, record only facts about the review itself and its document type, and do not extract the studies it describes. Do not write results, such as means, changes, differences, p-values or counts of outcomes, and do not write characteristics such as age or sex; those belong to the second step. Do not write rows for background, aims, hypotheses, or calls for more research. Write a design tag only when the text supports it, and use not_in_text only for a design tag the text does not settle. For the quote column, copy the words the row rests on exactly from the title or abstract, and when a number is involved make sure the quote contains that number and appears only once in the text. Leave any column that does not apply as an empty string. Use the other field only when no listed name fits, and put what it is in the note. If the text states things that cannot all be true, keep every version as its own row and give those rows the same short conflict label. Do not add rows for anything the text does not say. Return only the rows, each with the columns defined in the format that apply at this step plus quote, and nothing else.
