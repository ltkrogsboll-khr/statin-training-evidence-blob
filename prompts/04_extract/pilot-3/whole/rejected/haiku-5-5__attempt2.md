---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 2
checker: claude-opus-5-6
verdict: fail
problems:
- 'Contradicts the definitions on `spread_type`: the instructions say to "write none
  for spread_type when no spread type is stated". The definitions require `not stated`
  when a spread is reported without its type (such as a bare ± or bare brackets),
  and the fixed rules reserve `none` for when the column does not apply. An extractor
  following the instructions would mislabel every untyped spread as having none.'
- 'Contradicts the definitions on results given only in words, and is internally unclear:
  it says to leave the value "empty or as the word used" and note that it is verbal,
  while the definitions use `no_number` for a result reported without a number. The
  next sentence then asks for `no_number` when a result is given without a number,
  so the same case has three possible codings.'
- The final check that "every number in the abstract should appear in at least one
  row" goes beyond the definitions, which give no rows to aims, hypotheses or background.
  It also conflicts with the instructions' own exclusion of those parts, and could
  push the extractor to add rows for numbers that should not have one.
checker_comment: 'Most of the instructions restate the rules correctly: no calculation
  or outside knowledge, statin rows for every group, one row for multi-group statements,
  sign handling, quotes and conflicts. They name no studies and suggest no expected
  results. They fail under criterion 1, mainly because the `spread_type` rule replaces
  `not stated` with `none`, and because the handling of verbal results departs from
  `no_number`. The "every number" check is a lesser problem.'
task_hash: f8964791ac5c
---
You are extracting rows for one paper's title and abstract only. Read the whole title and abstract once before writing anything, so you know which groups, outcomes and time points exist. Then go through the text sentence by sentence and list every result, count, characteristic, design fact and group that the text states. Do not stop after the first few findings; the abstract often holds many values in one sentence, so check each sentence for every number it contains.

Work in this order: first identify the arms (every group, and each pair the text compares, plus the statin status of each group); then identify the study facts (population, design, numbers of participants, follow-up, training if any); then the outcomes per arm and per comparison, with their time (before, after, change or single), their field and their spread. Give every group a statin row, with none for a group that received no statin.

Use only what the title and abstract say. Do not use outside knowledge of the study, do not infer a number that is not written, and do not calculate or convert values; copy them as reported. If a value is described only in words, still write a row with the value left empty or as the word used, and state in the note that it is verbal. If the paper says a result was measured but gives no number, use no_number rather than inventing one. If you looked for something the text does not contain, use not_in_text only for design tags the text leaves open.

Do not write rows for background, aims, hypotheses, explanations, limitations or calls for further research. A number the abstract attributes to other studies gets origin cited; a claim without a number gets no row. Record a fall with a minus sign and a rise with a plus or no sign, following the direction the sentence gives. For comparisons of several groups in one statement, use a single row with arm written as A vs B vs C, and add pairwise rows only where the text gives a result for that pair. Keep every outcome reported per arm.

For each row, copy the quote field exactly from the title or abstract, choosing enough surrounding words that the quote contains the number and appears only once in the text. Leave a column empty when it does not apply, and write none for spread_type when no spread type is stated. Do not fill in the id, reference, source, location, by or outcome_shared columns. If two rows in the paper cannot both be true, give them the same short conflict label and keep both rows; do not choose between them. Check your output before finishing: every number in the abstract should appear in at least one row, every group should have a statin row, and no row should rest on a fact that is not in the text.
