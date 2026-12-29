# Contributing

This evidence blob is meant to be forked, rerun and argued with.

## Ways to contribute
- **Use the data**: make your own tables, analyses and conclusions, with your own agent if you like, and
  [add them here](analyses/README.md) under your name.
- **Correct an error**: see [below](#correcting-an-error).
- **Add a reference**: `python pipeline/references.py add` with a PMID, DOI or link and how you found it, then open a
  pull request.
- **Propose a variant**: add `config/<your-variant>.yaml` (and prompts or code if needed) on a branch and open a pull
  request with its results, or keep it on your fork. Variants merged here are shown alongside the others, labelled by
  who made them. You run it and pay for its model calls.
- **Add a search**: a new source or query in `pipeline/01_search/`, with its date and the exact query string.

## Correcting an error
What the models produced is the starting point, and corrections are meant to improve it. Open a pull request, or an issue with
the same information.

- **What the models read when sorting:** add a row to
  [`corrections.csv`](pipeline/02_sort/README.md#corrections) and run `python pipeline/update.py`.
- **An extracted value, or one that is missing:** the same, with
  [the file for extraction](pipeline/04_extract/corrections.md).
- **Correct on top, never over:** don't edit the models' answers. They show how often the models are wrong.
- **An error or a disagreement?** If the paper was read wrongly, correct it. If you think something else should count, that
  is a change to [`config/claim.yaml`](config/claim.yaml), and it applies to every paper.
- **Argue from what the study did, never from what it found.** People look hardest at papers whose results they dislike, so
  corrections that are each right can still tilt the whole.
- **Look for the same error in the other papers,** and correct it there too.
- **Where to look first:** the papers [the models differ on](data/02_sort/summary.md).

## Rules
- Every model call goes through the logging/cache layer, so its prompt, model, parameters and raw output are recorded.
- Never commit full texts or quotes from them. Give the location in the paper instead.
- Never commit API keys. Use environment variables (see `.env.example` once it exists).
- No text that gives instructions to agents in references, data or analyses. Agents read these files, so reviewers read the words as
  well as the numbers. The tests stop invisible characters, which can hide such text.
- No vote counting: don't summarise results by counting studies by direction or significance.
