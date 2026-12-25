# Right answers

Written by `check.py`, which explains the counting. Prompt `opus-5-6` in both runs; each model answered twice per abstract. The list was written after the first run, with its errors in view.

| Model | Kind | Same abstracts, before | Same abstracts, after | New abstracts, after |
|---|---|---|---|---|
| haiku-5-5 | About a number | 42% of 38 | 82% of 38 | 77% of 22 |
| haiku-5-5 | No row expected | 86% of 14 | 100% of 14 | 100% of 8 |
| haiku-5-5 | Design tags | 43% of 30 | 73% of 30 | 75% of 12 |
| gpt-6-luna | About a number | 47% of 38 | 76% of 38 | 73% of 22 |
| gpt-6-luna | No row expected | 86% of 14 | 93% of 14 | 100% of 8 |
| gpt-6-luna | Design tags | 43% of 30 | 57% of 30 | 92% of 12 |
| opus-5-6 | About a number | 76% of 38 | 95% of 38 | 91% of 22 |
| opus-5-6 | No row expected | 86% of 14 | 86% of 14 | 100% of 8 |
| opus-5-6 | Design tags | 80% of 30 | 100% of 30 | 100% of 12 |

Sets of design tags that match no comparison on the list, per answer:

- haiku-5-5: 1.0 before, 0.5 after, 0.8 on the new abstracts
- gpt-6-luna: 1.2 before, 0.6 after, 0.6 on the new abstracts
- opus-5-6: 1.0 before, 0.0 after, 0.2 on the new abstracts

## Not right after the change

| Abstract | Where | Column | Right answer | Model | Said (answers) |
|---|---|---|---|---|---|
| pmid-23583255 | exercise plus statins vs exercise only | design tags | randomised parallel, randomised, all groups trained | gpt-6-luna | , , all groups trained · randomised parallel, randomised,  (1) |
| pmid-34891216 | (2 × 200 mg/day) | field | co_intervention | haiku-5-5 | missing (1) |
| pmid-34891216 | (2 × 200 mg/day) | field | co_intervention | gpt-6-luna | missing (2) |
| pmid-27395348 | trial, 1,353 | field | count | gpt-6-luna | n (1) |
| pmid-27395348 | from baseline to 3 months | field | follow_up | haiku-5-5 | missing (1) |
| pmid-27395348 | from baseline to 3 months | field | follow_up | gpt-6-luna | missing (1) |
| pmid-27395348 | from baseline to 3 months | field | follow_up | opus-5-6 | missing (1) |
| pmid-34590057 | pre = 1.34 ± 0.34 | spread_type | not stated | gpt-6-luna | missing (1) |
| pmid-34590057 | Study 1, before and after atorvastatin | design tags | single group before-after, assigned without randomisation, none trained | gpt-6-luna | cohort, already on it or not, some groups trained · single group before-after, not_in_text, none trained (1); cohort, already on it or not, some groups trained · single group before-after, not_in_text,  (1) |
| pmid-34590057 | Study 2, statin users vs non-users at baseline | design tags | cross-sectional, already on it or not, none trained | haiku-5-5 | cohort, already on it or not, all groups trained · not_in_text, already on it or not, none trained · single group before-after, assigned without randomisation, none trained (1) |
| pmid-34590057 | Study 2, statin users vs non-users at baseline | design tags | cross-sectional, already on it or not, none trained | gpt-6-luna | cohort, already on it or not, some groups trained · single group before-after, not_in_text, none trained (1); cohort, already on it or not, some groups trained · single group before-after, not_in_text,  (1) |
| pmid-34590057 | Study 2, statin vs no statin in the exercise group | design tags | cohort, already on it or not, all groups trained | gpt-6-luna | cohort, already on it or not, some groups trained · single group before-after, not_in_text, none trained (1); cohort, already on it or not, some groups trained · single group before-after, not_in_text,  (1) |
| pmid-9088584 | placebo 573 | spread_type | not stated | gpt-6-luna | range (1) |
| pmid-9088584 | each 3 day | field | statin_duration | haiku-5-5 | other (1) |
| pmid-9088584 | each 3 day | field | statin_duration | gpt-6-luna | duration / statin_duration (1) |
| pmid-9088584 | each 3 day | field | statin_duration | opus-5-6 | other / statin_duration (1) |
| pmid-28617869 | statin vs no statin | design tags | cross-sectional, already on it or not, none trained | haiku-5-5 | cross-sectional, already on it or not, not_in_text (2) |
| pmid-28617869 | statin vs no statin | design tags | cross-sectional, already on it or not, none trained | gpt-6-luna | cross-sectional, already on it or not, not_in_text (2) |
| pmid-26738560 | statin users vs controls | design tags | cohort, already on it or not, none trained | haiku-5-5 | cohort, already on it or not, not_in_text · single group before-after, already on it or not, not_in_text (1) |
| pmid-26738560 | statin users, before and after stopping | design tags | single group before-after, assigned without randomisation, none trained | haiku-5-5 | cohort, already on it or not, none trained · single group before-after, already on it or not, none trained (1); cohort, already on it or not, not_in_text · single group before-after, already on it or not, not_in_text (1) |
| pmid-26738560 | statin users, before and after stopping | design tags | single group before-after, assigned without randomisation, none trained | gpt-6-luna | cohort, already on it or not, none trained · single group before-after, not_in_text, none trained (2) |
| pmid-28233459 | cardiorespiratory fitness to 0.6% | value | -0.6 | haiku-5-5 | 0.6 (1) |
| pmid-28233459 | plus vitamin D 60 000 | field | co_intervention | haiku-5-5 | missing (2) |
| pmid-28233459 | plus vitamin D 60 000 | field | co_intervention | gpt-6-luna | missing (1) |
| pmid-39149614 | statin vs no statin | design tags | cross-sectional, already on it or not, none trained | haiku-5-5 | , , not_in_text · cross-sectional, already on it or not,  (1); cross-sectional, already on it or not, not_in_text (1) |
| pmid-39149614 | statin vs no statin | design tags | cross-sectional, already on it or not, none trained | gpt-6-luna | cross-sectional, no comparison without statin, not_in_text (1); cross-sectional, no comparison without statin, none trained (1) |
| pmid-36394519 | 0.19 ± 0.08 | spread_type | not stated | haiku-5-5 | sd (1) |
| pmid-36394519 | respectively; (P < .001) | field | p_within | gpt-6-luna | p_time (1) |
| pmid-27428007 | statins do not adversely affect cardiorespiratory fitness | row | none | gpt-6-luna | other: no_number (1) |
| pmid-27428007 | statins do not adversely affect cardiorespiratory fitness | row | none | opus-5-6 | difference: no_number (2) |
| pmid-40473295 | approximately 39% of adults worldwide | origin | cited | haiku-5-5 | missing (2) |
| pmid-40473295 | approximately 39% of adults worldwide | origin | cited | gpt-6-luna | missing (2) |
| pmid-40473295 | (aged 40-65 years) | field | range | haiku-5-5 | population (1); missing (1) |
| pmid-40473295 | (aged 40-65 years) | field | range | gpt-6-luna | population / range (1); population (1) |
| pmid-40473295 | (aged 40-65 years) | field | range | opus-5-6 | population / range (2) |
| pmid-31210648 | statin users vs control | design tags | cross-sectional, already on it or not, none trained | haiku-5-5 | , , none trained · cross-sectional, already on it or not,  (1) |
| pmid-25545331 | CoQ10 (600 mg/d | field | co_intervention | haiku-5-5 | missing (1) |
| pmid-25545331 | CoQ10 (600 mg/d | field | co_intervention | gpt-6-luna | missing (2) |
| pmid-25545331 | simvastatin vs placebo, first phase | design tags | randomised cross-over, randomised, none trained | haiku-5-5 | , , not_in_text · randomised cross-over, randomised,  (1); randomised cross-over, randomised, not_in_text · randomised parallel, no comparison without statin, not_in_text (1) |
| pmid-25545331 | simvastatin vs placebo, first phase | design tags | randomised cross-over, randomised, none trained | gpt-6-luna | , , none trained · , no comparison without statin,  · randomised cross-over, randomised,  (1) |
