# How precise is the extraction from full texts?

What we know so far, from three papers. It is a start, not a validation: no person has compared the extractions with the papers,
and more should be done. The method is in [methods.md](../pipeline/04_extract/methods.md#extraction-from-full-texts).

## First pilot, 2026-12-29
Claude Opus 5.6 extracted 490 rows from three papers. The [settings](../pilots/04_extract-fulltext-1/config.yaml) differ a little
from those used now.

| Question | Result | How it was measured |
|---|---|---|
| Does it get difficult places right? | 62 of 63 | A [list of places that are easy to get wrong](../pilots/04_extract-fulltext-1/right_answers_astra.csv), written by GPT-6.3 Astra before the extraction. In the miss, the number was right, but the confidence interval was in the row and the SD in a note |
| Are its rows right? | no wrong value in 238 rows | Another Claude agent [compared them with the papers](../pilots/04_extract-fulltext-1/results/review.md) |
| Does another model find the same values? | 275 of 336 rows | GPT-6 Luna looked each value up three times without seeing it, and all three agreed with the row. Of the other 61, all three differed from the row in 16, and the rest were mixed or unclear |
| Are the disagreements errors in the extraction? | none of 16 | The rows that all three Luna readings answered differently, compared with the papers |
| Would the checks notice an error? | 50 of 54 | Errors put into a copy of the rows: wrong numbers, signs, groups, times, kinds of spread and design tags. The rule of three out of three was chosen after seeing this |

## Second pilot, 2026-12-29
The present method on the same three papers: 539 rows for $1.82 ([settings](../pilots/04_extract-fulltext-2/config.yaml),
[results](../pilots/04_extract-fulltext-2/results/summary.md)).

| Question | Result | How it was measured |
|---|---|---|
| Does it get difficult places right? | 62 of 63 | The same list. The miss is a matter of format: the 16 people on simvastatin 20 mg are in the row for that dose, and not in a row of their own |
| Do two extractions by the same model agree? | no printed number differed | Every difference between them was gone through. Values read off figures differed slightly. The rest was layout, or details that only one of them had, such as reasons for leaving and the number on each statin |
| Does another model find the same values? | 297 of 328 rows | All three blind Luna readings agreed with the row |
| Are the disagreements errors in the extraction? | none of 7 | The rows sent back, compared with the paper. Three have a ± and a confidence interval, and Luna gave the interval; one was a mistake in the code (below) |
| Would the checks notice an error? | 50 of 54 | Errors put in, as before |
| Does the second look correct it? | 47 of 54 | In two of the three that were noticed but not corrected, the numbers of two rows had been swapped and only one row was sent back. In the third, Opus chose another design tag than the one it had first |
| Does the second look spoil correct rows? | not once in 15 | The correct rows that were sent back, with and without errors put in: all kept |

The Claude agent that ran the pilot made these comparisons, and it had also written the code.

**A mistake in the code, found here:** a minus sign after a word such as "approximately" was not read. One correct row was therefore sent
back, and one error was missed. It is corrected, and the numbers above are as run. Counted again from the saved readings, the checks
notice 51 of 54, and 6 rows are sent back. In the first pilot it is still 50 of 54, with 15 rows sent back instead of 16.

**A restart:** the computer went to sleep during the run, which was started again and used the extractions already made. The line in
`runs.csv` covers only the part after that ($0.71); `calls.csv` has every call.

## What this can't tell
- **Other papers.** These three are recent, short and readable. Older papers, scans and long cohort studies may go worse.
- **Real errors.** The planted ones were made by code, and real mistakes may be harder to notice.
- **What is left out.** Nothing looks for it, apart from the list of difficult places.
- **Independence.** The extractor and the agent that compared the rows are both Claude models. The list of difficult places and the
  look-ups are from another company's models, but all models may misread the same thing.
- **How often it is wrong.** The rows come from three papers and are not independent, and the second pilot used the
  same papers, so finding no error doesn't give an error rate.

## Next
- **The run for the blob.** So far it has the same three papers, with the answers of the second pilot. For every paper,
  [`papers_fulltext.csv`](../data/04_extract/papers_fulltext.csv) says how many rows Luna agreed with and how many were changed or are
  disputed. Agreement is not proof that a row is right.

## Count again, or go further
Everything but the papers' own words is in the repository, for each run:

| File | What it is good for |
|---|---|
| `rows.csv`, `values.csv` | the rows before and after the second look, with their place in the paper: compare them with the paper |
| `readings.csv` | every answer of every check: try another rule for when a row is sent back |
| `planted.csv` | each error put in, with the row before and after |
| `papers.csv` | the hash of the PDF that was read, to be sure of having the same version |
| `runs.csv`, `calls.csv` | the version of the code and prompts, and every call with its time, model and tokens |

The first pilot's are in [`pilots/04_extract-fulltext-1/results/`](../pilots/04_extract-fulltext-1/results/), with Opus's rows in
`opus-5-6/` and without `papers.csv` and `runs.csv`; it used the code of commit 6c7c24e. For the blob the names end in `_fulltext`. The full answers, with quotes, are kept by the author
([why](../METHODS.md)).
