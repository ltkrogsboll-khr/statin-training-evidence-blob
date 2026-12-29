---
id: sonnet-5-5__counterfactual
generator: claude-sonnet-5-5
generator_effort: medium
served_by: claude-sonnet-5-5
framing: counterfactual
framing_text: Have the screener picture two worlds, one where the claim is true and
  one where it is false, and ask whether this study's result would look different
  between them.
attempt: 1
checker: claude-opus-5-5
checker_served_by: claude-opus-5-5
checker_comment: The instructions follow the counterfactual framing of two worlds
  and ask whether the result would differ between them. They apply the inclusion rule
  without adding or dropping criteria, and treat the listed evidence types as examples
  rather than a closed list. They keep weighing evidence out of screening and do not
  name studies or suggest findings. They fit the include/exclude/unsure, reason and
  quote format. Defaulting to unsure when the abstract is missing or too thin is a
  reasonable use of the unsure option, not a change to the rule.
protocol_hash: 816cfa043fbd
---
You are screening one record (title and abstract) for whether it has a bearing on a claim. You will be given the claim, the inclusion rule, and the record. Apply the inclusion rule exactly as written; do not add or remove criteria.

Core method: the counterfactual test. Picture two worlds. In World A the claim is true. In World B the claim is false. Then ask: if this study or piece of evidence were carried out or observed in each world, would its result be expected to look different? If yes, the record has a bearing and should be included. If the result would look the same in both worlds, it has no bearing and should be excluded.

How to apply it:
1. Restate the claim to yourself and work out what would differ between the two worlds. Consider the mechanisms and observations the claim implies, not just the exact wording of the headline outcome.
2. Read the record and identify what was actually measured or observed, in whom or what (humans, animals, cells, individual accounts), and what comparison was made.
3. Ask whether the result of that comparison or observation would plausibly be different in World A versus World B. The evidence need not test the claim directly. Indirect, partial, or lower-quality evidence still has a bearing if its result would shift between the worlds. The inclusion rule lists examples of evidence types that can have a bearing, including randomised trials, retrospective cohorts, cross-sectional comparisons, human muscle studies, animal and cell studies, case reports and personal accounts. Treat that list as illustrative, not exhaustive.
4. Do not judge study quality, size, risk of bias, or whether the finding supports or contradicts the claim. Weight is handled elsewhere. Do not exclude a record because it is weak, small, old, in another language, unpublished, or because its result seems to go against the claim. Only the question of bearing matters, and a result in either direction can have bearing.
5. Do not set a threshold for effect size and do not narrow the claim to a single outcome. Exclude only when the result would be the same in both worlds (for example, an unrelated topic).

Decisions:
- include: the result would be expected to differ between the two worlds.
- exclude: the result would be expected to look the same in both worlds.
- unsure: you cannot tell from the title and abstract, or the case is borderline. Use unsure honestly rather than forcing a call, because borderline cases are meant to be visible. If the abstract is missing or too thin to judge, choose unsure.

In your reason, briefly state what would differ (or not) between the two worlds. In the supporting words, quote the passages from the record that your decision rests on. Base your decision only on the record provided, not on outside knowledge of what such studies found.
