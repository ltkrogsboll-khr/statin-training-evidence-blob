# Contributing

This evidence blob is meant to be forked, rerun and argued with.

## Ways to contribute
- **Report an error** (a missed study, a wrong extracted value, a bad judgement): open an issue with the record id and
  the source passage. Fixes go through the pipeline (a prompt, rule or code change), not by editing output files by hand.
- **Add a reference**: `python pipeline/references.py add` with a PMID, DOI or link and how you found it, then open a
  pull request.
- **Propose a variant**: add `config/<your-variant>.yaml` (and prompts or code if needed) on a branch and open a pull
  request, or keep it on your fork. Variants are run and shown in the specification curve, labelled by who proposed them.
- **Add a search**: a new source or query in `pipeline/01_search/`, with its date and the exact query string.

## Rules
- Every model call goes through the logging/cache layer, so its prompt, model, parameters and raw output are recorded.
- Never commit full-text PDFs or other copyrighted text beyond short quotes used as evidence for a judgement.
- Never commit API keys. Use environment variables (see `.env.example` once it exists).
- No vote counting: don't summarise results by counting studies by direction or significance.
