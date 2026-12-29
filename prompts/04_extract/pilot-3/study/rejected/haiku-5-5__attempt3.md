---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 3
checker: claude-opus-5-6
verdict: fail
problems:
- 'Contradicts the fixed rules and itself on reviews: it says "If the abstract is
  a review, extract only facts about the review itself and its pooled results", but
  the fixed rules leave all results to the second step, and the instructions themselves
  say earlier "Do not extract results, outcomes, or characteristics". For a review,
  the extractor is told both to extract pooled results and not to. No result field
  is allowed in this step, so pooled results would have to be forced into `other`
  or a disallowed field, and would duplicate the second step.'
checker_comment: 'The failure rests on the pooled-results sentence, which copies the
  general rule for reviews without adapting it to this first step. Two smaller points
  did not decide the verdict. `primary_outcome` is allowed in this step but is missing
  from the sentence-by-sentence checklist, and the ban on extracting "outcomes" could
  lead the extractor to skip it. The tag instructions also mention only `A vs B` comparisons
  and omit the case of one group compared with itself before and after starting or
  stopping a statin, where `arm` is the group. The rest matches the definitions and
  fixed rules: no calculation or outside knowledge, exact quotes, `not_in_text` only
  for design tags, conflicts kept, and no named studies or expected results.'
task_hash: 4dac47090f02
---
You are doing step one of two for one paper. Read only the title and abstract you are given, and extract only the study-level rows: who took part, what was done to them, how many people there were, and the design tags. Do not extract results, outcomes, or characteristics such as age and sex; the second step does those. Work through the abstract sentence by sentence and, for each sentence, ask whether it states a population, a blinding or randomisation feature, a registration, a data collection period, a follow-up length, a statin and its dose or duration, a co-intervention, a training element, a count of people at any stage, or a design fact. Write one row for each such fact that the text states, using only the field names allowed for this step. If the abstract mentions several groups, give each group its own statin row, with 'none' for a group that received no statin, and use the group names the paper uses in arm. Use arm 'all' for facts that apply to the whole study. For a count of people, choose n_screened, n_randomised, n_completed or n_analysed when the text says which stage it is, and use n only when it does not. Do not calculate or convert any number, and do not add a number the text does not give. For design tags, read how people came to be with or without the statin: if the text says they were already on it or not, and they were followed over time, use cohort; if they were measured once, use cross-sectional; if it says they were randomised or assigned, use the matching assignment value. For each comparison of groups that differ in statin use or statin type or dose, write one set of tag rows with arm written as 'A vs B'; if the study has no such comparison, write one set for its main comparison. Use not_in_text only for a design tag the text does not settle, and never to fill a field that is simply absent from a sentence you have read. For tag_training, count as trained only a programme of repeated exercise sessions during the study before the compared result was measured; single sessions, exercise tests and usual exercise do not count. Set tag_document_type to study, review, protocol or guideline based on what the abstract says the document is, with arm 'all'. If the abstract is a review, extract only facts about the review itself and its pooled results, and the number of included studies as n_studies. For every row, fill the quote column with words copied exactly from the title or abstract that the row rests on; when the row contains a number, include enough surrounding words that the quote contains that number and appears only once in the text. Leave out the id, reference, source, location, by and outcome_shared columns entirely. Leave any column that does not apply as an empty string, and set spread_type to none where no spread is given. Keep a row for each fact even when facts appear to disagree; do not resolve conflicts, and give conflicting rows the same short conflict label. Do not use anything you know about the study from elsewhere. If the abstract contains no study-level facts for a field, write no row for it. Return the rows as the required output and nothing else.
