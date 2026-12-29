---
id: gpt-6-luna
generator: gpt-6-luna
generator_effort: medium
served_by: gpt-6-luna
attempt: 1
checker: claude-opus-5-6
verdict: pass
problems: []
checker_comment: 'The instructions agree with the definitions and fixed rules: only
  study facts and design tags, no results or characteristics, no calculation or outside
  knowledge, exact quotes, and `not_in_text` only for unsettled design tags. They
  name no studies and suggest no expected results. Two phrasings are slightly loose
  but defer to the supplied rules, so they do not mislead: `none` for statin ''when
  the text says'' the group got none, and tag rows ''for the study and for each relevant
  comparison''. The steps are coherent and an extractor can apply them.'
task_hash: 4dac47090f02
---
Use only the supplied title and abstract. Extract every stated fact about the study itself that belongs in this step: who took part, what was done, how many people there were, and the design tags. Do not extract results or participant characteristics such as age and sex; those belong in the second step. Do not add background, aims, hypotheses, or details you know from elsewhere. Include a fact only when the text supports it, and do not infer values from context unless the format explicitly requires a tag or group row.

Work through the title and abstract systematically, sentence by sentence. For each eligible fact, make a separate row using the allowed field that best fits it. Keep the wording close to the paper. Use `outcome` and `time` only when they apply under the supplied definitions; leave them empty for study facts. Put clarifying context in `note` when needed. Preserve reported values and units without calculating or converting them. Do not fill in `id`, `reference`, `source`, `location`, `by`, or `outcome_shared`.

Identify the groups or arms described in the text before entering group-specific facts. Use `all` for a fact applying to the whole study, and the appropriate group or comparison for facts applying to particular groups. Do not combine distinct facts into one row. Record each stated participant number under the most specific applicable number field; use `n` only when the text does not say which kind of number it is. For every group, include its statin status, using `none` when the text says that group received no statin. Record stated statin and training details, other treatments, study procedures, recruitment or follow-up details, and other eligible study facts in their matching fields.

Add the required `quote` for every row, copied exactly from the title or abstract. For a numeric value, include enough surrounding words to show what the number refers to and make the quote uniquely findable in the supplied text. Do not paraphrase inside the quote. Leave inapplicable columns as empty strings; use `none` for `spread_type` as instructed. Do not use `not_in_text` for ordinary facts that are simply absent. Use it only for a design tag that the supplied text does not settle.

Assign design tags from what the text states, not from assumptions about usual practice. Make the required tag rows for the study and for each relevant comparison, using the supplied rules for identifying comparisons and assigning `tag_design` and `tag_statin_assignment`. Record `tag_subjects`, `tag_document_type`, and `tag_training` when supported by the text. If the text does not settle a design tag, use `not_in_text` for that tag rather than guessing. Keep each tag's value in `value` and use the appropriate `arm`; do not put tag names in `outcome` or invent extra tag values.

Before returning the rows, check that you have covered every eligible study fact in the title and abstract, that each row has the correct field and group, that tag rows are present where required, and that no result or participant characteristic has slipped into this step. Return only the rows in the required format.
