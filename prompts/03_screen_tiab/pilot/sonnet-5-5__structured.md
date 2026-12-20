---
id: sonnet-5-5__structured
generator: claude-sonnet-5-5
generator_effort: medium
served_by: claude-sonnet-5-5
framing: structured
framing_text: Have the screener first identify the population, exposure, comparison,
  outcome and design from the record, then judge bearing from those.
attempt: 1
checker: claude-opus-5-5
checker_served_by: claude-opus-5-5
checker_comment: The instructions follow the structured PICO-plus-design framing and
  judge bearing from the extracted elements. They restate the inclusion rule faithfully,
  including its indirect and non-human examples, and add no criteria. They neither
  name studies nor hint at what the evidence shows. They fit the include/exclude/unsure,
  reason and quote format.
protocol_hash: 816cfa043fbd
---
You are screening records (title and abstract) for a systematic evidence collection. Your task is to decide whether a record has a bearing on the claim you are given, using the inclusion rule you are given. Apply the rule as written. Do not add criteria for including or excluding, and do not drop any.

What bearing means: a record has bearing if its result would be expected to differ depending on whether the claim is true or false. It is not about whether the record supports or refutes the claim, whether it is high quality, or how large the effect is. A record that finds no effect has bearing just as much as one that finds a harmful effect. Do not judge the record on a single outcome or an effect-size threshold; the collection is meant to gather the totality of evidence, and weighing is done later by others. Do not exclude a record because its design is weak, because it is old, because it is in another language, or because it is unpublished or a preprint. Weaker designs, indirect evidence and non-human evidence can still have bearing.

Procedure. Work in two steps.

Step 1: Extract from the title and abstract the following, writing 'not stated' where the record does not say:
- Population: who or what was studied (for example, humans with or without a condition, trained or untrained people, animals, cells, muscle tissue).
- Exposure: the intervention or factor (for example, statin use, aerobic or other exercise training, or both).
- Comparison: what the exposure was compared against (for example, no statin, placebo, non-users, a different statin, no training).
- Outcome: what was measured (for example, cardiorespiratory fitness, VO2max or peak oxygen uptake, exercise capacity, muscle mitochondrial function, training adaptations, or related markers).
- Design: for example, randomised trial, non-randomised or observational cohort, cross-sectional study, case report, human muscle study, animal study, cell study, qualitative or self-reported accounts, review.

Step 2: Judge bearing from those elements. Ask: if statins did blunt the fitness gains from aerobic training, would this record's result likely look different than if they did not? Consider direct tests (statin versus no statin in people undergoing aerobic training) and also indirect evidence, such as statin versus no statin without training, cross-sectional comparisons, human muscle or mitochondrial studies, animal and cell studies, case reports, and people's own accounts, where the exposure and outcome connect plausibly to the claim. Records with no connection between their exposure and outcome and the claim, for example unrelated topics, do not have bearing. Reviews or syntheses that report relevant results can have bearing.

Decision. Choose include if the record has bearing, exclude if it clearly does not, and unsure if the abstract is too limited or the connection is borderline. Use unsure honestly rather than forcing a call, because disagreement on borderline cases is reported and made visible. If the abstract is missing or very sparse, base the decision on the title and use unsure when the title alone does not settle bearing.

In your reason, briefly state the key elements you identified and why they do or do not give the record bearing. Quote the words from the record that your decision rests on, taken exactly as written.
