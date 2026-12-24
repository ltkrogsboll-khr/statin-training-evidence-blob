# Extraction pilot: summary

216 answers on 12 abstracts, 8163 rows. Written by `compare.py`.

## How much answers differ when one thing changes

Read across: how often two answers find the same numbers and, for the numbers both found, how often they say the same about them. "Any name" counts groups as the same when only their names differ.

| What changes | Pairs | Numbers found by both, of those found by either | Same value | Same field | Same group | Same group, any name | Same time | Same outcome_shared | Same spread | Fields without a number filled in by both, of either | Same design tags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Repeat (same model and prompt) | 108 | 93% | 100% | 93% | 78% | 97% | 93% | 78% | 99% | 77% | 89% |
| Prompt (same model) | 216 | 92% | 100% | 92% | 75% | 97% | 88% | 70% | 99% | 71% | 85% |
| Model (same prompt) | 216 | 90% | 100% | 88% | 63% | 95% | 80% | 53% | 99% | 62% | 80% |

## By model

| Model | Answers | Rows per answer | placed | ambiguous | no_number | not_in_quote | bad_quote | `other` | Tag value not on the list |
|---|---|---|---|---|---|---|---|---|---|
| haiku-5-5 | 72 | 31 | 50% | 1% | 48% | 0% | 1% | 10% | 0 |
| gpt-6-luna | 72 | 39 | 42% | 1% | 53% | 1% | 3% | 13% | 3 |
| opus-5-6 | 72 | 43 | 42% | 0% | 58% | 0% | 0% | 4% | 0 |

`placed`: the number was found at one place in the abstract. `ambiguous`: the quote holds the number more than once, so the row is left out of the comparison. `no_number`: the value is words. `not_in_quote`: the number is not in the quoted words. `bad_quote`: the quoted words are not in the abstract.

## By abstract

| Abstract | Rows per answer (lowest to highest) | Numbers in the text | Extracted by every answer | By some | By none |
|---|---|---|---|---|---|
| Simvastatin impairs exercise training adaptations (pmid-23583255) | 24 to 29 | 14 | 13 | 1 | 0 |
| The effect of 8 weeks of physical training on muscle performance and maximal fat oxidation rates in patients treated with simvastatin and coenzyme Q10 supplementation (pmid-34891216) | 40 to 63 | 35 | 17 | 18 | 0 |
| Statins and Exercise Training Response in Heart Failure Patients: Insights From HF-ACTION (pmid-27395348) | 19 to 49 | 8 | 3 | 5 | 0 |
| The impact of statin therapy and aerobic exercise training on skeletal muscle and whole-body aerobic capacity (pmid-34590057) | 38 to 65 | 52 | 22 | 30 | 0 |
| The effects of combined treatment with beta 1-selective receptor antagonists and lipid-lowering drugs on fat metabolism and measures of fatigue during moderate intensity exercise: a placebo-controlled study in healthy subjects. (pmid-9088584) | 45 to 92 | 79 | 17 | 58 | 4 |
| Statins are related to impaired exercise capacity in males but not females (pmid-28617869) | 24 to 44 | 43 | 7 | 27 | 9 |
| Short-term cessation of statin therapy does not alter aerobic exercise performance in physically active middle-aged adults (pmid-26738560) | 25 to 48 | 27 | 14 | 11 | 2 |
| Vitamin D supplementation improves simvastatin-mediated decline in exercise performance: A randomized double-blind placebo-controlled study (pmid-28233459) | 28 to 46 | 19 | 10 | 9 | 0 |
| Association of statins with peak oxygen consumption in 4,941 adults: A cross-sectional study (pmid-39149614) | 19 to 48 | 30 | 11 | 19 | 0 |
| Effects of Statins on Fat Oxidation Improvements After Aerobic Exercise Training (pmid-36394519) | 32 to 52 | 39 | 18 | 19 | 2 |
| The Effects of Statins on Physical Activity or Physical Fitness Among Adults: A Systematic Review and Meta-Analysis of Randomized Controlled Trials (pmid-30747563) | 16 to 24 | 14 | 4 | 10 | 0 |
| An update on the relationship between statins and physical activity (pmid-27428007) | 12 to 34 | 2 | 0 | 2 | 0 |

"By some" includes numbers used only as a spread or as n.

## Names given to the same outcome

`outcome_shared` for numbers that got more than one name, most common first.

**pmid-23583255**

- citrate synthase activity / skeletal muscle citrate synthase activity / skeletal muscle mitochondrial content (citrate synthase activity) / skeletal muscle mitochondrial content / mitochondrial content (citrate synthase activity) (2 numbers)
- citrate synthase activity / skeletal muscle citrate synthase activity / skeletal muscle mitochondrial content / skeletal muscle mitochondrial content (citrate synthase activity) (1 numbers)
- citrate synthase activity / skeletal muscle citrate synthase activity / skeletal muscle mitochondrial content / skeletal muscle mitochondrial content (citrate synthase activity) / mitochondrial content (citrate synthase activity) (1 numbers)

**pmid-34891216**

- workload at maximal fat oxidation / workload at mfo (7 numbers)
- maximal fat oxidation / mfo / maximal fat oxidation (mfo) / maximal fat oxidation rate (5 numbers)
- (empty) / participants per group (3 numbers)
- maximal fat oxidation / mfo (2 numbers)
- (empty) / training duration / training / physical training duration (1 numbers)
- (empty) / statin dose / simvastatin dose (1 numbers)
- (empty) / coq10 dose / coq10 supplementation dose (1 numbers)
- maximal workload / vo2max / maximal oxygen uptake / v̇o2max / vo2max and maximal workload (1 numbers)

**pmid-27395348**

- (empty) / randomised sample / number randomised (1 numbers)
- (empty) / heart failure population / population (1 numbers)
- aerobic capacity / exercise capacity / 6-min walk distance / quality of life and aerobic capacity change (1 numbers)
- (empty) / quality of life / follow-up duration / peak oxygen consumption / 6-min walk distance / change in quality of life and aerobic capacity (1 numbers)
- (empty) / statin use / statin use at baseline (1 numbers)
- statin use / (empty) / statin use at baseline (1 numbers)
- quality of life / peak oxygen consumption / 6-min walk distance / quality of life and exercise capacity / statin x et interaction / et response interaction / exercise capacity / statin by exercise training interaction / statin type by exercise training interaction / statin type x et interaction / statin by et interaction on quality of life and aerobic capacity / statin type by et interaction on quality of life and aerobic capacity / statin type by training interaction / quality of life; peak oxygen consumption; 6-min walk distance (1 numbers)

**pmid-34590057**

- muscle oxidative capacity / muscle oxidative capacity (kpcr) / muscle oxidative capacity kpcr (15 numbers)
- vo2 peak / vo2peak / peak oxygen uptake (6 numbers)
- (empty) / statin dose / statin / dose (1 numbers)
- (empty) / duration / training / training duration (1 numbers)
- muscle oxidative capacity / muscle oxidative capacity (kpcr) (1 numbers)

**pmid-9088584**

- total fat oxidation / fat oxidation (9 numbers)
- plasma ammonia / plasma ammonia concentration / ammonia (5 numbers)
- (empty) / beta blocker dose / treatment regimen (4 numbers)
- plasma free fatty acids / plasma free fatty acid concentration / plasma ffa / plasma free fatty acid / plasma ffa concentration / ffa concentration / free fatty acids (4 numbers)
- (empty) / lipid-lowering drug dose (2 numbers)
- (empty) / lipid-lowering drug dose / statin dose (2 numbers)
- (empty) / sample size / participants (1 numbers)
- (empty) / exercise training / sessions prescribed / exercise protocol / exercise walks / walking exercise (1 numbers)
- (empty) / exercise training / exercise protocol / session length / exercise walks / walking exercise (1 numbers)
- (empty) / exercise training / training intensity / exercise protocol / exercise walks / walking exercise (1 numbers)
- (empty) / treatment duration / treatment period / treatment period duration / treatment period length (1 numbers)
- plasma free fatty acid concentration / plasma free fatty acids / plasma ffa / plasma free fatty acid / ffa concentration / plasma ffa concentration / free fatty acids (1 numbers)
- plasma free fatty acid concentration / plasma free fatty acids / plasma ffa / plasma free fatty acid / plasma ffa concentration / ffa concentration / free fatty acids (1 numbers)

**pmid-28617869**

- vo2peak / peak oxygen consumption (vo2peak) / oxygen consumption at peak exercise / peak oxygen consumption (5 numbers)
- (empty) / vo2peak (3 numbers)
- vo2@at / vo2 at anaerobic threshold / anaerobic threshold oxygen consumption (vo2@at) / oxygen consumption at anaerobic threshold (3 numbers)
- vo2@at / vo2 at anaerobic threshold / oxygen consumption at anaerobic threshold / anaerobic threshold oxygen consumption (vo2@at) (2 numbers)
- (empty) / number of cohorts (1 numbers)
- (empty) / participants (1 numbers)
- vo2peak / peak oxygen consumption (vo2peak) / oxygen consumption at peak exercise (1 numbers)
- vo2 at anaerobic threshold / vo2@at / anaerobic threshold oxygen consumption (vo2@at) / oxygen consumption at anaerobic threshold (1 numbers)

**pmid-26738560**

- vo2peak / peak oxygen consumption (3 numbers)
- (empty) / n / sample size (2 numbers)
- aerobic exercise performance / time to exhaustion / vo2peak / peak oxygen consumption (2 numbers)
- (empty) / statin duration / statin_duration (1 numbers)
- (empty) / test interval / testing interval / peak oxygen consumption / time to exhaustion (1 numbers)
- (empty) / statin cessation (1 numbers)
- (empty) / duration / control period (1 numbers)
- aerobic exercise participation / exercise participation / participation in aerobic exercise (1 numbers)
- time to exhaustion / vo2peak / vo2peak and time to exhaustion / peak oxygen consumption / vo2peak; time to exhaustion / aerobic exercise performance (1 numbers)

**pmid-28233459**

- cardiorespiratory fitness / peak oxygen consumption / cardiorespiratory fitness (peak vo2) / vo2peak (6 numbers)
- skeletal muscle mitochondrial content / citrate synthase activity / mitochondrial content / skeletal muscle mitochondrial content (citrate synthase) / muscle mitochondrial content (3 numbers)
- age / (empty) (1 numbers)

**pmid-39149614**

- vo2 peak / vo2peak / peak oxygen consumption / peak oxygen consumption (vo2 peak) / vo2 peak reduction attenuation (4 numbers)
- vo2 peak / vo2peak / peak oxygen consumption / peak oxygen consumption (vo2 peak) (2 numbers)
- (empty) / population / study population (1 numbers)
- (empty) / tests screened / cardiopulmonary exercise tests (1 numbers)
- (empty) / sample size / participants included (1 numbers)
- sex: male / sex (1 numbers)
- sex: female / sex (1 numbers)
- vo2 peak / vo2 peak reduction mitigation / physical activity / vo2peak (1 numbers)

**pmid-36394519**

- workload at fomax / workload at maximal fat oxidation / fomax workload / workload at fat oxidation max (7 numbers)
- fomax / maximal fat oxidation / fat oxidation max / maximal fat oxidation rate (6 numbers)
- (empty) / participants completing training (3 numbers)
- vo2max / v˙o2max / maximal oxygen consumption (3 numbers)
- fomax / fat oxidation max (2 numbers)
- vo2max / maximal fat oxidation / fat oxidation across workloads / (empty) / assessment conditions (1 numbers)
- vo2-workload slope / v˙o2-workload slope / oxygen consumption-workload slope (1 numbers)

**pmid-30747563**

- maximal exercise time / exercise time (2 numbers)
- (empty) / randomized controlled trials / studies / included studies (1 numbers)
- (empty) / participants / participants total / total participants (1 numbers)
- (empty) / meta-analysis / randomized controlled trials / trials contributing data for meta-analysis / studies / studies contributing to meta-analysis (1 numbers)
- maximal heart rate / maximal heart rate during exercise test (1 numbers)

**pmid-27428007**

- (empty) / review search window / publication window of reviewed studies (1 numbers)

## Numbers nobody extracted

**pmid-9088584**

- 1: “…effects of combined treatment with beta 1-selective receptor anta…”
- 1: “…rmined maximal oxygen uptake (VO2 max), one following each 3 day …”
- 90: “…son with placebo, P = 0.0001. Following 90 min of exercise FFA le…”
- 1: “…ealthy volunteers, combinations of beta 1-selective blockers and …”

**pmid-28617869**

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

**pmid-36394519**

- 95: “… similarly in both groups (0.06 ± 0.08; 95% CI, 0.03-0.08 g.min-1…”
- 95: “… CI, 0.03-0.08 g.min-1 and 0.05 ± 0.09; 95% CI, 0.03-0.07 g.min-1…”

**pmid-23583255**


**pmid-34891216**


**pmid-27395348**


**pmid-34590057**


**pmid-28233459**


**pmid-39149614**


**pmid-30747563**


**pmid-27428007**
