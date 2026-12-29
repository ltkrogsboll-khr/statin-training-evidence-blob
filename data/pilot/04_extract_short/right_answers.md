# Right answers: the short extraction

Made by `check_short.py`. The list was written by Claude Opus 5.6 before the run, on abstracts chosen to be difficult, so the figures don't say how accurate the models are in general.

| Model | Places found | Missed | Too many | Number missed | Assignment | Should not be taken |
|---|---|---|---|---|---|---|
| gpt-6-luna | 47 of 52 | 5 | 8 | 0 | 7 | 2 |
| haiku-5-5 | 44 of 52 | 8 | 6 | 0 | 3 | 3 |

## Mistakes both models made

These don't show up as disagreement, so they matter most.

- Coenzyme Q10 reverses mitochondrial dysfunction in atorvastatin-treated mice and increases exercise endurance. (pmid-22653988): missed: skeletal muscle cells, none, no statin, energy metabolism, skeletal muscle
- Mitochondria of trained skeletal muscle are protected from deleterious effects of statins. (pmid-22907227): missed: skeletal muscle cells, all, no statin, energy metabolism, skeletal muscle
- Chronic Statin Treatment Does Not Impair Exercise Lipolysis or Fat Oxidation in Exercise-Trained Individuals With Obesity and Dyslipidemia. (pmid-36809770): should not be taken: 0.99: fat oxidation at rest; whole-body measurements count only during exercise
- Chronic Statin Treatment Does Not Impair Exercise Lipolysis or Fat Oxidation in Exercise-Trained Individuals With Obesity and Dyslipidemia. (pmid-36809770): too many: people, none, no statin, energy metabolism, whole body

## All mistakes

**The use of statins potentiates the insulin-sensitizing effect of exercise training in obese males with and without Type 2 diabetes.** (pmid-20465545)

- too many: people, all, no statin, energy metabolism, whole body (2 of 4 readings: gpt-6-luna 1, gpt-6-luna 2)

**Simvastatin impairs ADP-stimulated respiration and increases mitochondrial oxidative stress in primary human skeletal myotubes.** (pmid-22080086)

- assignment: assigned without randomisation, not assigned, method not stated (2 of 4 readings: gpt-6-luna 1, gpt-6-luna 2)
- missed: skeletal muscle cells, none, no statin, energy metabolism, skeletal muscle (1 of 4 readings: haiku-5-5 2)
- too many: skeletal muscle cells, none, no statin, energy metabolism, other (1 of 4 readings: haiku-5-5 2)

**Coenzyme Q10 reverses mitochondrial dysfunction in atorvastatin-treated mice and increases exercise endurance.** (pmid-22653988)

- missed: skeletal muscle cells, none, no statin, energy metabolism, skeletal muscle (3 of 4 readings: gpt-6-luna 1, gpt-6-luna 2, haiku-5-5 1)
- too many: other cells, none, no statin, energy metabolism, unclear (2 of 4 readings: gpt-6-luna 1, gpt-6-luna 2)

**Mitochondria of trained skeletal muscle are protected from deleterious effects of statins.** (pmid-22907227)

- assignment: unclear, not assigned, method not stated (1 of 4 readings: haiku-5-5 1)
- missed: skeletal muscle cells, all, no statin, energy metabolism, skeletal muscle (4 of 4 readings: gpt-6-luna 1, gpt-6-luna 2, haiku-5-5 1, haiku-5-5 2)
- missed: skeletal muscle cells, none, no statin, energy metabolism, skeletal muscle (1 of 4 readings: gpt-6-luna 2)
- too many: animals, all, no statin, energy metabolism, skeletal muscle (1 of 4 readings: gpt-6-luna 2)
- too many: animals, none, no statin, energy metabolism, skeletal muscle (1 of 4 readings: gpt-6-luna 2)

**Skeletal muscle metabolic adaptations to endurance exercise training are attainable in mice with simvastatin treatment.** (pmid-28207880)

- missed: animals, all, no statin, exercise capacity (1 of 4 readings: haiku-5-5 2)
- missed: animals, none, no statin, energy metabolism, skeletal muscle (1 of 4 readings: haiku-5-5 2)
- missed: animals, none, no statin, exercise capacity (1 of 4 readings: haiku-5-5 2)
- should not be taken: 296%: an effect of training, not of the statin (1 of 4 readings: haiku-5-5 2)
- too many: animals, some, no statin, energy metabolism, skeletal muscle (1 of 4 readings: haiku-5-5 2)
- too many: animals, some, no statin, exercise capacity (1 of 4 readings: haiku-5-5 2)

**Trimetazidine restores the positive adaptation to exercise training by mitigating statin-induced skeletal muscle injury.** (pmid-29152896)

- missed: animals, all, no statin, energy metabolism, skeletal muscle (1 of 4 readings: haiku-5-5 2)
- too many: animals, none, no statin, energy metabolism, skeletal muscle (1 of 4 readings: haiku-5-5 2)

**Atorvastatin, but not pravastatin, inhibits cardiac Akt/mTOR signaling and disturbs mitochondrial ultrastructure in cardiac myocytes.** (pmid-30169110)

- assignment: assigned without randomisation, not assigned, method not stated (2 of 4 readings: gpt-6-luna 1, gpt-6-luna 2)

**C2C12 myoblasts are more sensitive to the toxic effects of simvastatin than myotubes and show impaired proliferation and myotube formation.** (pmid-34111424)

- assignment: assigned without randomisation, not assigned, method not stated (2 of 4 readings: gpt-6-luna 1, gpt-6-luna 2)

**Chronic Statin Treatment Does Not Impair Exercise Lipolysis or Fat Oxidation in Exercise-Trained Individuals With Obesity and Dyslipidemia.** (pmid-36809770)

- should not be taken: 0.99: fat oxidation at rest; whole-body measurements count only during exercise (4 of 4 readings: gpt-6-luna 1, gpt-6-luna 2, haiku-5-5 1, haiku-5-5 2)
- too many: people, none, no statin, energy metabolism, whole body (4 of 4 readings: gpt-6-luna 1, gpt-6-luna 2, haiku-5-5 1, haiku-5-5 2)

**High-dose atorvastatin therapy progressively decreases skeletal muscle mitochondrial respiratory capacity in humans.** (pmid-38385748)

- assignment: assigned without randomisation, not assigned, method not stated (1 of 4 readings: gpt-6-luna 2)
- assignment: unclear, not assigned, method not stated (2 of 4 readings: haiku-5-5 1, haiku-5-5 2)
