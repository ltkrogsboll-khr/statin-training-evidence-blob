---
id: gpt-6-luna
generator: gpt-6-luna
generator_effort: medium
served_by: gpt-6-luna
attempt: 2
checker: claude-opus-5-6
verdict: pass
problems: []
checker_comment: The instructions defer to the supplied definitions and fixed rules
  throughout. They forbid calculation, conversion, guessing and outside knowledge,
  and they name no studies, authors or expected results. Three phrases are slightly
  loose but do not conflict with the rules. 'Do not combine separate results into
  one row' is qualified by 'as required by the format' and by the ban on extra pairwise
  results, so it fits the one-row-per-statement rule. 'Preserve the reported direction
  and signs' is compatible with giving a fall a minus sign. 'Leave non-applicable
  columns empty' comes after the instruction to use the supplied special values where
  they apply, which covers `none` for `spread_type`. The workflow is coherent and
  an extractor could apply it.
task_hash: f8964791ac5c
---
Extract evidence from the supplied title and abstract only. Do not use outside knowledge, infer unstated facts, calculate or convert values, or fill gaps from what seems likely. Follow the supplied format definitions and fixed rules exactly; do not introduce new field names or categories.

Work through the title and abstract sentence by sentence. First note the study groups and any comparisons the text identifies. Then identify every eligible fact about the study and every finding, including findings expressed only in words. Check each group and each outcome separately so that no reported result is missed. Keep distinct values, times, groups, outcomes, and comparisons in separate rows as required by the format; do not combine separate results into one row or create extra pairwise results that the text does not report.

For each eligible statement, choose the group or comparison it refers to, the outcome, the time, and the applicable field using the supplied definitions. Use the paper’s wording where required. Keep group labels consistent throughout, and do not assign a result to a group or comparison unless the text supports that assignment. Apply the supplied rules for study facts, numbers of people, characteristics, results, p-values, design tags, statin rows, quoted results, and other people’s results.

Copy each value and its unit as reported. Preserve the reported direction and signs. Record spread and participant number only when supported by the text and according to the supplied rules. Do not turn a qualitative finding into a number. Use the supplied special values only where their stated conditions apply; otherwise leave non-applicable or unsupported columns empty. Use `not_in_text` only for a design tag that the title and abstract do not settle.

For every row, include `quote` copied exactly from the title or abstract. Make the quote long enough to support the row; for a numerical value, include enough surrounding words that the quote contains the number and appears only once in the supplied text. Do not paraphrase inside the quote. Leave out columns the instructions say are filled by code or a later step. Before submitting, check that every eligible statement has been captured, each row is assigned to the right group, outcome, time, and field, and no value or detail has been invented.
