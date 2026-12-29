# Correcting an extracted value

Anyone can correct an extracted value, by a row in [`corrections.csv`](../../data/06_extract/corrections.csv) and a pull
request ([how](../../CONTRIBUTING.md#correcting-an-error)). Then run `python pipeline/update.py`. `values.csv` and
`values_short.csv` stay as the models wrote them. `values_corrected.csv` and `values_short_corrected.csv` are the same with the
corrections put in, and a last column, `corrected`, that says what was changed and why. Use those two; the tables and the
website do.

A correction has the [columns of `values.csv`](../../prompts/06_extract/definitions.md), and three more:

| Column | What it holds |
|---|---|
| `replaces` | the value the model gave; empty if the row is new |
| `reason` | why |
| `date` | when |

| To | `id` | `value` | `replaces` |
|---|---|---|---|
| change a row | the row's own | the right one | the model's |
| remove a row | the row's own | empty | the model's |
| add a row | a new one: `pmid-…-c001`, or `pmid-…-s-c001` in the short extraction | the value | empty |

- Copy the other columns from the row and change what is wrong. `reference`, `arm`, `outcome` and `field` say what a row is about and
  must stay; to change one of those, remove the row and add another.
- `by` is who corrected it. An abstract's words go in `location`, and the code checks that they are there. For a full text, give the
  place and no quote.
- To add a comparison, add all its [design tags](../../prompts/06_extract/definitions.md#design-tags).
- If a new run gives an id to another row or another value, the correction is not used until someone has looked at it again, since
  it could end up on the wrong row. `update.py` lists those.
- Every correction in use is in [the overview](../../docs/overview/corrections.md).
