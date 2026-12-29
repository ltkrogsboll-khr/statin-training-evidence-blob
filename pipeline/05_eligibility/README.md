# 05 Eligibility on the full text

**Status, 2026-12-29:** draft. Neither built nor run.

Sorts the papers that the abstract could not settle, now from the full text: the provisionally direct ones, and those with
only a title. Direct ones go straight to extraction, which records the same four elements, so one that isn't direct after all
shows there. The questions are those of [screening](../03_screen_tiab/README.md), built from
[`config/claim.yaml`](../../config/claim.yaml), and the [rules](../../RULES.md) are the same. What differs:

- **Who reads:** the same two small models as at screening, three times each with
  [one prompt](../../prompts/05_eligibility/reader.md) ([settings](../../config/default.yaml), `full_text`).
- **Missing now means missing.** An abstract can leave an outcome out, so at screening a study with no outcome in scope can
  still be provisionally direct. Here it is out of scope. A study is provisionally direct only if something is
  unclear.
- **Location, not quote,** is what is published for each answer.

| The full text says | Then |
|---|---|
| direct or provisionally direct | [extraction](../06_extract/methods.md#extraction-from-full-texts) |
| indirect | included as indirect, with the extraction from its abstract if it has one |
| listed separately, no own data or out of scope | as at screening |

`data/05_eligibility/answers.csv` has one row per paper, model and reading. The result goes in the reference's own file.
