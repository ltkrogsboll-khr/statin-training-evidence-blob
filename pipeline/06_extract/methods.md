# How the values are extracted

The two extractions from abstracts, how to run them, and the pilots behind them. For an introduction, see the
[README](README.md). How full texts are read is not settled.

## Detailed extraction: one call to a strong model
Run on the 27 references that `extraction.select` picked at the time; `values.csv` also keeps rows for 20 that an earlier
screening sent on.

Claude Opus 5.6 reads each abstract once, with the definitions in [definitions.md](../../prompts/06_extract/definitions.md). Settings: `extraction` in
[`config/default.yaml`](../../config/default.yaml).

```bash
python pipeline/06_extract/extract_abstracts.py          # shows the number of calls and the cost, sends nothing
python pipeline/06_extract/extract_abstracts.py --yes
```

- **Which references:** those that `extraction.select` picks by [where screening put them](../../RULES.md): the direct and
  provisionally direct ones, and studies in people that compare a statin with no statin and measure fitness, whoever
  trained. The other indirect studies get the
  [short extraction](#short-extraction-for-the-other-indirect-studies). A reference is read again if
  its text, the definitions, the prompt or the model changes. If one turns out to be out of scope later, its rows stay, so check its file in
  [`references/`](../../references/) before using them.
- **What comes out,** in `data/06_extract/`: `values.csv`, `checks.csv` and `calls.csv`. In `values.csv`, `location` holds the
  words in the abstract that the row rests on, and an `a` in the `id` means abstract.
- **What the code checks:** the quote is in the abstract, the numbers in `value` and `spread` are in the quote, and a tag has an
  allowed value. Rows that fail stay in `values.csv` and are listed in `checks.csv`. An answer without rows is asked for
  once more, then listed.

- **Why:** in the [pilot of three approaches](../../data/pilot/README.md#pilot-three-approaches-to-extraction) it was right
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
[a form](../../prompts/06_extract/short/form.md): what was compared, with which statin and dose, who trained, and the results
for the outcomes in scope. Code turns the answers into rows. The categories come from
[`config/claim.yaml`](../../config/claim.yaml), as at screening. The models are not told how the categories are marked, the
claim, or what screening answered.

```bash
python pipeline/06_extract/extract_short.py          # shows the number of calls and the cost, sends nothing
python pipeline/06_extract/extract_short.py --yes
```

- **Why small models:** there are many of these studies, and a few scattered mistakes matter less among many. Mistakes that
  both models make every time matter more, since they don't show up as disagreement. The
  [pilot](../../config/pilot-06_extract-short.yaml) looks for those.
- **What comes out,** in `data/06_extract/`: `values_short.csv` has the columns of `values.csv`, plus `reading`, and keeps the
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

## Planned files
Tried in the [first draft](../../data/pilot/06_extract/), not made for the blob yet.

### Calculated values: `derived.csv`
Written by `derive.py`, never by hand or by a model, and rebuilt when `values.csv` changes. Same columns, plus `formula`
and `from` (the id of the row it was calculated from). Only calculations that need no assumptions; so far, standard
deviation from standard error and n.

### One row per reference: `texts.csv`
| Column | Content |
|---|---|
| `have` | `abstract only`, `full text only` (it has no abstract) or `both` |
| `supplement` | `none found`, `have it`, `exists but missing` or `unknown` |
| `version` | which version of the full text, for example the author manuscript |

## Pilots
The format was first tried in a [draft](../../data/pilot/06_extract/) with 315 values from three papers. The pilots below then used abstracts.

They measure how much agents differ when they extract from the same abstract. They test the method and are not extraction for
the blob. Settings, with the abstracts and why each was chosen, and what it showed:
- Iteration 1: [settings](../../config/pilot-06_extract.yaml),
  [results](../../data/pilot/README.md#pilot-extraction-from-abstracts-iteration-1)
- Iteration 2, with the definitions in [definitions.md](../../prompts/06_extract/definitions.md) except the rules for `n` and for one statement about several groups, which came
  out of it: [settings](../../config/pilot-06_extract-2.yaml),
  [results](../../data/pilot/README.md#pilot-extraction-from-abstracts-iteration-2)
- Three approaches, with those definitions: [settings](../../config/pilot-06_extract-3.yaml),
  [results](../../data/pilot/README.md#pilot-three-approaches-to-extraction)

How it works:

- **Varied:** three models, two repeats and, in iteration 1, three prompts (one written by each model). The definitions are read
  from [definitions.md](../../prompts/06_extract/definitions.md) and sent word for word, so a prompt only says how to go about the work.
- **Not told the claim:** neither the extractors nor the prompt writers see it, so it can't steer what they find.
- **Quotes:** every row comes with the words it rests on, copied from the abstract. Code checks that they are there.
- **Matching:** two agents have found the same value if they point at the same number in the abstract, whatever they
  call it. How far they agree on the field, group, time, outcome and `outcome_shared` is then measured separately.
  Groups are compared twice: by name, and by whether they are the same group under different names. Rows without a number
  are compared on whether the field was filled in, and the design tags on their value.
- **Numbers nobody extracted** are listed, since an omission shared by all agents gives no disagreement.

```bash
python pipeline/06_extract/generate_prompts.py --config config/pilot-06_extract-2.yaml   # write and check the prompts
python pipeline/06_extract/extract.py --config config/pilot-06_extract-2.yaml            # extract
python pipeline/06_extract/compare.py --config config/pilot-06_extract-2.yaml            # compare the answers
python pipeline/06_extract/check.py --config config/pilot-06_extract-2.yaml              # check them against the right answers
```
The first two show the number of calls and the cost, and send nothing without `--yes`.

`approaches.py` runs several approaches on the same abstracts and `compare_approaches.py` sets them side by side, with
`config/pilot-06_extract-3.yaml`.
