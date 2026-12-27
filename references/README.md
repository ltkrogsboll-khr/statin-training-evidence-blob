# References

One YAML file per reference. References can be added at any time and by any route; each stays in its file and collects
results as steps are done. Code writes the files (`pipeline/references.py`, commands at the top of that file); models
never do.

| Field | What it holds |
|---|---|
| `id` | same as the file name: `pmid-…`, otherwise `doi-…` or `url-…` |
| `pmid`, `doi`, `url` | at least one; also used to spot duplicates |
| `title`, `authors`, `year`, `journal` | as in the source |
| `publication_types` | PubMed's labels, such as Letter or Comment |
| `abstract` | the best version only, with its source and date. `"none"` = it has no abstract; field missing = not found yet |
| `found_by` | one line per route: date, `database` or `other`, and how. The first line is how it came in; later lines are where it turned up again |
| `steps` | the latest result of each step: outcome, date, by whom or what, reason. Screening also has the four marks with what is behind them, tags, what the models differ on, how often each model gave each answer, and any [corrections](../pipeline/03_screen_tiab/README.md#corrections) |
| `study` | shared by all reports of one study |

| Step | Outcomes |
|---|---|
| `screening` | `direct`, `provisionally_direct`, `indirect`, `separate`, `no_own_data`, `unresolved`, `out_of_scope` ([the rules](../RULES.md)), `skipped`. Older versions have `include` and `exclude` |
| `fulltext` | `retrieved`, `not_retrieved`, `skipped` |
| `eligibility` | `include`, `out_of_scope`, `review` (used for citation searching) |

- **Best abstract:** PubMed's if it has the paper, otherwise the publisher's.
- **Included** means `include` at eligibility or, until that is decided, `direct`, `provisionally_direct` or `indirect` at
  screening. The first rests on the full text
  if it was retrieved, the second on the abstract. Recording a full text makes eligibility due again.
- **Skipping a step** is allowed with a reason, and shows in the flow diagram.
- **Due again:** if the title, the abstract or the screening settings change, the reference is waiting for screening
  again. A decision recorded by hand stands until the text changes.
- **History:** git keeps every earlier version of a file.
