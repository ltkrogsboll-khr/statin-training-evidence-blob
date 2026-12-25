# Screening summary

[![What the latest run added](../../docs/runs/2026-12-25.svg)](../../docs/runs/2026-12-25.md)

The latest run; [its page](../../docs/runs/2026-12-25.md) links to every study in the figure. The rest of this summary covers all references screened so far.

39 records, 1404 answers.

## Decisions under each combining rule

| Rule | Forwarded | Excluded |
|---|---|---|
| either_model | 39 | 0 |
| both_models | 38 | 1 |
| any | 39 | 0 |
| majority | 39 | 0 |
| include_majority | 37 | 2 |

Records whose decision depends on the rule: 3.

## Outcome

Sent on by the rule `either_model`, and included if clear: More than half of each model's own answers are include.

| Outcome | Records |
|---|---|
| include | 34 |
| unresolved | 5 |
| exclude | 0 |

### Unresolved

Answers are include / unsure / exclude.

| Record | haiku-5-5 | gpt-6-luna |
|---|---|---|
| Exercise-Pharmacology Interactions: Metformin, Statins, and Healthspan. (pmid-32783612) | 0 / 18 / 0 | 4 / 13 / 1 |
| Statin therapy in athletes and patients performing regular intense exercise - Position paper from the International Lipid Expert Panel (ILEP). (pmid-32087236) | 2 / 15 / 1 | 10 / 1 / 7 |
| Effect of mild endurance exercise training and pravastatin on peripheral vasodilatation of forearm resistance vessels in patients with coronary artery disease. (pmid-16079640) | 18 / 0 / 0 | 9 / 0 / 9 |
| Statin therapy does not attenuate exercise training response in cardiac rehabilitation. (pmid-24657681) | 18 / 0 / 0 | 18 / 0 / 0 |
| Impact of statin use on cardiorespiratory fitness in multi-racial men and women: The Henry Ford Exercise Testing (FIT) Project. (pmid-26126054) | 18 / 0 / 0 | 18 / 0 / 0 |

## Spread of answers

Records where every answer was the same: 27 of 39 (69%).

### Where the models agree

Each model's own majority (include or unsure = forward).

| haiku-5-5 | gpt-6-luna | Records |
|---|---|---|
| forward | forward | 38 |
| forward | exclude | 1 |

### By model

| model | include | unsure | exclude | no answer |
|---|---|---|---|---|
| gpt-6-luna | 94% | 2% | 4% | 0 |
| haiku-5-5 | 93% | 6% | 1% | 0 |

### By framing

| framing | include | unsure | exclude | no answer |
|---|---|---|---|---|
| both_sides | 95% | 3% | 1% | 0 |
| counterfactual | 93% | 4% | 3% | 0 |
| direct | 90% | 6% | 4% | 0 |
| sceptic | 93% | 4% | 3% | 0 |
| specialist | 94% | 3% | 3% | 0 |
| structured | 94% | 4% | 2% | 0 |

### By generator

| generator | include | unsure | exclude | no answer |
|---|---|---|---|---|
| haiku-5-5 | 94% | 4% | 2% | 0 |
| opus-5-5 | 94% | 4% | 2% | 0 |
| sonnet-5-5 | 93% | 4% | 4% | 0 |

### By prompt

| prompt | include | unsure | exclude | no answer |
|---|---|---|---|---|
| haiku-5-5__both_sides | 96% | 4% | 0% | 0 |
| haiku-5-5__counterfactual | 94% | 4% | 3% | 0 |
| haiku-5-5__direct | 94% | 4% | 3% | 0 |
| haiku-5-5__sceptic | 94% | 4% | 3% | 0 |
| haiku-5-5__specialist | 90% | 4% | 6% | 0 |
| haiku-5-5__structured | 96% | 4% | 0% | 0 |
| opus-5-5__both_sides | 96% | 4% | 0% | 0 |
| opus-5-5__counterfactual | 94% | 4% | 3% | 0 |
| opus-5-5__direct | 86% | 8% | 6% | 0 |
| opus-5-5__sceptic | 95% | 4% | 1% | 0 |
| opus-5-5__specialist | 97% | 3% | 0% | 0 |
| opus-5-5__structured | 95% | 4% | 1% | 0 |
| sonnet-5-5__both_sides | 94% | 3% | 4% | 0 |
| sonnet-5-5__counterfactual | 92% | 4% | 4% | 0 |
| sonnet-5-5__direct | 91% | 5% | 4% | 0 |
| sonnet-5-5__sceptic | 91% | 4% | 5% | 0 |
| sonnet-5-5__specialist | 95% | 4% | 1% | 0 |
| sonnet-5-5__structured | 92% | 4% | 4% | 0 |

## Where the variation comes from

Answers compared in pairs that differ in one thing only. Repeats are the noise floor: what one prompt and model do when asked again. "Forward vs exclude" counts only disagreements that would change whether a record goes on (include and unsure both go on).

| What changes | Levels | Answer differs (include / unsure / exclude) | Forward vs exclude differs | Records affected (of 39) |
|---|---|---|---|---|
| Repeat (same prompt and model) | 1 (fixed) | – | – | – |
| Framing (same generator) | 6 | 5.9% of 3510 pairs | 4.0% | 12 |
| Generator (same framing) | 3 | 5.6% of 1404 pairs | 3.7% | 12 |
| Screening model | 2 | 8.1% of 702 pairs | 5.3% | 12 |
| Combining rule | 5 | – | – | 3 change decision |
