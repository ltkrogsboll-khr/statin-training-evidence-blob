# Contributing

This evidence blob is meant to be forked, rerun and argued with.

## Ways to contribute
- **Use the data**: make your own tables, analyses and conclusions, with your own agent if you like, on a branch or
  fork.
- **Correct an error** (a wrong extracted value, a bad judgement): open a pull request, or an issue, with the reference
  id, the reason and where in the paper it is found. How corrections are handled:
  [`METHODS.md`](METHODS.md) section 6.
- **Add a reference**: `python pipeline/references.py add` with a PMID, DOI or link and how you found it, then open a
  pull request.
- **Propose a variant**: add `config/<your-variant>.yaml` (and prompts or code if needed) on a branch and open a pull
  request, or keep it on your fork. Variants are run and shown alongside the others, labelled by who proposed them.
- **Add a search**: a new source or query in `pipeline/01_search/`, with its date and the exact query string.

## Rules
- Every model call goes through the logging/cache layer, so its prompt, model, parameters and raw output are recorded.
- Never commit full texts or quotes from them. Give the location in the paper instead.
- Never commit API keys. Use environment variables (see `.env.example` once it exists).
- No vote counting: don't summarise results by counting studies by direction or significance.
