# Rules: how studies are sorted

These rules sort the studies for any claim about whether an exposure changes an outcome under some condition. What they
are filled in with for this claim is in [`config/claim.yaml`](config/claim.yaml), and the code that applies them is
[`pipeline/lib/directness.py`](pipeline/lib/directness.py).

Models describe each study in fixed categories. They are not told the claim and don't judge relevance. The settings
mark each category as `target`, `partly`, `accepted` (a substitute) or `off` (out of scope), and code sorts the study
from the marks.

1. **A study must have the exposure.** Otherwise it is out of scope.
2. **Four elements are marked:** population, condition, comparison and outcome. The condition is what the population was
   doing or had, so the tables show it as part of the population. A study with an element out of
   scope is itself out of scope. The exception: if everything else is the target and only the outcome is missing or out
   of scope, it is *provisionally direct*, because abstracts leave outcomes out. The full text decides.
3. **All four target is *direct*.** Any `partly` or `accepted` makes it *indirect*.
4. **The groups must differ only in the exposure:** no other treatment or programme that only one of them got. Ordinary
   differences between people who chose or were prescribed the exposure and people who weren't don't count here; they
   belong to risk of bias. A comparison that fails is *listed separately*.
5. **When in doubt, the higher tier.** "Unclear" never puts a study out of scope, and neither does disagreement
   between the models. If everything else is the target, an element that is unclear makes the study provisionally direct.
6. **At screening, the comparison closest to the target decides,** and with it how much is extracted. The outcome is out of
   scope only if all the study's outcomes are. At extraction, each comparison and outcome is sorted separately.
7. **Papers without their own data** (reviews, letters, comments, protocols, guidelines) are kept apart and used to find
   missed studies.

*Out of scope* is what other reviews call excluded. The study stays in the collection with its description and the reason,
but nothing is extracted from it. It says what we chose to count, not what the study is worth.

A title without an abstract says too little to sort a study. It can put one out of scope only for lacking the
exposure or for its population; otherwise the study is *unresolved* until its text is found.

## Combining the answers
Each model's answers are combined first: the mark that more than half of them give, otherwise unclear. Then the models:

| Models say | Result |
|---|---|
| the same | that |
| different marks | the higher one: target, partly, accepted, out of scope |
| a mark and unclear | the mark, except that out of scope becomes unclear |
| the groups differ in more than the exposure, no own data, or no exposure | only if every model says so |

Where the models differ is recorded for each study.

## Where this comes from
The tiers are inspired by GRADE's concept of indirectness (Guyatt 2025, Core GRADE 5,
[doi 10.1136/bmj-2024-083865](https://doi.org/10.1136/bmj-2024-083865)). GRADE uses it to rate the certainty of a body
of evidence; here it selects studies and decides how much is extracted from them. The condition element and the lists of
accepted substitutes are our additions. **Direct does not mean good evidence:** a direct study can be small or badly
biased.
