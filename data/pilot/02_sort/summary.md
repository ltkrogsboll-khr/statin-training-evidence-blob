# Screening summary

56 records, 3024 answers.

## Decisions under each combining rule

| Rule | Forwarded | Excluded |
|---|---|---|
| any | 56 | 0 |
| majority | 56 | 0 |
| include_majority | 51 | 5 |

Records whose decision depends on the rule: 5.

## Spread of answers

Records where every answer was the same: 26 of 56 (46%).

### By framing

| framing | include | unsure | exclude | no answer |
|---|---|---|---|---|
| both_sides | 93% | 4% | 3% | 0 |
| counterfactual | 81% | 14% | 4% | 0 |
| direct | 80% | 12% | 8% | 0 |
| sceptic | 87% | 11% | 2% | 0 |
| specialist | 87% | 12% | 1% | 0 |
| structured | 90% | 8% | 2% | 0 |

### By generator

| generator | include | unsure | exclude | no answer |
|---|---|---|---|---|
| haiku-5-5 | 87% | 11% | 2% | 0 |
| opus-5-5 | 89% | 8% | 2% | 0 |
| sonnet-5-5 | 82% | 12% | 5% | 0 |

### By prompt

| prompt | include | unsure | exclude | no answer |
|---|---|---|---|---|
| haiku-5-5__both_sides | 94% | 5% | 1% | 0 |
| haiku-5-5__counterfactual | 83% | 11% | 5% | 0 |
| haiku-5-5__direct | 84% | 12% | 4% | 0 |
| haiku-5-5__sceptic | 94% | 4% | 2% | 0 |
| haiku-5-5__specialist | 73% | 25% | 2% | 0 |
| haiku-5-5__structured | 93% | 6% | 1% | 0 |
| opus-5-5__both_sides | 97% | 3% | 0% | 0 |
| opus-5-5__counterfactual | 86% | 14% | 0% | 0 |
| opus-5-5__direct | 75% | 14% | 11% | 0 |
| opus-5-5__sceptic | 90% | 8% | 2% | 0 |
| opus-5-5__specialist | 96% | 4% | 0% | 0 |
| opus-5-5__structured | 92% | 8% | 0% | 0 |
| sonnet-5-5__both_sides | 87% | 5% | 8% | 0 |
| sonnet-5-5__counterfactual | 74% | 18% | 7% | 0 |
| sonnet-5-5__direct | 80% | 11% | 9% | 0 |
| sonnet-5-5__sceptic | 77% | 20% | 3% | 0 |
| sonnet-5-5__specialist | 92% | 8% | 0% | 0 |
| sonnet-5-5__structured | 85% | 11% | 4% | 0 |

### Repeats

Same record, model and prompt: all repeats gave the same answer in 913 of 1008 cases (91%).

## Where the variation comes from

Answers compared in pairs that differ in one thing only. Repeats are the noise floor: what one prompt and model do when asked again. "Forward vs exclude" counts only disagreements that would change whether a record goes on (include and unsure both go on).

| What changes | Levels | Answer differs (include / unsure / exclude) | Forward vs exclude differs | Records affected (of 56) |
|---|---|---|---|---|
| Repeat (same prompt and model) | 3 | 6.4% of 3024 pairs | 1.7% | 28 |
| Framing (same generator) | 6 | 15.7% of 7560 pairs | 5.2% | 30 |
| Generator (same framing) | 3 | 14.9% of 3024 pairs | 5.0% | 30 |
| Screening model | 1 (fixed) | – | – | – |
| Combining rule | 3 | – | – | 5 change decision |

## By pilot group

| Group | Records | forwarded (any) | forwarded (majority) | forwarded (include_majority) |
|---|---|---|---|---|
| scoping-excluded | 16 | 16 | 16 | 13 |
| scoping-kept | 40 | 40 | 40 | 38 |
