# Instructions for agents

What this repository is: [README.md](README.md). How the work is done: [METHODS.md](METHODS.md).

## "Update the tables and figures"

```bash
pip install -r requirements.txt   # once
python pipeline/update.py
```

It calls no model and costs nothing. If a mark in `config/claim.yaml` or a rule has changed, it also sorts all references
again, and after a correction the study it is about, which changes their files; tell the user which ones moved. Then:

1. Look at `git diff docs/ README.md` and tell the user what changed in the tables. Never edit files in
   `docs/overview/` or the status in `README.md` by hand.
2. Tell the user everything the command lists under "Needs attention".
   - **Outcome names not in `config/outcome_names.csv`:** propose `yes`, `no` or `unsure` for each (does it mean maximal or
     peak oxygen uptake?), add them when the user agrees, and run the command again.
   - **References waiting for sorting or extraction:** these steps call models and cost money. Don't run them unless the
     user asks; the commands are in [`pipeline/`](pipeline/README.md).
3. Don't commit or push unless the user asks.

## "Make my own analysis"
Follow [`analyses/README.md`](analyses/README.md). The choices are the user's: ask about them, and write them down with
the reasons. Use the data as described in the [README](README.md#for-agents).

## Correcting an error
Follow [`CONTRIBUTING.md`](CONTRIBUTING.md#correcting-an-error). Add a correction only when the user agrees, and say in `by`
that an agent found it. Tell the user which studies moved.

## Changing a form or prompt
Follow [`docs/tuning-a-stage.md`](docs/tuning-a-stage.md), and add what was new to it afterwards.

## Results
- The repository doesn't line up the studies' findings in a table or figure of its own. Side by side, a weak comparison
  looks as strong as a good one, and abstracts tend to give numbers for the striking results. Don't add one to
  `docs/overview/`. The titles in `docs/overview/papers.md` and on the website's front page are an exception: some
  state a finding, but papers are hard to recognise without them.
- When a user asks what the studies found, answer from [`values_corrected.csv`](data/04_extract/values_corrected.csv)
  ([format](prompts/04_extract/definitions.md)), for papers that aren't there from
  [`values_short_corrected.csv`](data/04_extract/values_short_corrected.csv), and for papers read in full from
  [`values_fulltext.csv`](data/04_extract/values_fulltext.csv) instead. For each study, say what was compared, whether everyone trained, how people
  came to be on the statin, how many they were, and whether the result rests on the abstract alone.
- Don't summarise results by counting studies by direction or significance.
