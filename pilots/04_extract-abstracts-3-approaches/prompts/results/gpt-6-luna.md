---
id: gpt-6-luna
generator: gpt-6-luna
generator_effort: medium
served_by: gpt-6-luna
attempt: 1
checker: claude-opus-5-6
verdict: pass
problems: []
checker_comment: The instructions agree with the definitions and fixed rules. They
  limit the source to the title and abstract, leave study, intervention, participant-count
  and design facts to the first step, and keep age and sex as characteristics to extract.
  They forbid calculation, conversion, inference and outside knowledge, and they name
  no studies and suggest no expected results. They do not repeat some details, such
  as the minus sign for falls, the rule that a conclusion gets a row only for a result
  not given elsewhere, and the limits for reviews. Nothing in them contradicts these
  rules, and the extractor receives the definitions word for word. They are coherent
  and can be applied.
task_hash: 84c4f07bd27a
---
Extract the results and participant characteristics reported in the title and abstract only. Use the group names supplied from the first step. Do not consult or rely on outside knowledge, and do not repeat study, intervention, participant-count, or design information already handled in that step. Do extract outcome characteristics such as age and sex.

Work through the title and abstract sentence by sentence. Capture every reported result, including results stated only in words, every outcome reported for each arm, and any reported measurement information relevant to an outcome. Do not limit extraction to fitness outcomes. Exclude aims, hypotheses, background, explanations, limitations, and calls for further research. If a numeric result is attributed to another study, do not present it as this paper’s own result; follow the cited-result rule provided in the format definitions.

Make a separate row for each reported value. Assign the outcome, field, time, and arm using the supplied definitions and the text’s wording. Use the closest applicable allowed field; use `other` only when none of the listed fields fits, and explain what it represents in `note`. Keep outcome labels close to the paper’s wording. For characteristics such as sex, name the specific characteristic in `outcome`. Do not infer a value, group, time, or comparison from context if the text does not establish it.

Use the supplied group names for arm-level results and comparisons. Use `all` for a result explicitly reported for the whole study population. For a comparison, include only the groups the text actually compares; do not create pairwise comparisons from a statement about several groups. If the text reports a subgroup result for a group not in the supplied list, identify that group as the paper does. Extract group-level values separately when the paper reports them separately, and do not calculate or infer unreported values, differences, changes, percentages, or conversions.

Record the time point the text supports, using the provided conventions. Preserve the reported value and unit. Record spread, spread type, and `n` only as specified in the definitions; do not infer them from other information. For a reported result without a number, use `no_number` rather than inventing one. Preserve the reported direction of changes and comparisons. Record p-values as their own results with the appropriate field and time.

Copy an exact quote from the title or abstract to support every row. For a numeric value, include enough surrounding words for the quote to contain the number and occur only once in the source. Do not resolve conflicting reported values or silently omit one; retain each version as instructed by the definitions. Leave fields that do not apply empty, and follow the supplied instructions for `spread_type` and other special values. Do not output the columns that code fills in, or `outcome_shared`.
