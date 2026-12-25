# Approaches to extraction, side by side

Written by `compare_approaches.py`, which explains the counting. Agreement is not accuracy.

## Each approach

| Approach | Readings per abstract | Cost per abstract | Numbers found by at least half of the readings | Items all readings agree on |
|---|---|---|---|---|
| one-strong | 2 | $0.159 | 265 | 97% |
| many-cheap | 4 | $0.011 | 247 | 76% |

## Where two approaches say the same

Numbers found by at least half of the readings in either. The other columns are for numbers both found.

| Approaches | Numbers | Found by both | Same value | Same field | Same group | Same time | Same spread type | Same origin | Same design tags |
|---|---|---|---|---|---|---|---|---|---|
| one-strong, many-cheap | 265 | 93% | 100% | 95% | 89% | 88% | 100% | 100% | 85% |

## Does agreement within an approach say anything?

How often an item is the same in the other approach, by the share of the approach's own readings that agreed on it.

| Approach | Next to | all | at least 3/4 | at least half | fewer |
|---|---|---|---|---|---|
| one-strong | many-cheap | 1400 of 1459 (96%) | 0 of 0 | 12 of 23 (52%) | 0 of 0 |
| many-cheap | one-strong | 1128 of 1131 (100%) | 205 of 223 (92%) | 79 of 123 (64%) | 0 of 5 (0%) |
