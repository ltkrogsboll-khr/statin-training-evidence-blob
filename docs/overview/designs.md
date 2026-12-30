# What each study's design has

Drawn by `python pipeline/update.py`. Don't edit by hand.

![What each study's design has](designs.svg)

36 papers: 34 of the 91 included, 2 listed separately. Another 57 included papers have only the [short extraction](../../pipeline/04_extract/methods.md#short-extraction-for-the-other-indirect-studies) and are not shown here. This rests on the abstracts. The values from the full texts of 3 papers are kept apart and not used here yet.

- **Marks:** ● yes, ◐ some groups, ○ no, ? not stated. The marks are not added up: this is a description, not a rating.
- **One comparison per paper,** the one that bears most directly on the claim: training first, then a group without statin, then how the statin was assigned. The others are in [the comparisons](comparisons.md).
- **Fitness reported with and without statin:** whether the paper gives fitness for both sides of that comparison, or the difference between them. "No" can mean that it gives only one side, all groups together, only people on a statin, or an outcome that may not be fitness ([`unsure`](../../config/outcome_names.csv)).
- **People:** the paper's total or, if it gives none, the sum over the groups in its statin comparisons.

| Paper | Comparison | Design | Statin randomised | Group without statin | All groups trained | Blinded | Fitness reported with and without statin | People |
|---|---|---|---|---|---|---|---|---|
| [Mikus 2013](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-23583255/) | exercise plus statins vs exercise only | randomised, parallel | ● | ● | ● | ? | in numbers | 37 |
| [Jiang 2014](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-25151031/) | STAT+EX vs EX | randomised, parallel | ● | ● | ● | ? | no | 50 |
| [Singla 2017](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-28233459/) | simvastatin vs vitamin D | randomised, parallel | ● | ● | ● | ● | in numbers | 28 |
| [Zanetti 2020](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-31834252/) | STAET vs PLET | randomised, parallel | ● | ● | ● | ● | no | 83 |
| [Zanetti 2020](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-33124791/) | STAET vs PLET | randomised, parallel | ● | ● | ● | ● | no | 83 |
| [Kuhlman 2022](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-34891216/) | S + Q vs Pl + Pl | randomised, parallel | ● | ● | ● | ● | no | 26 |
| [Wittke 1999](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-10368879/) ([values corrected](corrections.md)) | pretreatment group vs control group | cohort | ○ | ● | ● | ? | no | 18 |
| [König 2005](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-16385847/) | LLD vs no LLD | cross-sectional | ○ | ● | ● | ? | no | 436 |
| [Morales-Palomo 2020](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-31875915/) | statin group vs control group | cohort | ○ | ● | ● | ? | in numbers | 106 |
| [Costa 2021](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-34495217/) ([values corrected](corrections.md)) | WR simvastatin users vs WR non-users | cohort | ○ | ● | ● | ? | no | 69 |
| [Slade 2021](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-34590057/) | EX statin vs EX no statin | cohort | ○ | ● | ● | ? | no | ? |
| [Allard 2021](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-34794683/) | symptomatic statin users vs control | cohort | ○ | ● | ● | ? | in words or p-value | 52 |
| [Alvarez-Jimenez 2023](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-36394519/) | statin group vs control group | cohort | ○ | ● | ● | ? | in numbers | 106 |
| [Shin 2006](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-17106138/) ([values corrected](corrections.md)) | COM vs CRT | not stated | ? | ● | ● | ? | no | 39 |
| [Baptista 2018](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-30137683/) | ST+EX vs EX | not stated | ? | ● | ● | ? | no | 981 |
| [Baptista 2026](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-42347439/) | STMEX vs MEX | cohort | ○ | ● | ● | ? | in numbers | 981 |
| [Allemann 2005](../../references/pmid-16079640.yaml) | pravastatin vs exercise training | randomised, parallel | ● | ● | ◐ | ? | in words or p-value | 28 |
| [Kelly 2016](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-27395348/) | statin vs no statin | cohort | ○ | ● | ◐ | ? | in words or p-value | 2,331 |
| [Saillant 2021](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-33600874/) | statin users vs non-users | cohort | ○ | ● | ◐ | ? | no | 144 |
| [Guazzi 2007](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-17537152/) | atorvastatin vs placebo | randomised, cross-over | ● | ● | ○ | ● | no | 18 |
| [Chung 2008](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-17554242/) | atorvastatin vs placebo | randomised, parallel | ● | ● | ○ | ● | in words or p-value | 28 |
| [Ye 2014](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-24998653/) ([values corrected](corrections.md)) | atorvastatin vs placebo | randomised, parallel | ● | ● | ○ | ● | in words or p-value | 60 |
| [Taylor 2015](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-25545331/) | simvastatin (confirmation phase) vs placebo (confirmation phase) | randomised, cross-over | ● | ● | ○ | ● | no | 120 |
| [West 2011](../../references/pmid-21867844.yaml) | simvastatin 40 mg vs ezetimibe 10 mg | cohort | ○ | ○ | ○ | ? | no | 68 |
| [Ballard 2016](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-26738560/) ([sorting corrected](../../data/02_sort/summary.md#corrections)) | statin users vs controls | cohort | ○ | ● | ○ | ? | in numbers | 35 |
| [Bahls 2017](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-28617869/) | statin males vs no statin males | cross-sectional | ○ | ● | ○ | ? | in numbers | 3,500 |
| [Allard 2018](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-29040646/) | symptomatic statin users vs control | cross-sectional | ○ | ● | ○ | ? | in words or p-value | 30 |
| [Morville 2019](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-31210648/) | M vs C | cross-sectional | ○ | ● | ○ | ? | in numbers | 82 |
| [Novaes 2024](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-39149614/) | statin vs no statin | cross-sectional | ○ | ● | ○ | ? | in numbers | 4,941 |
| [Traustadóttir 2008](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-19424852/) | simvastatin | one group, before–after | ○ | ○ | ○ | ? | in words or p-value | ? |
| [Asping 2017](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-28246888/) | simvastatin | one group, before–after | ○ | ○ | ○ | ? | in words or p-value | 20 |
| [Ryan 2024](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-38385748/) | atorvastatin | one group, before–after | ○ | ○ | ○ | ? | no | 8 |
| [Nugent 1993](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-12959299/) | simvastatin vs placebo | not stated | ? | ● | ○ | ? | no | 19 |
| [Phillips 2004](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-15488882/) | controls | not stated | ? | ○ | ○ | ? | no | 16 |
| [Parker 2013](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-23183941/) | atorvastatin vs placebo | not stated | ? | ● | ○ | ● | no | 420 |
| [Liu 2020](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/studies/pmid-32571108/) | atorvastatin vs rosuvastatin | cohort | ○ | ○ | ? | ? | no | 549 |
