# Screening summary

[![What the latest run changed](../../docs/runs/2026-12-26.svg)](../../docs/runs/2026-12-26.md)

The latest run; [its page](../../docs/runs/2026-12-26.md) links to every study in the figure. The rest covers all references screened with the current settings.

221 references, 1326 answers (0 unusable). In 128 answers at least one quote is not in the text word for word.

## Where the studies are

Decided by code from the answers ([the rules](../../RULES.md)), after [corrections](#corrections).

| Tier | References | The models differ on at least one question |
|---|---|---|
| Direct | 11 | 4 |
| Provisionally direct | 7 | 6 |
| Indirect | 73 | 32 |
| Listed separately | 5 | 3 |
| No own data | 42 | 23 |
| Unresolved | 5 | 4 |
| Out of scope | 78 | 36 |

## Corrections

3 references have an answer that someone corrected ([how to](../../pipeline/03_screen_tiab/README.md#corrections)). The models' own answers are not changed, and the agreement below is about those.

- [Statins and dietary and serum cholesterol are associated with increased lean mass following resistance training](https://pubmed.ncbi.nlm.nih.gov/17921432/): out of scope
  - Population (training): none (the models: all). The programme was resistance training only. Strength training alone doesn't count as aerobic training. (abstract, methods; Claude Opus 5.6, agreed by Lasse Krogsbøll, 2026-12-27)
  - Each model on population (training): haiku-5-5: none (2), all (1); gpt-6-luna: all (2), none (1)
- [Short-term cessation of statin therapy does not alter aerobic exercise performance in physically active middle-aged adults](https://pubmed.ncbi.nlm.nih.gov/26738560/): indirect
  - Population (training): none (the models: all). The participants already exercised regularly; the study gave them no training programme. People's usual activity doesn't count as training. (abstract, objectives and methods; Claude Opus 5.6, agreed by Lasse Krogsbøll, 2026-12-27)
  - Each model on population (training): haiku-5-5: all (2), none (1); gpt-6-luna: none (2), all (1)
- [Effect of Antihypertensive and Statin Medication Use on Muscle Performance in Community-Dwelling Older Adults Performing Strength Training](https://pubmed.ncbi.nlm.nih.gov/33543410/): indirect
  - Population (training): none (the models: all). The two training programmes were strength training and strength endurance training. Strength training alone doesn't count as aerobic training. (abstract, intervention; Claude Opus 5.6, agreed by Lasse Krogsbøll, 2026-12-27)
  - Each model on population (training): haiku-5-5: all (2), none (1); gpt-6-luna: none (3)

## How often the answers agree

Agreement, not accuracy: both models can be wrong in the same way.

| Question | The two models agree | Two prompts of the same model agree |
|---|---|---|
| Has the exposure | 98% | 97% |
| Own data | 99% | 99% |
| Population | 97% | 92% |
| Population (training) | 85% | 88% |
| Comparator | 87% | 85% |
| Outcome | 91% | 88% |
| Differ in more than the exposure | 76% | 78% |

## Where the models differ (108)

The number of each model's answers is in brackets.

- [Effect of fluvastatin in combination with moderate endurance training on parameters of lipid metabolism](https://pubmed.ncbi.nlm.nih.gov/10368879/): direct
  - Outcome: haiku-5-5: blood lipids (3); gpt-6-luna: blood lipids (3), cardiorespiratory fitness (3)
- [Vitamin D supplementation improves simvastatin-mediated decline in exercise performance: A randomized double-blind placebo-controlled study](https://pubmed.ncbi.nlm.nih.gov/28233459/): direct
  - Differ in more than the exposure: haiku-5-5: no (3); gpt-6-luna: yes (2), no (1)
- [Effects of Exercise Training and Statin Use in People Living with Human Immunodeficiency Virus with Dyslipidemia](https://pubmed.ncbi.nlm.nih.gov/31834252/): direct
  - Population (training): haiku-5-5: all (3); gpt-6-luna: unclear (2), all (1)
- [The effect of 8 weeks of physical training on muscle performance and maximal fat oxidation rates in patients treated with simvastatin and coenzyme Q10 supplementation](https://pubmed.ncbi.nlm.nih.gov/34891216/): direct
  - Population (training): haiku-5-5: all (3); gpt-6-luna: unclear (2), all (1)
- [Association between LDL-cholesterol, statin therapy, physical activity and inflammatory markers in patients with stable coronary heart disease](https://pubmed.ncbi.nlm.nih.gov/16385847/): provisionally direct
  - Population (training): haiku-5-5: all (2), unclear (1); gpt-6-luna: unclear (3)
- [Effect of cardiac rehabilitation and statin treatment on anti-HSP antibody titers in patients with coronary artery disease after percutaneous coronary intervention](https://pubmed.ncbi.nlm.nih.gov/17106138/): provisionally direct
  - Population (training): haiku-5-5: all (2), some (1); gpt-6-luna: unclear (2), none (1)
- [Statin combined with exercise training is more effective to improve functional status in dyslipidemic older adults](https://pubmed.ncbi.nlm.nih.gov/30137683/): provisionally direct
  - Population (training): haiku-5-5: all (3); gpt-6-luna: unclear (2), all (1)
  - Differ in more than the exposure: haiku-5-5: no (2), unclear (1); gpt-6-luna: yes (2), no (1)
- [Effects of exercise training and statin on hemodynamic, biochemical, inflammatory and immune profile of people living with HIV: a randomized, double-blind, placebo-controlled trial](https://pubmed.ncbi.nlm.nih.gov/33124791/): provisionally direct
  - Population (training): haiku-5-5: all (3); gpt-6-luna: none (2), unclear (1)
- [Statin use moderates the beneficial effects of aerobic exercise on older adults' performances on the Stroop test: A subanalysis](https://pubmed.ncbi.nlm.nih.gov/33600874/): provisionally direct
  - Population (training): haiku-5-5: some (2), all (1); gpt-6-luna: all (3)
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Statin Use Improves Cardiometabolic Protection Promoted By Physical Training in an Aquatic Environment: A Randomized Clinical Trial](https://pubmed.ncbi.nlm.nih.gov/34495217/): provisionally direct
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: no (3)
- [Simvastatin acts synergistically with ACE inhibitors or amlodipine to decrease oxygen consumption in rat hearts](https://pubmed.ncbi.nlm.nih.gov/10942168/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Simvastatin upregulates coronary vascular endothelial nitric oxide production in conscious dogs](https://pubmed.ncbi.nlm.nih.gov/11087217/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Statin therapy depresses total body fat oxidation in the absence of genetic limitations to fat oxidation](https://pubmed.ncbi.nlm.nih.gov/17410478/): indirect
  - Comparator: haiku-5-5: no statin comparison (2), unclear (1); gpt-6-luna: unclear (3)
- [Effects of pravastatin on functional capacity in patients with chronic obstructive pulmonary disease and pulmonary hypertension](https://pubmed.ncbi.nlm.nih.gov/18831711/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [The influence of atorvastatin on parameters of inflammation and function of the left ventricle in patients with dilated cardiomyopathy](https://pubmed.ncbi.nlm.nih.gov/19946241/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: no (3)
- [The use of statins potentiates the insulin-sensitizing effect of exercise training in obese males with and without Type 2 diabetes](https://pubmed.ncbi.nlm.nih.gov/20465545/): indirect
  - Population (training): haiku-5-5: all (3); gpt-6-luna: unclear (2), all (1)
  - Outcome: haiku-5-5: blood lipids (3), energy metabolism (skeletal muscle) (3), energy metabolism (whole body) (3), glucose or insulin (3); gpt-6-luna: blood lipids (3), energy metabolism (unclear) (3), energy metabolism (whole body) (3), glucose or insulin (3), exercise capacity (1), other (1)
- [Coenzyme Q10 reverses mitochondrial dysfunction in atorvastatin-treated mice and increases exercise endurance](https://pubmed.ncbi.nlm.nih.gov/22653988/): indirect
  - Comparator: haiku-5-5: no statin (2), another statin or dose (1); gpt-6-luna: another statin or dose (2), no statin (1)
- [Mitochondria of trained skeletal muscle are protected from deleterious effects of statins](https://pubmed.ncbi.nlm.nih.gov/22907227/): indirect
  - Population: haiku-5-5: skeletal muscle cells (3); gpt-6-luna: unclear (2), skeletal muscle cells (1)
- [Interactive effects of fitness and statin treatment on mortality risk in veterans with dyslipidaemia: a cohort study](https://pubmed.ncbi.nlm.nih.gov/23199849/): indirect
  - Outcome: haiku-5-5: disease events or death (3), exercise capacity (2); gpt-6-luna: disease events or death (3)
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (2), unclear (1)
- [Statin therapy, fitness, and mortality risk in middle-aged hypertensive male veterans](https://pubmed.ncbi.nlm.nih.gov/24436326/): indirect
  - Outcome: haiku-5-5: disease events or death (3), exercise capacity (3); gpt-6-luna: disease events or death (3)
- [Simvastatin induces mitochondrial dysfunction and increased atrogin-1 expression in H9c2 cardiomyocytes and mice in vivo](https://pubmed.ncbi.nlm.nih.gov/25300705/): indirect
  - Comparator: haiku-5-5: no statin (2), unclear (1); gpt-6-luna: unclear (2), no statin comparison (1)
- [Effects of intensive versus mild lipid lowering by statins in patients with ischemic congestive heart failure: Korean Pitavastatin Heart Failure (SAPHIRE) study](https://pubmed.ncbi.nlm.nih.gov/25378974/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Short-term cessation of statin therapy does not alter aerobic exercise performance in physically active middle-aged adults](https://pubmed.ncbi.nlm.nih.gov/26738560/): indirect
  - Population (training): haiku-5-5: all (2), none (1); gpt-6-luna: none (2), all (1)
- [A Peculiar Formula of Essential Amino Acids Prevents Rosuvastatin Myopathy in Mice](https://pubmed.ncbi.nlm.nih.gov/27245589/): indirect
  - Comparator: haiku-5-5: no statin (2), no statin comparison (1); gpt-6-luna: no statin comparison (3)
  - Differ in more than the exposure: haiku-5-5: no (2), yes (1); gpt-6-luna: yes (3)
- [Simvastatin prevents and reverses chronic pulmonary hypertension in newborn rats via pleiotropic inhibition of RhoA signaling](https://pubmed.ncbi.nlm.nih.gov/27694473/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Simvastatin pre-treatment improves survival and mitochondrial function in a 3-day fluid-resuscitated rat model of sepsis](https://pubmed.ncbi.nlm.nih.gov/28202686/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [A Pilot Study: The Beneficial Effects of Combined Statin-exercise Therapy on Cognitive Function in Patients with Coronary Artery Disease and Mild Cognitive Decline](https://pubmed.ncbi.nlm.nih.gov/28321063/): indirect
  - Comparator: haiku-5-5: before and after (2), no statin (1); gpt-6-luna: no statin (3)
- [Relation of Exercise Capacity to Risk of Development of Diabetes in Patients on Statin Therapy (the Henry Ford Exercise Testing Project)](https://pubmed.ncbi.nlm.nih.gov/28716336/): indirect
  - Outcome: haiku-5-5: exercise capacity (3), glucose or insulin (3); gpt-6-luna: glucose or insulin (3)
- [Statins Affect Skeletal Muscle Performance: Evidence for Disturbances in Energy Metabolism](https://pubmed.ncbi.nlm.nih.gov/29040646/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Comparison and analysis of statins drug use in the treatment of diastolic dysfunction in patients](https://pubmed.ncbi.nlm.nih.gov/30203770/): indirect
  - Comparator: haiku-5-5: no statin (3); gpt-6-luna: before and after (3)
- [Effect of doxycycline and atorvastatin on improving exercise tolerance in patients with angina pectoris](https://pubmed.ncbi.nlm.nih.gov/30203771/): indirect
  - Differ in more than the exposure: haiku-5-5: no (2), yes (1); gpt-6-luna: yes (3)
- [Regulation of lactate production through p53/β-enolase axis contributes to statin-associated muscle symptoms](https://pubmed.ncbi.nlm.nih.gov/31201144/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [PGC-1α plays a pivotal role in simvastatin-induced exercise impairment in mice](https://pubmed.ncbi.nlm.nih.gov/31605661/): indirect
  - Comparator: haiku-5-5: no statin (2), unclear (1); gpt-6-luna: no statin comparison (2), no statin (1)
  - Differ in more than the exposure: haiku-5-5: no (3); gpt-6-luna: yes (2), no (1)
- [The effects of atorvastatin and rosuvastatin on exercise tolerance in patients with coronary heart disease](https://pubmed.ncbi.nlm.nih.gov/32571108/): indirect
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: no (2), unclear (1)
- [Simvastatin profoundly impairs energy metabolism in primary human muscle cells](https://pubmed.ncbi.nlm.nih.gov/33295884/): indirect
  - Comparator: haiku-5-5: no statin (2), another statin or dose (1); gpt-6-luna: unclear (2), another statin or dose (1)
- [Effect of Antihypertensive and Statin Medication Use on Muscle Performance in Community-Dwelling Older Adults Performing Strength Training](https://pubmed.ncbi.nlm.nih.gov/33543410/): indirect
  - Population (training): haiku-5-5: all (2), none (1); gpt-6-luna: none (3)
- [Excessive expression of miR-1a by statin causes skeletal injury through targeting mitogen-activated protein kinase kinase kinase 1](https://pubmed.ncbi.nlm.nih.gov/33864447/): indirect
  - Comparator: haiku-5-5: unclear (2), another statin or dose (1); gpt-6-luna: no statin (3)
  - Differ in more than the exposure: haiku-5-5: no (3); gpt-6-luna: no (1), unclear (1), yes (1)
- [C2C12 myoblasts are more sensitive to the toxic effects of simvastatin than myotubes and show impaired proliferation and myotube formation](https://pubmed.ncbi.nlm.nih.gov/34111424/): indirect
  - Outcome: haiku-5-5: inflammation or oxidative stress (3), other (3), energy metabolism (other) (2), glucose or insulin (2), energy metabolism (skeletal muscle) (1); gpt-6-luna: energy metabolism (skeletal muscle) (3), inflammation or oxidative stress (3), other (3)
- [Coenzyme Q nanodisks counteract the effect of statins on C2C12 myotubes](https://pubmed.ncbi.nlm.nih.gov/34256063/): indirect
  - Comparator: haiku-5-5: no statin comparison (3); gpt-6-luna: another statin or dose (2), no statin comparison (1)
  - Outcome: haiku-5-5: other (3), energy metabolism (other) (2), energy metabolism (skeletal muscle) (1); gpt-6-luna: energy metabolism (skeletal muscle) (3), other (3)
  - Differ in more than the exposure: haiku-5-5: yes (3); gpt-6-luna: no (2), yes (1)
- [Chronic Statin Treatment Does Not Impair Exercise Lipolysis or Fat Oxidation in Exercise-Trained Individuals With Obesity and Dyslipidemia](https://pubmed.ncbi.nlm.nih.gov/36809770/): indirect
  - Comparator: haiku-5-5: no statin (3); gpt-6-luna: before and after (2), no statin (1)
- [Association of statins with peak oxygen consumption in 4,941 adults: A cross-sectional study](https://pubmed.ncbi.nlm.nih.gov/39149614/): indirect
  - Comparator: haiku-5-5: no statin (1), no statin comparison (1), unclear (1); gpt-6-luna: no statin comparison (3)
- [One-Year Gaps in Comprehensive Secondary Prevention After Acute Myocardial Infarction: Statin Persistence, LDL-C Target Achievement, Rehabilitation, and Lifestyle Adherence](https://pubmed.ncbi.nlm.nih.gov/42512884/): indirect
  - Population (training): haiku-5-5: none (2), unclear (1); gpt-6-luna: unclear (3)
  - Outcome: haiku-5-5: blood lipids (3), disease events or death (3), heart function or structure (2), training adherence (2), inflammation or oxidative stress (1), other (1); gpt-6-luna: blood lipids (3), disease events or death (3), other (3), daily physical activity (2), heart function or structure (1), inflammation or oxidative stress (1)
- [Low-density lipoprotein lowering does not improve calf muscle perfusion, energetics, or exercise performance in peripheral arterial disease](https://pubmed.ncbi.nlm.nih.gov/21867844/): listed separately
  - Comparator: haiku-5-5: no statin (2), another statin or dose (1); gpt-6-luna: unclear (2), no statin comparison (1)
- [Combination treatment of rosuvastatin or atorvastatin, with regular exercise improves arterial wall stiffness in patients with coronary artery disease](https://pubmed.ncbi.nlm.nih.gov/22829944/): listed separately
  - Population (training): haiku-5-5: all (2), unclear (1); gpt-6-luna: unclear (3)
- [Clinical effect of simvastatin combined with exercise training in the treatment of stationary chronic obstructive pulmonary disease complicated with metabolic syndrome](https://pubmed.ncbi.nlm.nih.gov/32173640/): listed separately
  - Population (training): haiku-5-5: some (3); gpt-6-luna: unclear (3)
- [Statin therapy enhance benefit of exercise training in patients with claudication intermittens](https://pubmed.ncbi.nlm.nih.gov/18667466/) (title only): no own data
  - Population (training): haiku-5-5: all (3); gpt-6-luna: unclear (3)
  - Comparator: haiku-5-5: no statin (2), unclear (1); gpt-6-luna: unclear (3)
  - Own data: haiku-5-5: own data (2), unclear (1); gpt-6-luna: unclear (3)
- [Statins in COPD: a systematic review](https://pubmed.ncbi.nlm.nih.gov/19376844/): no own data
  - Population: haiku-5-5: unclear (3); gpt-6-luna: people (2), unclear (1)
  - Outcome: haiku-5-5: unclear (3); gpt-6-luna: disease events or death (2), exercise capacity (2), other (2), unclear (1)
- [Associations between statins and COPD: a systematic review](https://pubmed.ncbi.nlm.nih.gov/19594891/): no own data
  - Population (training): haiku-5-5: none (2), unclear (1); gpt-6-luna: unclear (2), none (1)
- [The effects of statins on skeletal muscle strength and exercise performance](https://pubmed.ncbi.nlm.nih.gov/20581676/): no own data
  - Outcome: haiku-5-5: unclear (2), energy metabolism (whole body during exercise) (1), exercise capacity (1), muscle strength or function (1); gpt-6-luna: exercise capacity (2), muscle strength or function (2), energy metabolism (unclear) (1), energy metabolism (whole body during exercise) (1), unclear (1)
- [A randomized clinical trial to assess the effect of statins on skeletal muscle function and performance: rationale and study design](https://pubmed.ncbi.nlm.nih.gov/20626664/): no own data
  - Outcome: haiku-5-5: exercise capacity (2), muscle strength or function (2), muscle symptoms or damage (1), unclear (1); gpt-6-luna: cardiorespiratory fitness (2), muscle strength or function (2), muscle symptoms or damage (2), unclear (1)
- [Statins and dilated cardiomyopathy: do we have enough data?](https://pubmed.ncbi.nlm.nih.gov/21210757/): no own data
  - Has the exposure: haiku-5-5: unclear (2), yes (1); gpt-6-luna: yes (3)
- [Do statins cause diabetes?](https://pubmed.ncbi.nlm.nih.gov/23456437/): no own data
  - Outcome: haiku-5-5: glucose or insulin (2), disease events or death (1), unclear (1); gpt-6-luna: glucose or insulin (2), exercise capacity (1), other (1), unclear (1)
- [Statins, exercise, and exercise training](https://pubmed.ncbi.nlm.nih.gov/23583256/) (title only): no own data
  - Has the exposure: haiku-5-5: unclear (2), yes (1); gpt-6-luna: yes (3)
- [The role of mitochondria in statin-induced myopathy](https://pubmed.ncbi.nlm.nih.gov/25991405/): no own data
  - Population: haiku-5-5: unclear (3); gpt-6-luna: people (2), unclear (1)
  - Outcome: haiku-5-5: unclear (2), blood lipids (1), cardiorespiratory fitness (1), energy metabolism (skeletal muscle) (1), muscle symptoms or damage (1), other (1); gpt-6-luna: cardiorespiratory fitness (2), energy metabolism (skeletal muscle) (2), other (2), muscle symptoms or damage (1), unclear (1)
- [Treatment of dyslipidemia with statins and physical exercises: recent findings of skeletal muscle responses](https://pubmed.ncbi.nlm.nih.gov/25993596/): no own data
  - Outcome: haiku-5-5: muscle strength or function (2), muscle symptoms or damage (2), unclear (1); gpt-6-luna: energy metabolism (skeletal muscle) (2), muscle strength or function (2), muscle symptoms or damage (2), unclear (1)
- [The Interaction Between Statins and Exercise: Mechanisms and Strategies to Counter the Musculoskeletal Side Effects of This Combination Therapy](https://pubmed.ncbi.nlm.nih.gov/26730228/): no own data
  - Outcome: haiku-5-5: unclear (3); gpt-6-luna: muscle strength or function (2), muscle symptoms or damage (2), other (2), symptoms or quality of life (2), disease events or death (1), unclear (1)
- [Efficacy and Safety of Statins for Pulmonary Hypertension: A Meta-Analysis of Randomised Controlled Trials](https://pubmed.ncbi.nlm.nih.gov/27769753/): no own data
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: no (2), unclear (1)
- [Efficacy and safety of statins and exercise combination therapy compared to statin monotherapy in patients with dyslipidaemia: A systematic review and meta-analysis](https://pubmed.ncbi.nlm.nih.gov/28436720/): no own data
  - Population (training): haiku-5-5: some (2), unclear (1); gpt-6-luna: unclear (3)
- [Effect of Statins on COPD: A Meta-Analysis of Randomized Controlled Trials](https://pubmed.ncbi.nlm.nih.gov/28847550/): no own data
  - Population (training): haiku-5-5: unclear (2), none (1); gpt-6-luna: none (2), unclear (1)
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (2), unclear (1)
- [The Effects of Statins on Physical Activity or Physical Fitness Among Adults: A Systematic Review and Meta-Analysis of Randomized Controlled Trials](https://pubmed.ncbi.nlm.nih.gov/30747563/): no own data
  - Population (training): haiku-5-5: none (2), unclear (1); gpt-6-luna: unclear (2), none (1)
  - Outcome: haiku-5-5: daily physical activity (2), exercise capacity (2), heart function or structure (1), other (1), unclear (1); gpt-6-luna: cardiorespiratory fitness (2), daily physical activity (2), exercise capacity (2), heart function or structure (1), other (1), unclear (1)
- [Letter to the Editor: "Exercise Training Adaptations in Metabolic Syndrome Individuals on Chronic Statin Treatment"](https://pubmed.ncbi.nlm.nih.gov/32598469/) (title only): no own data
  - Population: haiku-5-5: people (3); gpt-6-luna: unclear (2), people (1)
- [Effectiveness of statins vs. exercise on reducing postprandial hypertriglyceridemia in dyslipidemic population: A systematic review and network meta-analysis](https://pubmed.ncbi.nlm.nih.gov/34298253/): no own data
  - Population (training): haiku-5-5: unclear (2), none (1); gpt-6-luna: none (2), unclear (1)
  - Comparator: haiku-5-5: unclear (2), no statin (1); gpt-6-luna: no statin (2), unclear (1)
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: yes (2), unclear (1)
- [Statin Associated With Physical Training: A Perfect Combination](https://pubmed.ncbi.nlm.nih.gov/34495218/) (title only): no own data
  - Has the exposure: haiku-5-5: unclear (2), yes (1); gpt-6-luna: yes (3)
- [Do Statins Blunt the Beneficial Effect of Aerobic Exercise on Metabolic Flexibility?](https://pubmed.ncbi.nlm.nih.gov/36715653/) (title only): no own data
  - Has the exposure: haiku-5-5: unclear (2), yes (1); gpt-6-luna: yes (3)
- [The Role of Exercise in Statin-Associated Muscle Symptoms Outcomes: A Systematic Review and Meta-Analysis of Randomized Controlled Trials](https://pubmed.ncbi.nlm.nih.gov/38384718/): no own data
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (2), unclear (1)
- [Investigating the combined effects of statins and exercise on skeletal muscle mitochondrial content and function, cardiorespiratory fitness and quality of life in individuals with dyslipidaemia: protocol for a randomised placebo-controlled trial](https://pubmed.ncbi.nlm.nih.gov/40473295/): no own data
  - Population (training): haiku-5-5: all (2), unclear (1); gpt-6-luna: unclear (3)
- [Efficacy of sildenafil combined with statins in treating pulmonary hypertension secondary to chronic obstructive pulmonary disease](https://pubmed.ncbi.nlm.nih.gov/40716122/): no own data
  - Comparator: haiku-5-5: no statin (2), unclear (1); gpt-6-luna: unclear (3)
- [Comparative effectiveness of statins and exercise in high-risk individuals: systematic review and network meta-analysis](https://pubmed.ncbi.nlm.nih.gov/40718380/): no own data
  - Population (training): haiku-5-5: none (2), unclear (1); gpt-6-luna: none (1), some (1), unclear (1)
- [Do statins reduce the risk for diabetes by improving exercise capacity?](https://pubmed.ncbi.nlm.nih.gov/11705835/) (title only): unresolved
  - Outcome: haiku-5-5: exercise capacity (2), glucose or insulin (1), unclear (1); gpt-6-luna: unclear (3)
- [Statin therapy does not attenuate exercise training response in cardiac rehabilitation](https://pubmed.ncbi.nlm.nih.gov/24657681/) (title only): unresolved
  - Population (training): haiku-5-5: all (2), unclear (1); gpt-6-luna: unclear (3)
  - Comparator: haiku-5-5: no statin (3); gpt-6-luna: unclear (2), no statin (1)
  - Outcome: haiku-5-5: other (2), cardiorespiratory fitness (1); gpt-6-luna: unclear (3)
- [Impact of statin use on cardiorespiratory fitness in multi-racial men and women: The Henry Ford Exercise Testing (FIT) Project](https://pubmed.ncbi.nlm.nih.gov/26126054/) (title only): unresolved
  - Population (training): haiku-5-5: none (3); gpt-6-luna: unclear (3)
  - Comparator: haiku-5-5: no statin (2), unclear (1); gpt-6-luna: unclear (3)
  - Own data: haiku-5-5: own data (3); gpt-6-luna: unclear (3)
- [The Effect of Exercise Training on Muscle Coenzyme Q10 in Symptomatic and Asymptomatic Statin Users](https://pubmed.ncbi.nlm.nih.gov/38205350/) (title only): unresolved
  - Population (training): haiku-5-5: all (3); gpt-6-luna: unclear (3)
  - Own data: haiku-5-5: own data (2), unclear (1); gpt-6-luna: unclear (3)
- [Aggressive lipid-lowering therapy compared with angioplasty in stable coronary artery disease. Atorvastatin versus Revascularization Treatment Investigators](https://pubmed.ncbi.nlm.nih.gov/10395630/): out of scope
  - Comparator: haiku-5-5: no statin (3); gpt-6-luna: unclear (2), no statin (1)
- [Pravastatin down-regulates inflammatory mediators in human monocytes in vitro](https://pubmed.ncbi.nlm.nih.gov/11134659/): out of scope
  - Comparator: haiku-5-5: no statin (2), another statin or dose (1); gpt-6-luna: another statin or dose (3)
- [Simvastatin reverses impaired regulation of renal oxygen consumption in congestive heart failure](https://pubmed.ncbi.nlm.nih.gov/11592937/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: no (3)
- [[Effect of long-term cardiac training on lipids concentration in patients with chronic heart ischemic disease treated with simvastatin]](https://pubmed.ncbi.nlm.nih.gov/17598652/): out of scope
  - Outcome: haiku-5-5: blood lipids (3); gpt-6-luna: blood lipids (3), exercise capacity (2)
- [Statins and dietary and serum cholesterol are associated with increased lean mass following resistance training](https://pubmed.ncbi.nlm.nih.gov/17921432/): out of scope
  - Population (training): haiku-5-5: none (2), all (1); gpt-6-luna: all (2), none (1)
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Hepatocyte mitochondrion electron-transport chain alterations in CCl(4) and alcohol induced hepatitis in rats and their correction with simvastatin](https://pubmed.ncbi.nlm.nih.gov/18224432/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (2), unclear (1)
- [Simvastatin and ezetimibe in addition to nonpharmacological risk factor modification for achieving new low-density lipoprotein cholesterol targets](https://pubmed.ncbi.nlm.nih.gov/18773156/): out of scope
  - Population (training): haiku-5-5: unclear (3); gpt-6-luna: none (2), unclear (1)
- [Statin use and ventricular arrhythmias during clinical treadmill testing](https://pubmed.ncbi.nlm.nih.gov/18775041/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (2), unclear (1)
- [Effects of pravastatin on obesity, diabetes, and adiponectin in diet-induced obese mice](https://pubmed.ncbi.nlm.nih.gov/19186331/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (2), unclear (1)
- [Adding exercise training to rosuvastatin treatment: influence on serum lipids and biomarkers of muscle and liver damage](https://pubmed.ncbi.nlm.nih.gov/19411087/): out of scope
  - Population (training): haiku-5-5: all (1), none (1), some (1); gpt-6-luna: some (3)
- [Coronary plaque regression and lifestyle modification in patients treated with pravastatin. - Assessment mainly by daily aerobic exercise and an increase in the serum level of high-density lipoprotein cholesterol -](https://pubmed.ncbi.nlm.nih.gov/20234098/): out of scope
  - Comparator: haiku-5-5: before and after (3); gpt-6-luna: no statin comparison (2), before and after (1)
  - Differ in more than the exposure: haiku-5-5: yes (3); gpt-6-luna: unclear (2), no (1)
- [Adding exercise to rosuvastatin treatment: influence on C-reactive protein, monocyte toll-like receptor 4 expression, and inflammatory monocyte (CD14+CD16+) population](https://pubmed.ncbi.nlm.nih.gov/20580035/): out of scope
  - Population (training): haiku-5-5: some (2), none (1); gpt-6-luna: unclear (2), none (1)
  - Comparator: haiku-5-5: before and after (2), unclear (1); gpt-6-luna: no statin comparison (2), no statin (1)
  - Differ in more than the exposure: haiku-5-5: no (1), unclear (1), yes (1); gpt-6-luna: yes (2), no (1)
- [Clinical implications of switching from intensive to moderate statin therapy after acute coronary syndromes](https://pubmed.ncbi.nlm.nih.gov/20674999/): out of scope
  - Population (training): haiku-5-5: none (2), unclear (1); gpt-6-luna: unclear (3)
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: yes (2), no (1)
- [Impact of coenzyme Q-10 on parameters of cardiorespiratory fitness and muscle performance in older athletes taking statins](https://pubmed.ncbi.nlm.nih.gov/23306418/): out of scope
  - Outcome: haiku-5-5: exercise capacity (3), muscle strength or function (3), energy metabolism (whole body) (1), other (1), symptoms or quality of life (1); gpt-6-luna: energy metabolism (unclear) (3), exercise capacity (3), muscle strength or function (3), cardiorespiratory fitness (2), symptoms or quality of life (2)
  - Differ in more than the exposure: haiku-5-5: no (2), yes (1); gpt-6-luna: yes (3)
- [Applications of oxygen polarography to drug stability testing and formulation development: solution-phase oxidation of hydroxymethylglutaryl coenzyme A (HMG-CoA) reductase inhibitors](https://pubmed.ncbi.nlm.nih.gov/2339104/): out of scope
  - Population (training): haiku-5-5: none (2), unclear (1); gpt-6-luna: unclear (3)
  - Comparator: haiku-5-5: another statin or dose (2), unclear (1); gpt-6-luna: unclear (3)
- [Mice with RyR1 mutation (Y524S) undergo hypermetabolic response to simvastatin](https://pubmed.ncbi.nlm.nih.gov/24004537/): out of scope
  - Comparator: haiku-5-5: another statin or dose (2), unclear (1); gpt-6-luna: no statin (2), another statin or dose (1)
  - Differ in more than the exposure: haiku-5-5: no (1), unclear (1), yes (1); gpt-6-luna: no (3)
- [Influence of peripheral artery disease and statin therapy on apolipoprotein profiles](https://pubmed.ncbi.nlm.nih.gov/24102029/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: no (3)
- [Coenzyme Q10 supplementation improves metabolic parameters, liver function and mitochondrial respiration in rats with high doses of atorvastatin and a cholesterol-rich diet](https://pubmed.ncbi.nlm.nih.gov/24460631/): out of scope
  - Differ in more than the exposure: haiku-5-5: yes (2), no (1); gpt-6-luna: unclear (2), no (1)
- [Statins and New-Onset Diabetes Mellitus and Diabetic Complications: A Retrospective Cohort Study of US Healthy Adults](https://pubmed.ncbi.nlm.nih.gov/25917657/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Statins Attenuate the Increase in P-Selectin Produced by Prolonged Exercise](https://pubmed.ncbi.nlm.nih.gov/26464882/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Effects of simvastatin, ezetimibe and simvastatin/ezetimibe on mitochondrial function and leukocyte/endothelial cell interactions in patients with hypercholesterolemia](https://pubmed.ncbi.nlm.nih.gov/26868507/): out of scope
  - Differ in more than the exposure: haiku-5-5: no (3); gpt-6-luna: yes (3)
- [Effect of Simvastatin, Coenzyme Q10, Resveratrol, Acetylcysteine and Acetylcarnitine on Mitochondrial Respiration](https://pubmed.ncbi.nlm.nih.gov/27187037/): out of scope
  - Comparator: haiku-5-5: another statin or dose (1), no statin (1), unclear (1); gpt-6-luna: no statin (2), unclear (1)
  - Differ in more than the exposure: haiku-5-5: no (3); gpt-6-luna: no (1), unclear (1), yes (1)
- [Adherence to High-Intensity Statins Following a Myocardial Infarction Hospitalization Among Medicare Beneficiaries](https://pubmed.ncbi.nlm.nih.gov/28423147/): out of scope
  - Population (training): haiku-5-5: none (3); gpt-6-luna: unclear (3)
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: yes (2), no (1)
- [Trends in Use of High-Intensity Statin Therapy After Myocardial Infarction, 2011 to 2014](https://pubmed.ncbi.nlm.nih.gov/28571633/): out of scope
  - Comparator: haiku-5-5: no statin comparison (2), another statin or dose (1); gpt-6-luna: another statin or dose (3)
  - Differ in more than the exposure: haiku-5-5: no (2), unclear (1); gpt-6-luna: yes (2), no (1)
- [Statins and Musculoskeletal Conditions in U.S. Air Force Active Duty Service Members](https://pubmed.ncbi.nlm.nih.gov/28885959/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: no (3)
- [Achieving Guideline-Driven High-Intensity Statin Dose in Cardiac Rehabilitation Patients With Coronary Artery Disease](https://pubmed.ncbi.nlm.nih.gov/29762264/): out of scope
  - Population (training): haiku-5-5: unclear (2), all (1); gpt-6-luna: none (2), unclear (1)
- [Effects of a common pharmaceutical, atorvastatin, on energy metabolism and detoxification mechanisms of a marine bivalve Mytilus edulis](https://pubmed.ncbi.nlm.nih.gov/30610964/): out of scope
  - Comparator: haiku-5-5: no statin (3); gpt-6-luna: unclear (3)
- [Cell-Permeable Succinate Rescues Mitochondrial Respiration in Cellular Models of Statin Toxicity](https://pubmed.ncbi.nlm.nih.gov/33401621/): out of scope
  - Differ in more than the exposure: haiku-5-5: yes (2), no (1); gpt-6-luna: no (2), yes (1)
- [Autophagy inhibitors increase the susceptibility of KRAS-mutant human colorectal cancer cells to a combined treatment of 2-deoxy-D-glucose and lovastatin](https://pubmed.ncbi.nlm.nih.gov/33608672/): out of scope
  - Population: haiku-5-5: animals (2), other cells (1); gpt-6-luna: other cells (3)
  - Differ in more than the exposure: haiku-5-5: yes (3); gpt-6-luna: no (1), unclear (1), yes (1)
- [The beneficial effects of exercise on glucose and lipid metabolism during statin therapy is partially mediated by changes of the intestinal flora](https://pubmed.ncbi.nlm.nih.gov/35854693/): out of scope
  - Population (training): haiku-5-5: some (2), none (1); gpt-6-luna: none (2), all (1)
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (3)
- [Statins Alleviate Tumor Hypoxia in Prostate Cancer Models by Decreasing Oxygen Consumption: An Opportunity for Radiosensitization?](https://pubmed.ncbi.nlm.nih.gov/36291627/): out of scope
  - Population: haiku-5-5: other cells (3); gpt-6-luna: animals (3)
  - Comparator: haiku-5-5: no statin (3); gpt-6-luna: before and after (2), no statin (1)
  - Differ in more than the exposure: haiku-5-5: no (3); gpt-6-luna: unclear (3)
- [Progression to Insulin Therapy in Patients With Type 2 Diabetes According to Cardiorespiratory Fitness, Body Mass Index, and Statin Therapy](https://pubmed.ncbi.nlm.nih.gov/37389516/): out of scope
  - Differ in more than the exposure: haiku-5-5: no (2), unclear (1); gpt-6-luna: unclear (2), no (1)
- [Minimum effective dose of a multicomponent behaviour change intervention to increase the physical activity of individuals on primary statin therapy: an adaptive study using the time-to-event continual reassessment method (TiTE-CRM)](https://pubmed.ncbi.nlm.nih.gov/40764069/): out of scope
  - Differ in more than the exposure: haiku-5-5: no (3); gpt-6-luna: yes (3)
- [Diabetes Incidence According to Statin Intensity Regimen, Body Mass Index, and Cardiorespiratory Fitness](https://pubmed.ncbi.nlm.nih.gov/41031997/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (3); gpt-6-luna: no (3)
- [Atorvastatin Induces Bioenergetic Impairment and Oxidative Stress Through Reverse Electron Transport](https://pubmed.ncbi.nlm.nih.gov/41154456/): out of scope
  - Comparator: haiku-5-5: no statin (2), another statin or dose (1); gpt-6-luna: no statin comparison (2), unclear (1)
  - Differ in more than the exposure: haiku-5-5: no (3); gpt-6-luna: yes (2), no (1)
- [Changes in statin therapy following discharge in those with cardiovascular disease in Ireland](https://pubmed.ncbi.nlm.nih.gov/42766087/): out of scope
  - Differ in more than the exposure: haiku-5-5: unclear (2), no (1); gpt-6-luna: no (2), yes (1)
