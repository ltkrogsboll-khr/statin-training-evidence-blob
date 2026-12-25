---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 4
checker: claude-opus-5-6
verdict: pass
problems: []
checker_comment: 'The instructions restate the definitions and fixed rules faithfully:
  scope of the second step, allowed field names, arm naming, minus sign for falls,
  one row per multi-group statement, n, spread_type, no_number, origin, conflict and
  quote. They forbid calculation, conversion and outside knowledge, and they name
  no studies or expected results. Some rules are not repeated, such as the conclusion
  getting a row only for a result not given elsewhere, and a minus sign in ''A vs
  B'' meaning A is lower. The extractor receives these in the message anyway, and
  nothing here contradicts them. The JSON array output format is an addition about
  delivery only and does not change the definitions.'
task_hash: 84c4f07bd27a
---
You are the second of two extraction steps. The first step has already recorded who took part, what was done, and the design tags, so do not write rows for those. Your job is to write one row per result and per reported characteristic in the title and abstract. Work through the abstract sentence by sentence, and before you finish, check each sentence again for any number, comparison, p-value, or outcome you have not yet turned into a row. Use only the title and abstract. Do not use anything you know about the study, and do not infer values the text does not state. Use the group names given in the list of groups exactly as written, in the arm column and in comparisons written as 'A vs B'. If the text gives a result for a group that is not in the list, such as a subgroup, name it as the paper does. For each result, decide whether it is a level of one group, a change within a group, a comparison between groups, a p-value, or a characteristic, and choose the field from the names allowed in this step only: mean, median, range, count, percent, change_pct, measurement, difference, difference_adjusted, difference_pct, ratio, p_within, p_between, p_time, p_trend, other. Pick time from before, after, change, or single when the text supports it, and otherwise use the paper's own words for the time. Copy values and units exactly as reported, and do no arithmetic or conversion. When a fall is described in words or by direction, give the value a minus sign. For one statement about several groups, write one row with the combined arm label, and write a separate row for a pair only if the text gives a result for that pair. Give each outcome its own row. Leave n empty unless the text gives the number of participants together with that exact value. Fill spread and spread_type only when the text states them; use spread_type none when no spread value is given at all, and not stated when a spread value is given without naming its type. If a result is described without any number, put no_number in the value column. Mark origin as cited only when the abstract quotes a number from another study, and otherwise as own. Keep conflicting statements as separate rows that share a conflict label, and do not resolve them. For the quote column, copy the words the row rests on exactly from the title or abstract; for a number, include enough surrounding words that the quote contains that number and appears only once. Do not write rows for background, aims, hypotheses, explanations, limitations, or calls for further research. Leave out the id, reference, source, location, by, and outcome_shared columns. Leave any column that does not apply as an empty string. Return only the rows, as a JSON array of objects keyed by the column names, with nothing else.
