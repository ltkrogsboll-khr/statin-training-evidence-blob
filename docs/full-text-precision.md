# How precise is the extraction from full texts?

What we know so far, from three papers. It is a start, not a validation: no person has compared the extractions with the papers,
and more should be done. The method is in [methods.md](../pipeline/04_extract/methods.md#extraction-from-full-texts).

## First pilot, 2026-12-29
Claude Opus 5.6 extracted 490 rows from three papers. The [settings](../config/pilot-04_extract-fulltext.yaml) differ a little
from those used now.

| Question | Result | How it was measured |
|---|---|---|
| Does it get difficult places right? | 62 of 63 | A [list of places that are easy to get wrong](../data/pilot/04_extract_fulltext_right_answers_astra.csv), written by GPT-6.3 Astra before the extraction. In the miss, the number was right, but the confidence interval was in the row and the SD in a note |
| Are its rows right? | no wrong value in 238 rows | Another Claude agent [compared them with the papers](../data/pilot/04_extract_fulltext/review.md) |
| Does another model find the same values? | 275 of 336 rows | GPT-6 Luna looked each value up three times without seeing it, and all three agreed with the row. Of the other 61, all three differed from the row in 16, and the rest were mixed or unclear |
| Are the disagreements errors in the extraction? | none of 16 | The rows that all three Luna readings answered differently, compared with the papers |
| Would the checks notice an error? | 50 of 54 | Errors put into a copy of the rows: wrong numbers, signs, groups, times, kinds of spread and design tags. The rule of three out of three was chosen after seeing this |

## What this can't tell
- **Other papers.** These three are recent, short and readable. Older papers, scans and long cohort studies may go worse.
- **Real errors.** The planted ones were made by code, and real mistakes may be harder to notice.
- **What is left out.** Nothing looks for it, apart from the list of difficult places.
- **Independence.** The extractor and the agent that compared the rows are both Claude models. The list of difficult places and the
  look-ups are from another company's models, but all models may misread the same thing.
- **How often it is wrong.** The rows come from three papers and are not independent, so finding no error in 238 doesn't give an
  error rate.

## Next
- **A second pilot** of the present method on the same papers ([settings](../config/pilot-04_extract-fulltext-2.yaml)). It shows how much
  two extractions by the same model differ, and whether Opus corrects the errors that the checks find.
- **The run for the blob.** For every paper, `data/04_extract/papers_fulltext.csv` will say how many rows Luna agreed with and how many
  were changed or are disputed. Agreement is not proof that a row is right.

## Count again, or go further
Everything but the papers' own words is in the repository, for each run:

| File | What it is good for |
|---|---|
| `rows.csv`, `values.csv` | the rows before and after the second look, with their place in the paper: compare them with the paper |
| `readings.csv` | every answer of every check: try another rule for when a row is sent back |
| `planted.csv` | each error put in, with the row before and after |
| `papers.csv` | the hash of the PDF that was read, to be sure of having the same version |
| `runs.csv`, `calls.csv` | the version of the code and prompts, and every call with its time, model and tokens |

The first pilot's are in [`data/pilot/04_extract_fulltext/`](../data/pilot/04_extract_fulltext/), without `papers.csv` and `runs.csv`; it
used the code of commit 6c7c24e. For the blob the names end in `_fulltext`. The full answers, with quotes, are kept by the author
([why](../METHODS.md)).
