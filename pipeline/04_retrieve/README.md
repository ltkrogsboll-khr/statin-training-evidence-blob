# 04 Full texts

**Status, 2026-12-29:** draft. Neither built nor run.

Finds the PDF of each paper that `full_text.select` in [`config/default.yaml`](../../config/default.yaml) picks: the direct
and provisionally direct ones, and those that screening could not sort because they have only a title.

- **Where from:** PubMed Central, then the journal if it is free there, then the author's library access.
- **PDF, not converted text,** since conversion can lose tables and figures. The published version is preferred to the author
  manuscript.
- **Never committed.** The files are in `data/raw/04_fulltext/`, which git ignores. The cache of model calls holds the file's
  hash in place of the PDF.
- **Not found** is recorded too. The study then stays included on its abstract.

`data/04_retrieve/fulltext.csv` has one row per reference:

| Column | Content |
|---|---|
| `reference` | its id |
| `outcome` | `retrieved` or `not_retrieved` |
| `source` | the address it came from, or `library access` |
| `version` | `published` or `author manuscript` |
| `sha256` | hash of the file |
| `supplement` | `none found`, `have it`, `exists but missing` or `unknown` |
| `date` | when |
