# Pilots

Tests of the method, one folder each. Nothing here is the blob's own data, which is in [`data/`](../data/).

| Stage | Pilot | Question | What came of it |
|---|---|---|---|
| Sorting | [First](02_sort-1/README.md) | Does the machinery work, and what makes the answers vary? | Repeats varied least, so the blob's sorting has none |
| | [Two models](02_sort-2-two-models/README.md) | What does a second model add? | Changing the model changed answers about as often as changing the prompt |
| Extraction | [Draft](04_extract-draft/README.md) | What should the format be? | Later pilots built on it |
| | [Abstracts, iteration 1](04_extract-abstracts-1/README.md) | How much do models and prompts differ? | Opus 5.6, with one prompt |
| | [Abstracts, iteration 2](04_extract-abstracts-2/README.md) | Do clearer definitions help? | All three models got more right |
| | [Abstracts, three approaches](04_extract-abstracts-3-approaches/README.md) | Can cheap models do it with many readings, or with the task split? | One reading by Opus. Its prompt is the one used for the blob |
| | [Short form](04_extract-short/README.md) | Does the form for indirect studies work? | The form was reworded after round 1 |
| | [Full texts, first](04_extract-fulltext-1/README.md) | Is Fable worth twice the price of Opus? | Opus, checked by Luna |
| | [Full texts, second](04_extract-fulltext-2/README.md) | Do the settings for the blob work? | Its answers were used for the blob |
| Risk of bias | [Draft](05_risk_of_bias-draft/README.md) | What should the format be? | Not decided yet |
| Use | [A casual question](use-1-casual-question/README.md) | What does an agent make of the blob, and is the answer better than without it? | Sound answers that used more of the studies, with the same advice |

In each folder, as far as the pilot had them: `config.yaml` has the settings, `prompts/` the prompts that were tried, `right_answers*.csv` what was
expected and `results/` what came out. `records.csv` has the 56 records from the scoping collection that several pilots drew on. The code is in
[`pipeline/`](../pipeline/README.md), and lessons for other claims are in [`docs/tuning-a-stage.md`](../docs/tuning-a-stage.md).

The paid model answers are in `raw/`, which is not on GitHub. With them, `--config pilots/<pilot>/config.yaml` runs a pilot again without new calls,
as long as its prompts and the definitions are unchanged.
