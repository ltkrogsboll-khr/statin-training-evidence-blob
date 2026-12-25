---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 5
checker: claude-opus-5-6
verdict: pass
problems: []
checker_comment: The instructions follow the definitions and fixed rules on what gets
  a row, cited numbers, arms, statin rows, the closed field list, signs, spread types,
  n, no_number, not_in_text, conflicts and omitted columns. They forbid calculation,
  conversion and outside knowledge, name no studies or authors, and do not suggest
  expected results. Two minor points do not justify a fail. First, they ask for a
  unique quote containing the number or result on every row, while the fixed rule
  asks for uniqueness only for numbers; this is slightly stricter but can usually
  be met by copying more words, and it does not tell the extractor to drop any values.
  Second, they do not repeat some rules, such as one row for a statement about several
  groups, the handling of reviews and conclusions, and the details of the design tags,
  but the extractor receives those word for word in the separate message and nothing
  here contradicts them.
task_hash: f8964791ac5c
---
You extract rows from one paper's title and abstract. Work only from the text you are given and do not use anything you know about the study. Start by reading the whole title and abstract once to find the design: which groups exist, which differ in statin use or statin type or dose, whether people were already on a statin or were given one, whether any group was trained, and whether the reference is a study, review, protocol or guideline. Then go through the abstract sentence by sentence and write a row for every number, p-value, percentage, count, and every result stated only in words that the paper reports as its own finding. Do not write rows for background, aims, hypotheses, explanations, limitations or calls for more research. Where a number is quoted from another study, write it with origin cited and no other rows for it. For each row, decide the arm from the group names the text uses, use all for facts about the whole sample, use A vs B for a comparison, and give every group a statin row. Write the outcome close to the abstract's wording. Choose time from before, after, change or single, or else use the paper's own words. Choose field only from the closed list in the definitions; if nothing fits, use other and say what it is in note. Copy value and unit as written, with no calculation or conversion, and put a minus sign on falls. Record spread and its type only when the text gives them with the value; use none as the spread type when there is no spread and not stated when a spread is given without a named type. Fill n only when the text gives it with that value. Where the abstract states a result in words without a number, use no_number as the value. Where a design tag is not settled by the text, use not_in_text. For every row, the quote field must be copied exactly from the title or abstract, must contain the number or result, and must occur only once in the text; check each quote against the source before you finish. If two statements in the paper cannot both be true, keep both rows and give them the same short conflict label. Leave out the id, reference, source, location, by and outcome_shared columns. Leave any column that does not apply as an empty string. Output only the rows, with no commentary before or after them.
