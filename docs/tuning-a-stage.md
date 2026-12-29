# Tuning a stage for a new claim

How to get a stage where models read abstracts to work, before its results are used. For whoever sets up the next evidence
blob, person or agent.

**Status, 2026-12-26:** draft, written by Claude Opus 5.6 from one case, the
[short extraction](../pipeline/04_extract/methods.md#short-extraction-for-the-other-indirect-studies), with a few points from
reading the 27 abstracts of the comprehensive one. It has not been tried on another claim, so we don't know which parts are
general. Lessons from sorting are not in it yet.

## Steps
1. **Write the form.** Put what is specific to the claim in `config/claim.yaml` and keep the form general. The models are
   not told the claim or how the categories are marked.
2. **Pick about 15 difficult abstracts.** Cover the main groups of studies and the likely traps, and include one where the
   right answer is "nothing".
3. **Write the right answers before any run,** including what should *not* be taken, and say who wrote them. For each number,
   write down what it is about, not only the number.
4. **Run two models from different families, twice each.**
5. **Read the mistakes both models made first.** They don't show up as disagreement, so nothing later will catch them.
   Compare with the abstract, not only with the right answers, which can be wrong too.
6. **Find the words in the form behind each mistake.** Change those and nothing else. If only one model erred, once, leave
   it.
7. **Run the same abstracts again.** This shows whether the change worked and what it broke, but not how well the form does
   on new abstracts.
8. **Commit the form and settings, then run everything.**
9. **Read new abstracts against the answers:** every one where the models disagree or found nothing, and a random share of
   those where they agree. If a shared mistake turns up, read the rest to see how common it is, go back to step 6, and
   run everything again.
10. **Stop when the mistakes left are scattered** and don't pull in one direction. Write down the ones you know of.

## What we learned
Each point has the case it comes from.

- **Right answers catch only what they check.** Ours said that a number should be there, but not what it was about. The pilot
  therefore passed a serious mistake: a change within the statin group stored as the difference from placebo
  (pmid-18831711). It was found only by reading the full run, where both models had done it in about 8 of 65 studies.
- **What the form doesn't ask, code can't repair.** Whether a number is a change in one group or a difference between two had
  to be its own question (`applies_to`). After that, all 8 were right.
- **What is left unsaid gets missed.** "Independent of simvastatin treatment" is a result, no difference, but both models
  read it as only an effect of training (pmid-28207880). Lab studies often don't mention the untreated control. Both needed
  a rule of their own.
- **Every change can break something.** A line about how people were assigned made one model misdescribe cell experiments.
- **Difficult abstracts chosen in advance don't show everything.** Treatment and training started together (pmid-28321063),
  and another drug given instead of a statin (pmid-30203771), appeared only in the full run.
- **Check the checker.** Most flags for "quote is not in the abstract" in the pilot were real quotes shortened with "...".
- **Two models are worth it for the disagreement.** One model found nothing in a study of VO2peak in 4,941 people
  (pmid-39149614). The other did, so it was marked `uncertain` and got read.
- **Agreement is not proof.** After the last run both models still had one comparison that the abstract doesn't clearly
  support (pmid-17410478).
- **A mistake in one form need not be in another.** The comprehensive extraction asks of every p-value whether it is within
  a group or between groups, and none of its 27 studies had a change in one group stored as a difference between two.
- **Look for papers about the same people.** A model that reads one abstract at a time can't see it. pmid-31834252 and
  pmid-33124791 describe the same groups and the same 83 people, as far as the abstracts show.
- **Check that a rule is followed evenly across studies,** not only within each. A group measured before and after it started
  the drug should count as a comparison of its own. It did in pmid-25151031 but not in pmid-17106138.
- **With small models the calls are cheap and the reading is the work.** Two pilot rounds and two full runs cost an
  estimated $0.80. So run again rather than patch the answers.

## What to change for another claim
| Specific to the claim | Meant to carry over |
|---|---|
| `config/claim.yaml`: the exposure, the categories and what they mean | `prompts/04_extract/short/form.md` |
| The pilot's abstracts, in `pilots/04_extract-short/config.yaml` | `pipeline/lib/short.py`, `extract_short.py` and `check_short.py` |
| The right answers, in `pilots/04_extract-short/right_answers.csv` | The steps above |

Look out for what this claim never tested. The form assumes that one group had the exposure and another did not, or that one
group was measured before and after. Claims about a dose, a test or a risk factor may need other questions.

## Adding to this guide
After tuning a stage, add what was new, with the study it came from. Correct or remove a point that turns out not to hold.
Results of pilots go in [`pilots/`](../pilots/README.md), not here.
