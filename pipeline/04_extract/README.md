# 04 Extraction

This stage turns what a paper says into data. Models read each included paper and write down who was studied, what was
compared and what was found, one value per row, each with the words it rests on. They have read the abstracts, and
so far [the full texts of a few](methods.md#extraction-from-full-texts).

For example, one row about [Mikus 2013](https://pubmed.ncbi.nlm.nih.gov/23583255/) says:

| `arm` | `field` | `value` | `unit` | `location` |
|---|---|---|---|---|
| exercise plus statins | dose | 40 | mg/day | "exercise in combination with simvastatin (40 mg/day)" |

## Two extractions
| | Detailed | Short |
|---|---|---|
| Which papers | those closest to the claim | the other indirect ones |
| What is taken out | every value in the abstract | what was compared, and results for the outcomes that bear on the claim |
| Read by | one strong model, once | two small models, once each; where they differ is shown, not settled |
| File to use | [`values_corrected.csv`](../../data/04_extract/values_corrected.csv) | [`values_short_corrected.csv`](../../data/04_extract/values_short_corrected.csv) |

## Before you use the values
- **Check that the paper is included.** The files also have rows for papers that turned out to be out of scope.
  [`papers.csv`](../../data/02_sort/papers.csv) says which are in.
- **Something missing may still have been measured.** Abstracts leave much out, and the short extraction takes only some
  outcomes.
- **Code has checked that the quotes are in the abstract,** but not that the model understood them. What it could not confirm is in
  [`checks.csv`](../../data/04_extract/checks.csv) and [`checks_short.csv`](../../data/04_extract/checks_short.csv).

## More
- [`definitions.md`](../../prompts/04_extract/definitions.md): what every column, field and tag means, as the models are told
- [`methods.md`](methods.md): how the extractions work, why, what they cost, and how to run them
- [`corrections.md`](corrections.md): how to correct a value
