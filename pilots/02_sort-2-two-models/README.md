# Pilot: title/abstract screening with two models

**Submitted 2026-12-22, collected 2026-12-23.** GPT-6 Luna on the same 56 records and 18 prompts, once each (1,008 answers, $0.13), next to
Haiku's first repeat in the [first pilot](../02_sort-1/README.md), whose prompts it uses. Settings: [`config.yaml`](config.yaml). Results:
[`summary.md`](results/summary.md), [`decisions.csv`](results/decisions.csv) and
[`combined.csv`](results/combined.csv).

![The shape of the screening: every record, one panel per model](results/screening.svg)

![Close-up of the unresolved records and their nearest neighbours](results/screening_closeup.svg)

*Drawn by [`figure.py`](../../pipeline/02_sort/figure.py) from `combined.csv`.*

- **Correction, 2026-12-23:** two papers without an abstract (PMID 24657681 and 26126054) had the words "No abstract in
  PubMed" in the abstract column and were treated as if they had one. By the rule, a title alone is unresolved, so the
  right counts are 45 clear includes and 11 unresolved. The result files, the figures and the counts below are as run.
- 47 records are clear includes, 9 are [unresolved](results/summary.md#unresolved) and none is
  excluded. One of the 9 is unresolved only because it has no abstract.
- The models show doubt differently: Haiku answers unsure (11%, Luna 3%), Luna excludes (7%, Haiku 3%).
- Changing the model changes an answer about as often as changing the prompt (16% of pairs, against 14% for framing and
  13% for generator). Luna was asked once per prompt, so its own noise is not known.
- The models' majorities point opposite ways on one record, lovastatin and muscle damage after a single bout of
  exercise: Haiku sends it on, Luna excludes it.
- This sample has no clear negatives either, so rejection of irrelevant records is still untested.
