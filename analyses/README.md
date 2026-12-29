# Analyses

What people have made of the data. Each folder is one analysis, signed by whoever made it. None speaks for the blob, and
the evidence stays the same whatever they conclude. The [website](https://ltkrogsboll-khr.github.io/statin-training-evidence-blob/#analyses)
lists them.

## Add yours
Open a pull request with a folder `analyses/<short-name>/` that holds:

- **`analysis.yaml`**: who made it and what you chose, as below.
- **`README.md`**: what you did, what you found and what it can't show.
- **Everything needed to redo it**: code, or the prompts and models if an agent did the work.

```yaml
title: Trials that randomised the statin, VO2max only   # what it looks at, not what it found
by: Your name
models: [claude-opus-5-6]                               # empty, [], if no model was used
date: 2026-12-29
data: bd328ec                                           # the commit of this repository you used
choices:                                                # what someone else could have done differently, and why you did it
  studies: Only comparisons where the statin was randomised, because users and non-users differ in other ways.
  outcomes: VO2max measured by gas analysis, because treadmill time also depends on effort and pain.
  measure: Difference in change between groups, in ml/kg/min.
  weight: Each study described by itself, since they are too few and too different to pool.
```

Under `choices`, use the names that fit your analysis. Two people who disagree can then compare their choices as well as
their conclusions.

## What is accepted
An analysis is accepted if it is complete, can be redone and follows the [rules](../CONTRIBUTING.md#rules). The author
doesn't have to agree with it. If it rests on abstracts, it must say so. Errors in the data are
[corrected](../CONTRIBUTING.md#correcting-an-error) in the data, not in an analysis.
