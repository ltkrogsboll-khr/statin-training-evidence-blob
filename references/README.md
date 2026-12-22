# References

One YAML file per reference. References can be added at any time and by any route; each stays in its file and collects
results as steps are done. Code writes the files (`pipeline/references.py`, commands at the top of that file); models
never do.

| Field | What it holds |
|---|---|
| `id` | same as the file name: `pmid-…`, otherwise `doi-…` or `url-…` |
| `pmid`, `doi`, `url` | at least one; also used to spot duplicates |
| `title`, `authors`, `year`, `journal` | as in the source |
| `abstract` | the best version only, with its source and date. `"none"` = it has no abstract; field missing = not found yet |
| `found_by` | one line per route: date, `database` or `other`, and how. The first line is how it came in; later lines are where it turned up again |
| `steps` | the latest result of each step: outcome, date, by whom or what, reason. Screening also has each model's answer counts |
| `study` | shared by all reports of one study |

| Step | Outcomes |
|---|---|
| `screening` | `forward`, `exclude`, `skipped` |
| `fulltext` | `retrieved`, `not_retrieved`, `skipped` |
| `eligibility` | `include`, `exclude`, `review` (used for citation searching) |

- **Best abstract:** PubMed's if it has the paper, otherwise the publisher's.
- **Skipping a step** is allowed with a reason, and shows in the flow diagram.
- **Due again:** if the title, the abstract or the screening settings change, the reference is waiting for screening
  again. A decision recorded by hand stands until the text changes.
- **History:** git keeps every earlier version of a file.
