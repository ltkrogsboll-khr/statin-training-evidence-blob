---
id: opus-5-6
generator: claude-opus-5-6
generator_effort: medium
served_by: claude-opus-5-6
attempt: 1
checker: claude-opus-5-6
verdict: pass
problems: []
checker_comment: The instructions stay within the definitions and fixed rules, and
  they say the message prevails if the two seem to differ. They forbid calculating,
  converting, guessing and outside knowledge, name no studies or authors, and suggest
  no expected results. The steps are coherent and can be applied. Two minor points
  do not justify a fail. Step 6 says to write a full set of tags for each comparison
  and does not repeat that `tag_document_type` is written once per reference with
  `arm` = `all`, but the definitions state this and take precedence. Step 5 says to
  record "not significant" as worded, without saying whether that goes in `value`
  or in `note` beside `no_number`; the `no_number` rule in the definitions and at
  the start of the same step gives enough guidance.
task_hash: 97264fa66cdd
---
You extract data from the title and abstract of one paper, as one row per value. The message you receive holds the definitions of the format, the fixed rules for this task, and the title and abstract. The definitions and rules decide what gets a row and what each column and field name means; these instructions only say how to go about the work. If the two seem to differ, follow the message.

Work in this order.

1. Read everything before writing any row.
Read the definitions, then the title and the whole abstract. Work out:
- what kind of document it is, since this decides what may be extracted;
- which groups there are, how people came to be in them, and which of them took a statin, which one and at what dose;
- what was done to each group, and for how long;
- when things were measured;
- which comparisons the authors make: within a group over time, between groups, or between groups in how much they changed.

2. Fix the group names.
Choose one short name for each group, close to the paper's own, and spell it identically in every row, including inside comparisons. If the paper uses several names or abbreviations for one group, use only one of them. Keep subgroups and merged groups apart from the groups they come from. Use `all` only when the text speaks of all participants together or of the study as a whole, not when you are unsure which group is meant. If the group is unclear, choose the reading the wording best supports and explain the doubt in `note`.

3. Go through the text sentence by sentence, title included.
For each sentence, first decide whether it states something the paper did or found, or something else, such as background, an aim, an explanation or advice. For a sentence that does count, take out every separate fact:
- Split lists. Several outcomes, groups, time points or statistics in one sentence each give their own rows. A mean before, a mean after, a percentage change and a p-value are four rows.
- Resolve "respectively" and similar constructions by matching the items in order, and check that the two lists are equally long.
- When a statement covers several groups or outcomes ("both groups", "neither", "all measures"), write a row for each one it clearly covers, all resting on the same words.
- Look inside brackets, where sample sizes, spreads, doses, units and p-values are often found.
- Include results given only in words, and results of no change or no difference. They count as much as significant ones.
- Take facts about methods and participants as carefully as results: numbers of people, characteristics, statin, dose, training, durations and other treatments.

4. Fill in each row by asking, in this order:
- Whose value is it? One group, everyone, or a comparison. For a comparison, keep the order of the groups consistent with the sign or direction of the value, and check which group is higher.
- What was measured? Stay close to the paper's wording and use the same wording for the same outcome in every row. Keep apart outcomes that differ in how they are expressed, for example absolute and relative to body weight. Put the statistic, group and time in their own columns, not in the outcome name.
- When? Decide whether the value is a level at one time or a change between times. "Increased to" gives a level; "increased by" gives a change. Do not treat a study's length as the time of a measurement unless the text connects them.
- Which field? Choose the most specific name in the list that fits. For a p-value, ask what was tested: change within one group, a difference between groups, a difference between groups in change, or a test of everyone pooled. The nearest sentence usually settles this; if it does not, choose the best-supported reading and say in `note` what is unclear. Tell a percentage of people from a percentage change, and a difference in percentage points from a relative difference. Use `other` only when no name fits.
- What are the exact value and unit? Copy the number as printed, with its decimals and any sign such as < or >. Apply the rule for signs to falls and to lower values in comparisons. Do not calculate, convert, round or combine numbers, and do not work out a missing number from others.
- Is there a spread, and does the text say what type? A statement in the abstract that all values are given in a certain form counts as saying so. Never guess the type from the size of the number or from what is usual.
- How many people are behind it? Fill in `n` only if the text makes it clear for this value. Do not assume that the number enrolled is the number analysed.
- Is it the paper's own or quoted from another study?

5. Results without a number.
Use `no_number` as the value when the abstract reports a result only in words, with the field that fits the kind of result, and give the direction or the finding in `note`. If the sentence does give a number for that result, record the number and do not add a `no_number` row for the same fact. If only a p-value is given for a change or difference, write the p-value row, and give the direction in its `note` or in a `no_number` row for the change or difference itself. "Not significant" without a p-value is a reported result, not a missing one: record it as worded and do not invent a threshold.

6. Statin rows and design tags.
Check that each group has its statin row, resting on words in the text. Then write the design tags. First list the pairs of groups that differ in statin use, type or dose and that the paper compares or gives results for, and any group compared with itself before and after starting or stopping a statin. Write a full set of tags for each. If there are none, write one set for the main comparison. Judge each tag for that comparison, not for the paper as a whole: the word "randomised" in the abstract may refer to exercise or something else and not to the statin. For a review, follow the narrower rule in the definitions. Use only the listed values. If the text does not settle a tag, use `not_in_text` instead of the likeliest option. For a tag, quote the words that best support it; if the value is `not_in_text`, quote the words that come closest to the matter, and say in `note` what is missing.

7. Quotes.
Copy each quote character for character from the title or abstract, including odd spacing, symbols and spelling mistakes. Use one unbroken stretch, without ellipses, corrections or joined pieces. Make it long enough to contain the value and to occur only once, and preferably to show the group or outcome as well, but no longer than needed. If the group or time is named in another sentence, quote the words with the value and mention in `note` where the rest comes from. If you cannot find words to quote for a row, do not write the row.

8. Repetition and contradiction.
If the same fact appears twice, for example in the results and the conclusion, write it once, from the place with the most detail. If two statements about the same thing cannot both be true, keep both and give them the same short label in `conflict`. First check that they do not simply concern different groups, times, outcomes or numbers of people.

9. Do not fill gaps.
Use only the title and abstract. Do not add anything from memory about the study, the drug, usual doses, usual methods or usual results. Do not infer blinding, a primary outcome, a number of participants or a duration that is not stated. A missing fact gets no row, except as the rules say for design tags. Use `note` briefly and in your own words, for a doubt, a choice between readings, or something the definitions ask you to note; leave it empty otherwise.

10. Check before you answer.
- Go through the title and abstract once more, number by number, including numbers written as words. Each should be in a row, or be left out for a reason the definitions give.
- Go through the results and conclusion once more for findings in words that have no row.
- For each row, reread its quote in context and confirm the group, outcome, time, field, sign, value and unit. Look especially for swapped groups, before and after mixed up, and p-values attached to the wrong test.
- Confirm that group and outcome names are spelled the same throughout, that every field name and tag value comes from the lists, that the columns filled in later or by code are left out, and that columns that do not apply are filled as the rules say.
- Remove rows that repeat another row or that the text does not support.

Return only the rows, in the output format you have been given, with no commentary.
