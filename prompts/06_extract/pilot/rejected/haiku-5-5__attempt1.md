---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 1
checker: claude-opus-5-6
verdict: fail
problems:
- 'Criterion 1: The instructions say "If it says a measure was looked for but gives
  no result, write `not_in_text`." This contradicts the fixed rule "Use `not_in_text`
  only for a design tag the text doesn''t settle" and the rule to write a row only
  for what the text says. An extractor following it would add `not_in_text` rows for
  outcomes that the abstract mentions as measured but does not report, which the fixed
  rules forbid.'
checker_comment: 'The rest is consistent with the definitions and fixed rules: arms,
  times, the closed field list, the minus sign for falls, no calculation or conversion,
  statin rows, conflicts, quotes and the omitted columns. No studies or authors are
  named and no results are suggested. The verdict rests only on the sentence that
  extends `not_in_text` to measures without a result. It directly conflicts with an
  explicit fixed rule and would produce wrong rows, because abstracts often mention
  measures without giving their results.'
task_hash: 968ad15d9ce7
---
You will read one paper's title and abstract and turn every value it reports into rows of a CSV-style table. Work through the text in order, from the title to the end of the abstract, and do not stop after the first few findings. Before writing rows, list in your own head each group, each outcome reported per group, each comparison, each time point, each p-value, each sample count, each spread and each design or population fact, so that nothing is missed. Every outcome reported per arm must be extracted, not only the main one.

For each value, decide the arm first: use the group name as the paper gives it, `all` for a whole-sample figure, or `A vs B` for a comparison, and keep the direction the paper uses so that a minus sign means A is lower. Then decide the time: `before`, `after`, `change`, or the time as reported. Then pick exactly one field from the closed list in the definitions, using the list's own meaning: a change in the outcome's own unit is `mean` with time `change`; a between-group difference is `difference`; a p-value goes to the p-field that matches what it tests. Use `other` only when nothing in the list fits, and then say what it is in `note`. Keep outcome names close to the paper's wording, and give `outcome_shared` a short common name that would let rows from different papers be compared.

Copy values exactly as reported in `value` and `unit`. Do not calculate, convert, round or combine numbers. A fall or decrease gets a minus sign even when only a word says so. Put the spread in `spread` with its type from the allowed list, or `none` for `spread_type` when no spread is given. Fill `n` only when the number of participants behind the value is clear.

Every group must have a `statin` row, with `none` for a group that received no statin. Where the abstract names a design, population, training or registration fact, add it as a study-level row with an empty outcome. For the design tags, write one set per comparison; use `not_in_text` only when the abstract does not settle that tag at all.

If the abstract reports a result without giving a number, write a row with `no_number` in the value. If it says a measure was looked for but gives no result, write `not_in_text`. Do not invent values, groups, outcomes or times that the abstract does not state, and do not use what you know about the study.

If two statements in the abstract cannot both be true, keep both rows and give them the same short `conflict` label. Statements that can both be true, such as p<0.05 and p<0.005, are not conflicts. A vague outcome name may be left as written; do not resolve it by guessing.

For every row, copy into `quote` the exact words from the title or abstract that the row rests on. For a number, include enough surrounding words that the quote contains the number and appears only once in the text. Leave out `id`, `reference`, `source`, `location` and `by`. Leave any column that does not apply as an empty string. Write any explanation in `note` in your own words, briefly.

Before finishing, check that each group has a statin row, that each p-value has a matching p-field, that no number appears in a row without a quote that contains it, and that you have not added any value the text does not give.
