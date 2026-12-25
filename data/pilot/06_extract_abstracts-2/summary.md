# Extraction pilot: summary

96 answers on 16 abstracts, 3467 rows. Written by `compare.py`.

## How much answers differ when one thing changes

Read across: how often two answers find the same numbers and, for the numbers both found, how often they say the same about them. "Any name" counts groups as the same when only their names differ.

| What changes | Pairs | Numbers found by both, of those found by either | Same value | Same field | Same group | Same group, any name | Same time | Same spread | Fields without a number filled in by both, of either | Same design tags |
|---|---|---|---|---|---|---|---|---|---|---|
| Repeat (same model and prompt) | 48 | 93% | 100% | 95% | 78% | 98% | 95% | 100% | 77% | 97% |
| Prompt (same model) | 0 | – | – | – | – | – | – | – | – | – |
| Model (same prompt) | 96 | 90% | 100% | 93% | 71% | 92% | 86% | 100% | 56% | 89% |

## By model

| Model | Answers | Rows per answer | placed | ambiguous | no_number | not_in_quote | bad_quote | `other` | Tag value not on the list |
|---|---|---|---|---|---|---|---|---|---|
| haiku-5-5 | 32 | 30 | 52% | 1% | 47% | 0% | 0% | 5% | 0 |
| gpt-6-luna | 32 | 37 | 44% | 1% | 51% | 1% | 2% | 3% | 0 |
| opus-5-6 | 32 | 41 | 45% | 0% | 55% | 0% | 0% | 3% | 0 |

`placed`: the number was found at one place in the abstract. `ambiguous`: the quote holds the number more than once, so the row is left out of the comparison. `no_number`: the value is words. `not_in_quote`: the number is not in the quoted words. `bad_quote`: the quoted words are not in the abstract.

## By abstract

| Abstract | Rows per answer (lowest to highest) | Numbers in the text | Extracted by every answer | By some | By none |
|---|---|---|---|---|---|
| Simvastatin impairs exercise training adaptations (pmid-23583255) | 24 to 28 | 14 | 14 | 0 | 0 |
| The effect of 8 weeks of physical training on muscle performance and maximal fat oxidation rates in patients treated with simvastatin and coenzyme Q10 supplementation (pmid-34891216) | 39 to 57 | 35 | 18 | 16 | 1 |
| Statins and Exercise Training Response in Heart Failure Patients: Insights From HF-ACTION (pmid-27395348) | 15 to 46 | 8 | 3 | 5 | 0 |
| The impact of statin therapy and aerobic exercise training on skeletal muscle and whole-body aerobic capacity (pmid-34590057) | 39 to 53 | 52 | 19 | 33 | 0 |
| The effects of combined treatment with beta 1-selective receptor antagonists and lipid-lowering drugs on fat metabolism and measures of fatigue during moderate intensity exercise: a placebo-controlled study in healthy subjects. (pmid-9088584) | 53 to 89 | 79 | 26 | 47 | 6 |
| Statins are related to impaired exercise capacity in males but not females (pmid-28617869) | 28 to 42 | 43 | 13 | 18 | 12 |
| Short-term cessation of statin therapy does not alter aerobic exercise performance in physically active middle-aged adults (pmid-26738560) | 31 to 39 | 27 | 15 | 10 | 2 |
| Vitamin D supplementation improves simvastatin-mediated decline in exercise performance: A randomized double-blind placebo-controlled study (pmid-28233459) | 36 to 41 | 19 | 9 | 9 | 1 |
| Association of statins with peak oxygen consumption in 4,941 adults: A cross-sectional study (pmid-39149614) | 17 to 25 | 30 | 10 | 13 | 7 |
| Effects of Statins on Fat Oxidation Improvements After Aerobic Exercise Training (pmid-36394519) | 35 to 48 | 39 | 17 | 20 | 2 |
| The Effects of Statins on Physical Activity or Physical Fitness Among Adults: A Systematic Review and Meta-Analysis of Randomized Controlled Trials (pmid-30747563) | 9 to 19 | 14 | 7 | 5 | 2 |
| An update on the relationship between statins and physical activity (pmid-27428007) | 1 to 7 | 2 | 0 | 1 | 1 |
| Investigating the combined effects of statins and exercise on skeletal muscle mitochondrial content and function, cardiorespiratory fitness and quality of life in individuals with dyslipidaemia: protocol for a randomised placebo-controlled trial (pmid-40473295) | 24 to 35 | 18 | 3 | 9 | 6 |
| Aerobic Exercise Performance and Muscle Strength in Statin Users-The LIFESTAT Study (pmid-31210648) | 35 to 53 | 38 | 21 | 16 | 1 |
| Sex Patterns of Statin Therapy and Multicomponent Exercise Training on Cardiorespiratory Fitness in Older Adults with Dyslipidemia: A 24-Month Cohort Study. (pmid-42347439) | 34 to 45 | 20 | 14 | 2 | 4 |
| A randomized trial of coenzyme Q10 in patients with confirmed statin myopathy (pmid-25545331) | 42 to 64 | 32 | 20 | 12 | 0 |

"By some" includes numbers used only as a spread or as n.

## Names given to the same outcome

`outcome` for numbers that got more than one name, most common first.

**pmid-34891216**

- mfo / maximal fat oxidation (mfo) (5 numbers)
- (empty) / number of participants (3 numbers)
- (empty) / training duration (1 numbers)
- (empty) / simvastatin dose (1 numbers)
- (empty) / coq10 supplementation (1 numbers)
- maximal workload / v̇o2max / maximal oxygen uptake (v̇o2max) / vo2max / maximal oxygen uptake and maximal workload (1 numbers)

**pmid-27395348**

- (empty) / chronic hf with ejection fraction (1 numbers)
- statin use at baseline / statin use / (empty) / statins prescribed at baseline (1 numbers)
- statin use at baseline / statin use / patients prescribed statins at baseline / statins prescribed at baseline (1 numbers)
- quality of life / peak oxygen consumption / 6-min walk distance / treatment interaction with exercise training on change in quality of life and exercise capacity / treatment interaction between statin use and et on change in quality of life and aerobic capacity (1 numbers)

**pmid-34590057**

- muscle oxidative capacity / muscle oxidative capacity (kpcr) (15 numbers)
- (empty) / training (1 numbers)
- muscle oxidative capacity / skeletal muscle aerobic capacity / muscle oxidative capacity (kpcr) (1 numbers)

**pmid-9088584**

- total fat oxidation / total fat oxidation during exercise (9 numbers)
- plasma free fatty acid (ffa) concentration / plasma free fatty acid concentration (5 numbers)
- (empty) / other treatment (4 numbers)
- (empty) / healthy young volunteers (1 numbers)
- (empty) / exercise test protocol (1 numbers)
- (empty) / exercise test duration (1 numbers)
- (empty) / exercise test intensity (1 numbers)
- (empty) / statin duration / treatment period (1 numbers)
- plasma free fatty acid (ffa) concentration / plasma free fatty acid concentration during exercise / plasma free fatty acid concentration (1 numbers)

**pmid-28617869**

- sex: male / males (1 numbers)

**pmid-26738560**

- (empty) / participants (2 numbers)
- vo2peak / time to exhaustion / aerobic exercise performance (2 numbers)
- (empty) / statin duration (1 numbers)
- (empty) / interval between vo2peak and time to exhaustion tests (1 numbers)
- (empty) / statin cessation period (1 numbers)
- (empty) / control period (1 numbers)
- vo2peak / time to exhaustion (1 numbers)

**pmid-28233459**

- (empty) / age (1 numbers)

**pmid-39149614**

- vo2 peak / peak oxygen consumption (vo2 peak) (2 numbers)
- (empty) / cpet (1 numbers)
- (empty) / participants included / participants included in the study (1 numbers)
- sex: male / sex: men (1 numbers)
- sex: female / sex: women (1 numbers)
- vo2 peak / attenuation of peak oxygen consumption (vo2 peak) reduction / vo2 peak reduction attenuation, 150 to 300 min/week physical activity / vo2 peak reduction associated with statins (1 numbers)
- vo2 peak / attenuation of peak oxygen consumption (vo2 peak) reduction / vo2 peak reduction attenuation, 301 to 600 min/week physical activity / vo2 peak reduction associated with statins (1 numbers)
- vo2 peak / attenuation of peak oxygen consumption (vo2 peak) reduction / vo2 peak reduction attenuation, over 600 min/week physical activity / vo2 peak reduction associated with statins (1 numbers)
- vo2 peak / vo2 peak reduction associated with statins / attenuation of peak oxygen consumption (vo2 peak) reduction / vo2 peak reduction attenuation by weekly physical activity (1 numbers)

**pmid-36394519**

- (empty) / participants (3 numbers)
- (empty) / exercise training (1 numbers)
- v˙o2max, fomax and shape of the workload-fat oxidation curve / v˙o2max / fomax / shape of the workload-fat oxidation curve (1 numbers)

**pmid-30747563**

- maximal exercise time / maximal exercise time in exercise testing / exercise time (2 numbers)
- (empty) / included randomized controlled trials / included studies (1 numbers)
- (empty) / total participants in included trials / total participants (1 numbers)
- (empty) / trials contributing data to meta-analysis / studies contributing data for meta-analysis (1 numbers)

**pmid-40473295**

- (empty) / age (1 numbers)

**pmid-31210648**

- (empty) / group size (3 numbers)
- (empty) / survey / survey size (1 numbers)
- survey response rate / response rate (1 numbers)
- statin-associated myalgia / statin-associated myalgia prevalence / prevalence of statin-associated myalgia among statin-using responders / prevalence of statin-associated myalgia / prevalence of statin-associated myalgia among responders using statins (1 numbers)

**pmid-42347439**

- cardiorespiratory fitness (crf) / crf (women) / cardiorespiratory fitness (crf) in women / crf (4 numbers)
- (empty) / participants (3 numbers)
- sex: female / female sex (3 numbers)
- cardiorespiratory fitness (crf) / crf (men) / cardiorespiratory fitness (crf) in men / crf (2 numbers)
- cardiorespiratory fitness (crf) / crf (women vs men) / crf change, women vs men / crf (2 numbers)
- (empty) / follow-up (1 numbers)

**pmid-25545331**

- subjects reporting pain / subjects reporting muscle pain / reported muscle pain / subjects reported pain / reported pain (3 numbers)
- (empty) / statin myalgia confirmed (1 numbers)
- (empty) / muscle pain with simvastatin but not with placebo / randomised / developed muscle pain with simvastatin but not placebo / muscle pain (1 numbers)
- bpi pain interference score / bpi pain severity score / bpi pain severity / bpi pain interference (1 numbers)
- bpi pain severity score / bpi pain severity (1 numbers)
- bpi pain interference score / bpi pain interference (1 numbers)
- muscle strength / vo2max / arm muscle strength / leg muscle strength / maximal oxygen uptake (vo2max) (1 numbers)
- (empty) / crossed-over subjects / crossed over to alternative treatment (1 numbers)
- muscle pain with simvastatin but not with placebo / developed muscle pain with simvastatin / developed symptoms during crossover / patients complaining of statin myalgia who developed symptoms during statin vs placebo crossover / patients with symptoms during statin-versus-placebo crossover (1 numbers)

## Numbers nobody extracted

**pmid-34891216**

- 8: “…The effect of 8 weeks of physical train…”

**pmid-9088584**

- 1: “…effects of combined treatment with beta 1-selective receptor anta…”
- 1: “…fects of different combinations of beta 1-selective adrenoceptor …”
- 1: “…rmined maximal oxygen uptake (VO2 max), one following each 3 day …”
- 90: “…son with placebo, P = 0.0001. Following 90 min of exercise FFA le…”
- 90: “…rcise in comparison with placebo. After 90 min of exercise, plasm…”
- 1: “…ealthy volunteers, combinations of beta 1-selective blockers and …”

**pmid-28617869**

- 2: “…s assessed during symptom-limited CPET. Two linear regression mod…”
- 1: “…ith statin usage were calculated. Model 1 adjusted for age, sex, …”
- 2: “…tion, and physical inactivity and model 2 additionally for body m…”
- 95: “…ed with lower VO2peak (no statin: 2336; 95%-confidence interval […”
- 95: “…erval [CI]: 2287-2,385 vs. statin 2090; 95%-CI: 2,031-2149 ml/min…”
- 95: “… < .0001) and VO2@AT (no statin: 1,172; 95%-CI: 1,142-1,202 vs. s…”
- 95: “… 95%-CI: 1,142-1,202 vs. statin: 1,111; 95%-CI: 1,075-1,147 ml/mi…”
- 95: “…not females (VO2peak: no statin: 1,467; 95%-CI: 1,417-1,517 vs. s…”
- 95: “… 95%-CI: 1,417-1,517 vs. statin: 1,503; 95%-CI: 1,426-1,579 ml/mi…”
- 95: “…n; P = 1.00 and VO2@AT: no statin: 854; 95%-CI: 824-885 vs. stati…”
- 95: “…n: 854; 95%-CI: 824-885 vs. statin 864; 95%-CI: 817-911 ml/min; P…”
- 2: “…5%-CI: 817-911 ml/min; P = 1.00). Model 2 revealed similar result…”

**pmid-26738560**

- 1: “…xercise performance did not change with 1 mo of statin cessation …”
- 1: “…ed in controls when tests were repeated 1 mo later (p>=0.38). Con…”

**pmid-28233459**

- 2: “…tent after exercise in adults with type 2 diabetes mellitus (T2DM…”

**pmid-39149614**

- 4941: “…statins with peak oxygen consumption in 4,941 adults: A cross-sec…”
- 150: “…higher weekly physical activity volume (150 to 300 min/week: 3.2 …”
- 300: “…weekly physical activity volume (150 to 300 min/week: 3.2 [2.7; 3…”
- 301: “…300 min/week: 3.2 [2.7; 3.7] mL/kg/min; 301 to 600 min/week: 4.5 …”
- 600: “…/week: 3.2 [2.7; 3.7] mL/kg/min; 301 to 600 min/week: 4.5 [3.7; 5…”
- 600: “…n/week: 4.5 [3.7; 5.3] mL/kg/min; and > 600 min/week: 6.9 [5.4; 8…”
- 150: “…engaging in regular physical activity (>150 min/week). Future res…”

**pmid-36394519**

- 95: “… similarly in both groups (0.06 ± 0.08; 95% CI, 0.03-0.08 g.min-1…”
- 95: “… CI, 0.03-0.08 g.min-1 and 0.05 ± 0.09; 95% CI, 0.03-0.07 g.min-1…”

**pmid-30747563**

- 95: “…mean difference = 2.8 beats per minute, 95% confidence interval […”
- 95: “…xercise time (mean difference = 82.8 s, 95% confidence interval […”

**pmid-27428007**

- 1: “…rmance, or physical activity adherence. One recent study comparin…”

**pmid-40473295**

- 1: “…l. Participants will be randomised into one of four groups using …”
- 4: “…-exercise conditions, respectively. The four groups will be: (1) …”
- 1: “…respectively. The four groups will be: (1) exercise+placebo, (2) …”
- 2: “… groups will be: (1) exercise+placebo, (2) exercise+atorvastatin …”
- 3: “…(2) exercise+atorvastatin (80 mg/day), (3) atorvastatin (80 mg/da…”
- 4: “…day), (3) atorvastatin (80 mg/day) and (4) placebo. The primary o…”

**pmid-31210648**

- 3: “…rements of strength were similar in all three groups including ra…”

**pmid-42347439**

- 9: “…yslipidemia. This cohort study enrolled nine hundred and eighty-o…”
- 81: “… cohort study enrolled nine hundred and eighty-one older adults w…”
- 1: “… adults with dyslipidemia who underwent one of three intervention…”
- 3: “… with dyslipidemia who underwent one of three interventions: (i) …”

**pmid-23583255**


**pmid-27395348**


**pmid-34590057**


**pmid-25545331**
