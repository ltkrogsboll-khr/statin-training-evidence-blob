# Approaches to extraction, side by side

Written by `compare_approaches.py`, which explains the counting. Agreement is not accuracy.

## Each approach

| Approach | Readings per abstract | Cost per abstract | Numbers found by at least half of the readings | Items all readings agree on |
|---|---|---|---|---|
| one-strong | 2 | $0.139 | 180 | 99% |
| many-cheap | 12 | $0.029 | 174 | 54% |
| cheap-split | 12 | $0.038 | 173 | 60% |

## Where two approaches say the same

Numbers found by at least half of the readings in either. The other columns are for numbers both found.

| Approaches | Numbers | Found by both | Same value | Same field | Same group | Same time | Same spread type | Same origin | Same design tags |
|---|---|---|---|---|---|---|---|---|---|
| one-strong, many-cheap | 181 | 96% | 100% | 94% | 98% | 84% | 99% | 100% | 72% |
| one-strong, cheap-split | 181 | 95% | 100% | 92% | 94% | 88% | 100% | 100% | 71% |
| many-cheap, cheap-split | 175 | 98% | 100% | 98% | 97% | 86% | 99% | 100% | 86% |

## Does agreement within an approach say anything?

How often an item is the same in the other approach, by the share of the approach's own readings that agreed on it.

| Approach | Next to | all | at least 3/4 | at least half | fewer |
|---|---|---|---|---|---|
| one-strong | many-cheap | 995 of 1035 (96%) | 0 of 0 | 0 of 3 (0%) | 0 of 0 |
| many-cheap | one-strong | 564 of 567 (99%) | 324 of 334 (97%) | 102 of 122 (84%) | 5 of 15 (33%) |
| one-strong | cheap-split | 987 of 1029 (96%) | 0 of 0 | 0 of 3 (0%) | 0 of 0 |
| cheap-split | one-strong | 620 of 622 (100%) | 253 of 259 (98%) | 106 of 127 (83%) | 8 of 24 (33%) |
| many-cheap | cheap-split | 567 of 567 (100%) | 331 of 334 (99%) | 95 of 115 (83%) | 6 of 16 (38%) |
| cheap-split | many-cheap | 620 of 622 (100%) | 254 of 256 (99%) | 116 of 130 (89%) | 9 of 24 (38%) |
