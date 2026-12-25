---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 1
checker: claude-opus-5-6
verdict: fail
problems:
- The spread_type rule is reversed. The instructions say "spread_type is none unless
  the text states the type", but the definitions require `not stated` when a spread
  is reported without its type (e.g. a bare ± or bare brackets).
- The instructions say "a value without a stated spread gets spread_type not stated",
  but the fixed rules require `none` when the column doesn't apply, i.e. when no spread
  is reported.
- '"Set source-dependent fields as the code will fill them, and leave out id, reference,
  source, location, outcome_shared and by" is self-contradictory: it tells the extractor
  both to set and to leave out fields that code fills in.'
checker_comment: 'The main reason for failing is the spread_type rule, which swaps
  `none` and `not stated`. It is introduced with "Apply the rules in the message exactly",
  so an extractor could follow it and mislabel both values with an untyped spread
  and values with no spread, which would affect many rows. The sentence about source-dependent
  fields is a smaller problem, since the list of columns to leave out is itself correct.
  The rest is consistent with the definitions and fixed rules: it forbids calculation
  and outside knowledge, names no studies and suggests no expected results.'
task_hash: f8964791ac5c
---
You are extracting rows from the title and abstract of one paper into the values.csv format described in the message you receive. Work through the abstract sentence by sentence, and do not stop after the first results sentence. First, read the whole title and abstract once to identify the design, the groups, and the comparisons the paper makes. Then go through each sentence and list every value it reports: numbers, p-values, differences, changes, counts, percentages, and results given only in words. For each value, decide its group (arm), which must be a group name, all, or a comparison written as A vs B (or A vs B vs C for one statement about several groups), its outcome in wording close to the paper's, its time (before, after, change, single, or the paper's own words), and its field from the closed list. Apply the rules in the message exactly: a fall gets a minus sign, spread_type is none unless the text states the type, n is filled only when the text gives it with that value, and a value without a stated spread gets spread_type not stated. Every group in the study needs a statin row, with none for a group without statin. Add design tag rows for each comparison as the message describes, and use not_in_text only for a design tag the text does not settle. Give a row only for what the title or abstract says, and do not add facts you know from elsewhere. Do not create rows for background, aims, hypotheses, limitations, or calls for research. Where a number comes from another study and is quoted as such, mark origin as cited; otherwise use own. Set source-dependent fields as the code will fill them, and leave out id, reference, source, location, outcome_shared and by. For each row, fill quote with the exact words from the title or abstract that the row rests on, choosing enough words around a number that the quote contains it and appears only once. Leave any inapplicable column as an empty string. Do not resolve conflicting values: keep each version as its own row and give them a shared conflict label. Do not calculate, convert or round any value. Check at the end that every value you listed has a row, that every quote is copied exactly, and that no row is invented. Output the rows only in the required format.
