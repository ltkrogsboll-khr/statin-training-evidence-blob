# Approaches to extraction, side by side

Written by `compare_approaches.py`, which explains the counting. Agreement is not accuracy.

## Each approach

| Approach | Readings per abstract | Cost per abstract | Numbers found by at least half of the readings | Items all readings agree on |
|---|---|---|---|---|
| one-strong | 6 | $0.496 | 193 | 93% |
| many-cheap | 12 | $0.024 | 189 | 56% |

## Where two approaches say the same

Numbers found by at least half of the readings in either. The other columns are for numbers both found.

| Approaches | Numbers | Found by both | Same value | Same field | Same group | Same time | Same spread type | Same origin | Same design tags |
|---|---|---|---|---|---|---|---|---|---|
| one-strong, many-cheap | 193 | 98% | 100% | 92% | 96% | 87% | 76% | 100% | 74% |

## Does agreement within an approach say anything?

How often an item is the same in the other approach, by the share of the approach's own readings that agreed on it.

| Approach | Next to | all | at least 3/4 | at least half | fewer |
|---|---|---|---|---|---|
| one-strong | many-cheap | 989 of 1067 (93%) | 41 of 43 (95%) | 13 of 22 (59%) | 0 of 2 (0%) |
| many-cheap | one-strong | 631 of 633 (100%) | 278 of 300 (93%) | 120 of 175 (69%) | 14 of 26 (54%) |
