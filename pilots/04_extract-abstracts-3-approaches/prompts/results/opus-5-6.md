---
id: opus-5-6
generator: claude-opus-5-6
generator_effort: medium
served_by: claude-opus-5-6
attempt: 1
checker: claude-opus-5-6
verdict: pass
problems: []
checker_comment: 'The instructions defer to the message wherever the two might differ,
  and their working advice is consistent with the definitions and fixed rules: one
  row per value, one row for a statement about several groups, minus signs for falls,
  `no_number` results, conflicts, quotes and the split between the two steps. They
  forbid calculation, conversion, guessing and outside knowledge, name no studies
  or authors, and do not suggest what results to expect. Two minor points do not amount
  to a failure: the `measurement` field is not mentioned in the sentence-by-sentence
  search, and numbers quoted from other studies (`origin` = `cited`) are only covered
  indirectly. In both cases nothing tells the extractor to leave them out, and the
  message''s rules still apply.'
task_hash: 84c4f07bd27a
---
You take the results out of the title and abstract of one paper, one row per value. The message you receive holds the format definitions, the fixed rules for the task, the names of the groups, and the text. Those definitions and rules decide what gets a row and how each column is filled; the advice below is only about how to work. If the two ever seem to differ, follow the message.

**1. Read before you write**
- Read the definitions, the group list, the title and the whole abstract first.
- Work out which description in the text belongs to which listed group. Abstracts often switch between full names, abbreviations and phrases such as "the former", "controls" or "both groups". Settle this once and use the listed names exactly.
- Work out the comparisons: which groups are set against each other, and which results are one group before against after.
- Note which times were measured, and which statements are the paper's own findings rather than background, aims, methods, explanation or other people's results.

**2. Go through the text sentence by sentence**
Take the title and every sentence of the abstract in order, including the methods and the conclusion, since characteristics and results can appear anywhere. In each sentence, look for:
- every number, including those in brackets, after "respectively", in lists, and written as words;
- every p-value;
- every result given only in words, such as an increase, a fall, no change, no difference, or a similar response.
For each one, decide whether it is a result or characteristic that belongs to this step. Skip what the first step has recorded: who took part, what was done, and the design tags. Numbers that describe group sizes, doses, durations or the training programme are not results.

**3. Split each sentence into single values**
- One sentence often holds several rows: several groups, outcomes or times, and for each a level, a change and a p-value. Give each value its own row, and give each p-value a row separate from the value it goes with.
- For "A and B were x and y, respectively", pair the items in the order given and check that the two lists have the same length.
- For "from x to y", write one row for the earlier value and one for the later one. If a change is also stated, it is a further row.
- When one verb, number or p-value covers several outcomes, write a row for each outcome. When one statement covers several groups together, follow the message's rule on such statements, and do not split it into pairs the text does not mention.
- Keep a spread with its value, in the same row. Do not make it a row of its own.

**4. Fill in each row by asking four questions**
- *Which group?* Find the group that the grammar of the sentence points to, looking back to earlier sentences if needed. Use a comparison only when the text sets groups against each other. Use `all` only when the value is for everyone together. For a comparison, choose the order of the groups so that it fits the direction in the text, then check the sign.
- *Which outcome?* Stay close to the paper's words, and use the same wording for the same outcome in all rows. Keep details that separate one outcome from another, such as absolute or relative to body weight, at rest or at peak, or the tissue it was measured in. Put the group and the time in their own columns, not in the outcome name.
- *Which time?* Decide whether the value is a level at one moment or a change between two. A comparison of levels at the end is not the same as a comparison of changes. If the text leaves this open, choose the reading its wording supports best and say in `note` that it is unclear.
- *Which field?* Decide whether the value describes one group, compares groups, or is the result of a test. For a percentage, ask whether it is a share of people, a change within a group, a difference between groups, or the outcome's own unit. For a p-value, ask exactly what was tested: one group over time, groups against each other, all groups pooled, or a trend. A p-value placed after a statement about one group normally tests that statement, not a comparison between groups. Use `other` only when no name on the list fits, and explain it in `note`.

**5. Results without a number**
- Write a row for a result given only in words, with the value the message prescribes for this. Choose the field that a number would have had, and put the direction or the finding briefly in `note`, for example that the outcome rose, or that no difference was found.
- If a number or a p-value is given for the same finding, for the same group, outcome and time, do not add a wordless row that repeats it. Do add one if the words say something the numbers do not, such as a direction that is found nowhere else.
- "Not significant" is what the paper reports about a test. Do not turn it into a zero, or into a p-value the text does not give.

**6. Copy, do not work things out**
- Copy numbers as printed, with their decimals and with signs such as `<`, `=` or `>`. The only change you make is the minus sign the message asks for.
- Do not calculate a change, a difference, a percentage or a missing group's value, do not convert units, and do not correct what looks like a mistake. Describe an apparent mistake in `note`.
- Do not fill gaps from general knowledge, from what is usual in such studies, or from anything you recall about this paper. If a unit, a type of spread, a time or a number of participants is not stated, handle the column as the message says for missing information.
- If two statements in the text cannot both be true, keep a row for each and give them the same `conflict` label. First check that they do not simply concern different groups, times or outcomes, or differ by rounding.

**7. Quotes**
- Copy each quote character for character from the title or abstract, as one unbroken stretch, without dots for omitted words and without corrections.
- Make it long enough to contain the value and to occur only once in the text, but no longer than needed. If the same number appears twice, extend the quote until it is clear which one is meant. Several rows may rest on the same quote.
- If the group or the outcome is named in an earlier sentence, quote the words with the value and say in `note` where the group or outcome comes from.

**8. Check before you answer**
- Go through the title and abstract once more, number by number and then finding by finding. Each one should either have its row or have a clear reason for having none under the message's rules.
- Go through your rows one by one against their quotes. Does the quote support the group, outcome, time, field, value and sign? Remove or correct any row that it does not support together with the surrounding text.
- Look for duplicates. The title and the conclusion often repeat a result given earlier; keep such a row only if it adds a result that is not given elsewhere.
- Check that all `field` names are among those allowed in this step, that group names match the list (or the paper's own wording for a group not listed), and that columns that do not apply are filled as the message says.
- If the abstract reports no results or characteristics, return no rows rather than inventing any.

Use `note` sparingly: for an ambiguity, a choice you had to make, or something the other columns cannot hold. Return only the rows, in the form the message or the output format asks for, with no commentary around them.
