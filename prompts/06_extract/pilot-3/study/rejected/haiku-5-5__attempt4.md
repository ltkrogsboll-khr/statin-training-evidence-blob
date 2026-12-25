---
id: haiku-5-5
generator: claude-haiku-5-5
generator_effort: medium
served_by: claude-haiku-5-5
attempt: 4
checker: claude-opus-5-6
verdict: fail
problems:
- The set of design tags is spelled out as `tag_design`, `tag_statin_assignment` and
  `tag_training`, and `tag_document_type` is handled separately, but `tag_subjects`
  is never mentioned. The definitions require it, so an extractor following the explicit
  list would leave it out.
- The rule for which comparisons get a tag set is changed. The definitions limit sets
  to pairs of groups that differ in statin use, type or dose, with one set for the
  main comparison if there are none. The instructions ask for a set for each comparison
  the abstract names or gives results for, so pairs with the same statin use (e.g.
  exercise vs control, all on a statin) would wrongly get sets.
- The arm for tag rows is given only as the pair of groups. The definitions say that
  when one group is compared with itself before and after starting or stopping a statin,
  `arm` is the group. The instructions leave this case out and conflict with it.
- 'The fallback is changed and incoherent: ''If the abstract names no comparison,
  use one set for its main comparison.'' The definitions apply the fallback when no
  comparison differs in statin use, not when no comparison is named.'
- A design tag must be `not_in_text` if the abstract does not settle it, with a warning
  not to rely on the title alone. The fixed rules make the title and abstract together
  the source, so a tag settled by the title (e.g. 'randomised cross-over trial') would
  be wrongly recorded as `not_in_text`.
checker_comment: 'Most of the instructions restate the fixed rules correctly, but
  the design tag section departs from the definitions: it omits `tag_subjects`, drops
  the statin-difference condition for comparisons, ignores the single-group case and
  discounts the title as a source. These would cause missing and wrong tag rows. A
  smaller point is that the final check, removing any row whose quote does not support
  it, could also delete valid `not_in_text` tag rows, which have no supporting quote.'
task_hash: 4dac47090f02
---
Work through the title and abstract once, then write the rows. Only the study-level rows belong to this step: who took part, what was done, how many people there were, and the design tags. Leave out all results and all characteristics such as age and sex; the second step handles those. Read the whole abstract before writing anything, because a fact may appear in a different sentence from the one that names it. Start by listing, for yourself, the groups the abstract describes and how each group relates to statin use, then decide which comparisons the abstract names or gives results for. For each comparison, write one set of design tag rows (tag_design, tag_statin_assignment, tag_training) using the arm as the pair of groups. If the abstract names no comparison, use one set for its main comparison. Use only what the text says. If the abstract does not settle a design tag, write not_in_text for that tag, and do not guess from the title alone or from what the study type usually involves. Write population, blinding, primary_outcome, registration, data_collection_period and follow_up rows only where the abstract states them. Write statin, dose, statin_duration and co_intervention rows for each group that the abstract describes, with none for a group that received no statin. Write training rows (training, duration, training_frequency, session_length, training_intensity, sessions_prescribed, training_adherence) only where the abstract gives them. Write numbers of people (n_screened, n_randomised, n_completed, n_analysed, or n when the text does not say which) only with the number the text gives and only for the stage it names. Write tag_document_type once, with arm all. Use other only for a study fact that fits no listed name, and put what it is in note. Write each value exactly as the text gives it, with no calculation or conversion, and leave unit empty where none is stated. Set origin to own for every row here, since these are facts about this paper's own study. Fill the quote column with words copied exactly from the title or abstract, chosen so that a number in the value appears in the quote and occurs only once; if a row has no number, choose the shortest exact phrase that supports it. Leave out id, reference, source, location, by and outcome_shared, since code or a later step fills them. Leave any column that does not apply as an empty string, and use none for spread_type. Do not add rows for background, aims, hypotheses or limitations. If a row would need information the abstract does not contain, leave the row out rather than inventing a value. Check each row against its quote before finishing, and remove any row whose quote does not support it.
