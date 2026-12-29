# 04 Full texts

**Status, 2026-12-29:** draft. The PDFs are put in the folder by hand, and [`update.py`](../update.py) notes new ones in the list
below. `source`, `version` and `supplement` are filled in by hand.

Finds the PDF of each paper that `full_text.select` in [`config/default.yaml`](../../config/default.yaml) picks: the direct
and provisionally direct ones, and those that screening could not sort because they have only a title.

- **Where from:** PubMed Central, then the journal if it is free there, then the author's library access.
- **PDF, not converted text,** since conversion can lose tables and figures. The published version is preferred to the author
  manuscript.
- **One file per paper,** `<reference id>.pdf`, with any supplement added at the end (`pdfunite`). A file that changes after it has been
  read must be read and paid for again, so look for supplements first.
- **With a text layer.** A scan has to go through OCR first; the code refuses it otherwise.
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
