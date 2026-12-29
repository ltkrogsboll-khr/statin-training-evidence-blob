# How the values are extracted

The two extractions from abstracts, how to run them, and the pilots behind them, and the plan for
[full texts](#extraction-from-full-texts). For an introduction, see the [README](README.md).

## Detailed extraction: one call to a strong model
Run on the 27 references that `extraction.select` picked at the time; `values.csv` also keeps rows for 20 that an earlier
sorting sent on.

Claude Opus 5.6 reads each abstract once, with the definitions in [definitions.md](../../prompts/04_extract/definitions.md). Settings: `extraction` in
[`config/default.yaml`](../../config/default.yaml).

```bash
python pipeline/04_extract/extract_abstracts.py          # shows the number of calls and the cost, sends nothing
python pipeline/04_extract/extract_abstracts.py --yes
```

- **Which references:** those that `extraction.select` picks by [where sorting put them](../../RULES.md): the direct and
  provisionally direct ones, and studies in people that compare a statin with no statin and measure fitness, whoever
  trained. The other indirect studies get the
  [short extraction](#short-extraction-for-the-other-indirect-studies). A reference is read again if
  its text, the definitions, the prompt or the model changes. If one turns out to be out of scope later, its rows stay, so check its file in
  [`references/`](../../references/) before using them.
- **What comes out,** in `data/04_extract/`: `values.csv`, `checks.csv` and `calls.csv`. In `values.csv`, `location` holds the
  words in the abstract that the row rests on, and an `a` in the `id` means abstract.
- **What the code checks:** the quote is in the abstract, the numbers in `value` and `spread` are in the quote, and a tag has an
  allowed value. Rows that fail stay in `values.csv` and are listed in `checks.csv`. An answer without rows is asked for
  once more, then listed.

- **Why:** in the [pilot of three approaches](../../pilots/04_extract-abstracts-3-approaches/README.md) it was right
  most often, and a second reading agreed with the first on 99% of the items. Many cheap readings found the same numbers
  but were weaker on what the numbers are and on the design tags.
- **Typical errors:** the time a value belongs to, and design tags in reviews.
- **Cost:** about $0.07 per abstract in batches.
- **What it lacks:** with one answer per abstract there is no spread to show which values are uncertain. The pilots give
  that for the method, not for each value. Readings by other models can be added later without redoing this one.

## Short extraction, for the other indirect studies
Run on the 65 indirect studies that the comprehensive extraction doesn't cover. The answers of an
earlier version of the form were replaced: they recorded changes in one group as differences between two.

Two small models, Claude Haiku 5.5 and GPT-6 Luna, each read the abstract once and fill in
[a form](../../prompts/04_extract/short/form.md): what was compared, with which statin and dose, who trained, and the results
for the outcomes in scope. Code turns the answers into rows. The categories come from
[`config/claim.yaml`](../../config/claim.yaml), as in sorting. The models are not told how the categories are marked, the
claim, or what the models answered there.

```bash
python pipeline/04_extract/extract_short.py          # shows the number of calls and the cost, sends nothing
python pipeline/04_extract/extract_short.py --yes
```

- **Why small models:** there are many of these studies, and a few scattered mistakes matter less among many. Mistakes that
  both models make every time matter more, since they don't show up as disagreement. The
  [pilot](../../pilots/04_extract-short/config.yaml) looks for those.
- **What comes out,** in `data/04_extract/`: `values_short.csv` has the columns of `values.csv`, plus `reading`, and keeps the
  rows from both models. It has some fields of its own (`tag_population`, `tag_condition`, `tag_comparison`, `tag_outcome` and
  `tissue`), and `tag_design` and `tag_statin_assignment` have a few more values, for experiments that don't say how animals
  were put into groups and for work on cells. `places.csv` says where each comparison and outcome belongs by [the rules](../../RULES.md):
  `agreed` if both models have it, `uncertain` if one does. Nothing is settled between them. `checks_short.csv` lists what the
  code could not confirm.
- **A short record is not weak evidence.** An outcome that is missing from it was not extracted, which doesn't mean that it
  wasn't measured. Tables that use the short rows must say so.
- **Looking closer:** any group of studies can be sent to the comprehensive extraction by adding a line to
  `extraction.select`. Choose the group by what the studies are, never by what they found, and take all of it. Use the
  comprehensive rows for them from then on; `places.csv` and the short rows stay as they were.

## Extraction from full texts
**Status, 2026-12-29:** built and piloted. Run for the three papers of the pilot, whose answers were used again; the others wait
for their PDFs.

One strong model, Claude Opus 5.6, reads the whole PDF once and extracts. A small one from another company, GPT-6 Luna, then checks
every row three times. Settings: `full_text` in [`config/default.yaml`](../../config/default.yaml).

- **Which papers:** the direct ones, and those that are direct or still provisionally direct
  [on the full text](../02_sort/README.md#the-second-pass-on-the-full-text).
- **What is taken out:** the design, the groups, the statin, the training, adherence, who left and why, and every result for
  the outcomes in scope. Other outcomes are listed by name (`measured_only`), so it shows that they were measured. The
  [definitions](../../prompts/04_extract/definitions.md) otherwise take every outcome; the
  [instructions](../../prompts/04_extract/full_text/reader.md) say what differs for full texts. They are a file of
  their own because a change in the definitions makes every abstract due again.
- **The abstract** is left out, since it has an extraction of its own. A paper that was only a title until now has none, so there
  the abstract in the PDF is read too.
- **Not told the claim,** but the list of outcomes to take in full shows the model what the blob is about.

How the rows are checked:

1. **Looking up.** Luna gets the paper and, for each row, what it is about but not its value: "VO2peak, statin group, after,
   mean". It finds the value itself and code compares, so it can't just agree
   ([prompt](../../prompts/04_extract/full_text/look_up.md)). Some rows are shown with their value instead, and the question is
   whether the paper supports them: rows in words, such as the kind of training, and rows that ask for the same thing, such as
   two doses of the same statin or two spreads for one value. That is a weaker check.
2. **A second look.** A row that all three readings answer differently goes back to Opus with the paper and the other answers. It
   keeps, changes or removes the row, or says that the paper doesn't settle it
   ([prompt](../../prompts/04_extract/full_text/second_look.md)).
3. **Still disputed.** A row that Opus keeps against the checks, or can't settle, is marked `disputed`.

Code also looks for each quote in the text of the PDF. Tables often come out scrambled and figures not at all, so a quote that
isn't found there is noted and not treated as an error. It also checks that no published field holds a stretch of the
paper's text, which is why a scan without a text layer is refused.

An answer that was cut off or skipped questions is asked for once more. A paper that still lacks an extraction, a check or a second
look is listed and left out, and the others go on.

| File in `data/04_extract/` | Content |
|---|---|
| `values_fulltext.csv` | the rows after the second look, with an `f` in the `id`. `location` is the place, such as "Table 2" |
| `checks_fulltext.csv` | for each row: how the three readings answered, whether the quote was found, what the second look did, and `disputed` |
| `rows_fulltext.csv` | the rows before the second look |
| `readings_fulltext.csv` | every answer of every check, so that the counts can be made again and other rules tried |
| `papers_fulltext.csv` | for each paper: the hash of the PDF, and how many rows were checked, agreed on, changed and disputed |
| `calls_fulltext.csv`, `runs_fulltext.csv` | public trace of the calls, and one line per run with the version, the cost and what was left out |

**What it can't show:**
- **What Opus left out.** Nothing looks for it. A search for missing rows was tried in the pilot and dropped: it suggested 21 rows
  for Opus's extractions and none was of use, though it found 4 of 6 rows that had been taken out on purpose.
- **A mistake that Luna makes too.** In the pilots on abstracts the small models found the same numbers as Opus but were weaker on
  what a number is and on design tags, so agreement says more about values than about those.
- **Opus judges the objections to its own work,** which is why the disputed rows stay marked.
- **Units** are not compared, since the same unit is written in many ways.

```bash
python pipeline/04_extract/extract_full_text.py          # shows the cost, sends nothing
python pipeline/04_extract/extract_full_text.py --yes
```
It needs `pdftotext` and `pdfinfo` (poppler), and stops before a step that could take the total above `max_cost`.

**How precise it seems to be,** and what that rests on: [docs/full-text-precision.md](../../docs/full-text-precision.md).

**Why this set-up:** the [first pilot](../../pilots/04_extract-fulltext-1/config.yaml) compared two extractors, Opus and Fable, checked by
Haiku and Luna ([results](../../pilots/04_extract-fulltext-1/results/summary.md)). Both extractors had nearly every right answer, and Opus cost
half as much. Luna alone caught as many errors as both checkers together.

## Planned files
Tried in the [first draft](../../pilots/04_extract-draft/), not made for the blob yet.

### Calculated values: `derived.csv`
Written by `derive.py`, never by hand or by a model, and rebuilt when `values.csv` changes. Same columns, plus `formula`
and `from` (the id of the row it was calculated from). Only calculations that need no assumptions; so far, standard
deviation from standard error and n.

## Pilots
The format was first tried in a [draft](../../pilots/04_extract-draft/) with 315 values from three papers. The pilots below then used abstracts.

They measure how much agents differ when they extract from the same abstract. They test the method and are not extraction for
the blob. Settings, with the abstracts and why each was chosen, and what it showed:
- Iteration 1: [settings](../../pilots/04_extract-abstracts-1/config.yaml),
  [results](../../pilots/04_extract-abstracts-1/README.md)
- Iteration 2, with the definitions in [definitions.md](../../prompts/04_extract/definitions.md) except the rules for `n` and for one statement about several groups, which came
  out of it: [settings](../../pilots/04_extract-abstracts-2/config.yaml),
  [results](../../pilots/04_extract-abstracts-2/README.md)
- Three approaches, with those definitions: [settings](../../pilots/04_extract-abstracts-3-approaches/config.yaml),
  [results](../../pilots/04_extract-abstracts-3-approaches/README.md)

How it works:

- **Varied:** three models, two repeats and, in iteration 1, three prompts (one written by each model). The definitions are read
  from [definitions.md](../../prompts/04_extract/definitions.md) and sent word for word, so a prompt only says how to go about the work.
- **Not told the claim:** neither the extractors nor the prompt writers see it, so it can't steer what they find.
- **Quotes:** every row comes with the words it rests on, copied from the abstract. Code checks that they are there.
- **Matching:** two agents have found the same value if they point at the same number in the abstract, whatever they
  call it. How far they agree on the field, group, time, outcome and `outcome_shared` is then measured separately.
  Groups are compared twice: by name, and by whether they are the same group under different names. Rows without a number
  are compared on whether the field was filled in, and the design tags on their value.
- **Numbers nobody extracted** are listed, since an omission shared by all agents gives no disagreement.

```bash
python pipeline/04_extract/generate_prompts.py --config pilots/04_extract-abstracts-2/config.yaml   # write and check the prompts
python pipeline/04_extract/extract.py --config pilots/04_extract-abstracts-2/config.yaml            # extract
python pipeline/04_extract/compare.py --config pilots/04_extract-abstracts-2/config.yaml            # compare the answers
python pipeline/04_extract/check.py --config pilots/04_extract-abstracts-2/config.yaml              # check them against the right answers
```
The first two show the number of calls and the cost, and send nothing without `--yes`.

`approaches.py` runs several approaches on the same abstracts and `compare_approaches.py` sets them side by side, with
`pilots/04_extract-abstracts-3-approaches/config.yaml`.
