# Screening summary

56 records, 2016 answers.

## Decisions under each combining rule

| Rule | Forwarded | Excluded |
|---|---|---|
| either_model | 56 | 0 |
| both_models | 55 | 1 |
| any | 56 | 0 |
| majority | 56 | 0 |
| include_majority | 53 | 3 |

Records whose decision depends on the rule: 4.

## Outcome

Sent on by the rule `either_model`, and included if clear: More than half of each model's own answers are include.

| Outcome | Records |
|---|---|
| include | 47 |
| unresolved | 9 |
| exclude | 0 |

### Unresolved

Answers are include / unsure / exclude.

| Record | haiku-5-5 | gpt-6-luna |
|---|---|---|
| Exercise-Pharmacology Interactions: Metformin, Statins, and Healthspan (pmid-32783612) | 1 / 17 / 0 | 3 / 15 / 0 |
| Statin therapy in athletes and patients performing regular intense exercise - Position paper from the International Lipid Expert Panel (ILEP) (pmid-32087236) | 1 / 15 / 2 | 10 / 1 / 7 |
| Impact of coenzyme Q-10 on parameters of cardiorespiratory fitness and muscle performance in older athletes taking statins. (pmid-23306418) | 7 / 9 / 2 | 9 / 1 / 8 |
| Statin therapy depresses total body fat oxidation in the absence of genetic limitations to fat oxidation. (pmid-17410478) | 7 / 3 / 8 | 14 / 2 / 2 |
| Lovastatin use and muscle damage in healthy volunteers undergoing eccentric muscle exercise. (pmid-2006566) | 14 / 4 / 0 | 7 / 1 / 10 |
| The Effect of Atorvastatin on Habitual Physical Activity among Healthy Adults. (pmid-26197031) | 9 / 7 / 2 | 12 / 0 / 6 |
| The effects of combined treatment with beta 1-selective receptor antagonists and lipid-lowering drugs on fat metabolism and measures of fatigue during moderate intensity exercise: a placebo-controlled study in healthy subjects. (pmid-9088584) | 6 / 11 / 1 | 17 / 0 / 1 |
| Rosuvastatin combined with regular exercise preserves coenzyme Q10 levels associated with a significant increase in high-density lipoprotein cholesterol in patients with coronary artery disease. (pmid-21458815) | 17 / 1 / 0 | 8 / 2 / 8 |
| The effect of statin medication on exercise capacity (mohammad-2017-effect-statin-medication) | 17 / 1 / 0 | 18 / 0 / 0 |

## Spread of answers

Records where every answer was the same: 29 of 56 (52%).

### Where the models agree

Each model's own majority (include or unsure = forward).

| haiku-5-5 | gpt-6-luna | Records |
|---|---|---|
| forward | forward | 55 |
| forward | exclude | 1 |

### By model

| model | include | unsure | exclude | no answer |
|---|---|---|---|---|
| gpt-6-luna | 90% | 3% | 7% | 0 |
| haiku-5-5 | 86% | 11% | 3% | 0 |

### By framing

| framing | include | unsure | exclude | no answer |
|---|---|---|---|---|
| both_sides | 93% | 4% | 4% | 0 |
| counterfactual | 85% | 10% | 4% | 0 |
| direct | 80% | 7% | 13% | 0 |
| sceptic | 89% | 7% | 4% | 0 |
| specialist | 91% | 7% | 3% | 0 |
| structured | 91% | 6% | 3% | 0 |

### By generator

| generator | include | unsure | exclude | no answer |
|---|---|---|---|---|
| haiku-5-5 | 89% | 7% | 4% | 0 |
| opus-5-5 | 90% | 5% | 5% | 0 |
| sonnet-5-5 | 86% | 8% | 6% | 0 |

### By prompt

| prompt | include | unsure | exclude | no answer |
|---|---|---|---|---|
| haiku-5-5__both_sides | 95% | 4% | 2% | 0 |
| haiku-5-5__counterfactual | 86% | 11% | 4% | 0 |
| haiku-5-5__direct | 85% | 9% | 6% | 0 |
| haiku-5-5__sceptic | 95% | 3% | 3% | 0 |
| haiku-5-5__specialist | 80% | 12% | 7% | 0 |
| haiku-5-5__structured | 95% | 4% | 2% | 0 |
| opus-5-5__both_sides | 96% | 3% | 2% | 0 |
| opus-5-5__counterfactual | 89% | 8% | 3% | 0 |
| opus-5-5__direct | 72% | 6% | 21% | 0 |
| opus-5-5__sceptic | 93% | 5% | 2% | 0 |
| opus-5-5__specialist | 96% | 3% | 1% | 0 |
| opus-5-5__structured | 91% | 5% | 4% | 0 |
| sonnet-5-5__both_sides | 88% | 4% | 7% | 0 |
| sonnet-5-5__counterfactual | 80% | 12% | 7% | 0 |
| sonnet-5-5__direct | 82% | 6% | 12% | 0 |
| sonnet-5-5__sceptic | 79% | 12% | 9% | 0 |
| sonnet-5-5__specialist | 96% | 4% | 0% | 0 |
| sonnet-5-5__structured | 88% | 8% | 4% | 0 |

## Where the variation comes from

Answers compared in pairs that differ in one thing only. Repeats are the noise floor: what one prompt and model do when asked again. "Forward vs exclude" counts only disagreements that would change whether a record goes on (include and unsure both go on).

| What changes | Levels | Answer differs (include / unsure / exclude) | Forward vs exclude differs | Records affected (of 56) |
|---|---|---|---|---|
| Repeat (same prompt and model) | 1 (fixed) | – | – | – |
| Framing (same generator) | 6 | 14.1% of 5040 pairs | 7.8% | 27 |
| Generator (same framing) | 3 | 13.2% of 2016 pairs | 7.2% | 27 |
| Screening model | 2 | 16.3% of 1008 pairs | 8.2% | 27 |
| Combining rule | 5 | – | – | 4 change decision |

## By pilot group

| Group | Records | forwarded (either_model) | forwarded (both_models) | forwarded (any) | forwarded (majority) | forwarded (include_majority) |
|---|---|---|---|---|---|---|
| scoping-excluded | 16 | 16 | 15 | 16 | 16 | 15 |
| scoping-kept | 40 | 40 | 40 | 40 | 40 | 38 |
