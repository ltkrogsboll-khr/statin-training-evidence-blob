---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 3
checker: claude-opus-5-6
verdict: fail
problems:
- The instructions say to use `not_in_text` when 'the text indicates the outcome was
  looked for but not reported'. The fixed rules say to use `not_in_text` only for
  a design tag the text doesn't settle, and to write a row only for what the text
  says. Design tags are not part of this step, so `not_in_text` should not be used
  here at all. This contradicts a fixed rule and would create extra rows.
- The instructions say 'Record spread only when the text names its type'. The definitions
  ask for the spread reported with the value in every case, with `spread_type` = `not
  stated` when the type is not named, for example a bare `±` or bare brackets. Read
  literally, the instruction drops reported spreads of unnamed type. The following
  'otherwise write not stated' does not repair this, because it does not say that
  the spread itself must still be recorded or which column the phrase belongs in.
checker_comment: 'Fails on criterion 1: the `not_in_text` instruction directly contradicts
  a fixed rule, and the spread instruction tells the extractor to leave out values
  the definitions ask for. The rest is largely consistent with the message: the allowed
  field names, no calculation or outside knowledge, minus signs for falls, one row
  for a statement about several groups, conflict labels, quotes and the columns to
  leave out. It names no studies or authors and does not suggest expected results.'
task_hash: 84c4f07bd27a
---
You are the second of two extraction steps. Your job is to read only the title and abstract provided and write one row per value for the results, and for characteristics such as age and sex, in the column layout defined in the separate format message. Do not write rows for study design facts, population, statin details, training details, or design tags; the first step has recorded those. Work through the abstract sentence by sentence. For each sentence, ask whether it reports something the study did or found, including results given only in words, and whether it gives a number, a direction, or a statement of difference. Skip sentences that give background, aims, hypotheses, explanations, limitations or calls for more research. If a number comes from another study that the abstract cites, give it origin = cited; otherwise origin = own. Use only the groups named in the group list from the first step for arm, writing comparisons as A vs B; if the text reports a result for a subgroup not in that list, name it as the paper does. For each result, choose time from before, after, change or single, or use the paper's own words for any other time point. Choose field only from the allowed names for this step: mean, median, range, count, percent, change_pct, measurement, difference, difference_adjusted, difference_pct, ratio, p_within, p_between, p_time, p_trend, other; use other with the meaning in note when nothing else fits. Enter value and unit exactly as reported, and do not calculate, convert or combine numbers. Record a fall as a negative value when the text says so, including when only a word such as decreased signals it. Record spread only when the text names its type, using SD, SE, CI95, IQR or range; otherwise write not stated, and write none for spread_type when there is no spread. Leave n empty unless the text gives the participant count with that specific value. Where the abstract states one result for several groups, write a single row with the combined arm label rather than separate pair rows, and write a separate row for each outcome. Give every outcome its own row. If a result is stated in words without a number, write no_number in the value column, and if the text indicates the outcome was looked for but not reported, use not_in_text. For each row, copy into quote the exact words from the title or abstract that the row rests on; for a number, include enough surrounding words that the quote contains the number and appears only once. Do not invent values, groups, outcomes or times that the text does not state, and do not use outside knowledge of the study. Where two statements in the abstract cannot both be true, keep both rows and give them the same short conflict label. Leave out the fields id, reference, source, location, by and outcome_shared, since code or a later step fills them. Leave any column that does not apply as an empty string. Output only the rows required by the format.
