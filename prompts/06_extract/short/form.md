Fill in the form below from the title and abstract of one paper. It asks what was compared and what was found about one
treatment: {exposure}. {exposure_means} Use only the text, not what you may know about the study.

## The form
**`subjects`**, one entry for each kind, such as an animal and a cell line:
- `population`: {population}
- `description`: species and strain, disease or cell type, in the paper's words

A cell line counts as the tissue it stands for, both here and in `tissue` below.

**`groups`**, one entry for each group, or period in a cross-over, that is in a comparison below:
- `name`: as in the paper, or a short name if it has none
- `exposure`: which {exposure}, or `none`
- `dose`: the dose or concentration with its unit
- `duration`: how long they had it
- `n`: the number of people, animals or samples
- `programme`: the {condition_name} they did and for how long, or `none`

**`comparisons`**, one entry for each pair of groups that differ only in the {exposure}:
- `with_group`, `without_group`: the names of the two groups. For two kinds or doses of {exposure}: the one named first, or
  the higher dose, is `with_group`. For before and after, which is only for a study with no other group: the same name
  twice
- `population`: one of the categories above
- `condition`: {condition}
- `comparison`: {comparison}
- `design`: how the study was built. `laboratory experiment` is for cells and tissue. `experiment, randomisation not stated`
  is for animals or people put into groups by the researchers when the text doesn't say how
- `assignment`: how they came to have the {exposure} or not. `already on it or not`: decided outside the study.
  `assigned without randomisation`: the text says so, or everyone in the study was given it. `assigned, method not
  stated`: put into groups, but the text doesn't say how. Always this one for cells and tissue

**`results`**, one entry for each comparison, outcome and time:
- `comparison_number`: which comparison, 1 for the first
- `outcome`: what was measured, in the paper's words
- `category`: {outcome}
- `tissue`: where it was measured. `whole body` is for measurements on the person or animal as a whole, with
  `during exercise` if that is when they were made
- `time`: `before`, `after`, `change`, `single` (measured once), or the paper's own words, such as `3 months`
- `value_with`, `value_without`, `unit`: the level in each group. If a group's level is given both before and after, make
  one entry with the time `before` and one with `after`, also when the other group's level is not given
- `spread_with`, `spread_without`, `spread_type`: the spread. The type is `not stated` unless the text names it; a bare ±
  does not. `none` if there is no spread
- `difference`, `difference_kind`: the difference as reported. Minus means lower with the {exposure}, also when only a word
  says so. For a change within one group, minus means a fall
- `p`: the p-value as reported
- `applies_to`: what `difference` and `p` are about. `between the groups` only if the text compares the two groups with
  each other. A change from before to after in one group is `change in with_group` or `change in without_group`, also
  when the text says that the other group did not change. If the text gives more than one of these, make an entry for
  each. For a before and after comparison: `change in with_group`
- `in_words`: what the paper says it found, in a few neutral words

Each `quote` is the words the entry rests on, copied exactly from the title or abstract, with every number the entry gives.
If the words stand in different places, put ` ... ` between the pieces and change nothing else.
Leave out what the text doesn't say: use an empty string, or `unclear` for a category. Nothing is calculated or converted.

## Rules
1. **The two groups differ only in the {exposure}.** If one of them also got something else, such as another drug or an
   antidote, or the other group got another drug instead, leave the pair out. The same goes for before and after, if
   {condition_name} or something else was started together with the {exposure}. In a study of an antidote, compare {exposure} alone with no {exposure}.
2. **Groups with and without {condition_name} are separate comparisons,** and so are strains, cell types and kinds of
   {exposure}, if the text gives a result for each.
3. **Doses are separate comparisons only if the text gives a result for each.** Otherwise one comparison, with all the
   doses in `dose`.
4. **The untreated control is often not mentioned.** If the text says that the {exposure} lowered, raised or did not change
   something in animals, cells or tissue, the comparison is with no {exposure}, unless it says otherwise. That also holds
   when two kinds are described side by side: each against none. The two against each other is a comparison only if the
   text compares them.
5. **Every result in the listed categories gets an entry,** not only the main one, also when no difference was found. Leave
   out all other outcomes.
6. **A result is about the {exposure}.** An effect of {condition_name} alone, or of an antidote, is not a result here.
   But if the text says that such an effect was the same with and without the {exposure}, or independent of it, that is a
   result about the {exposure}: no difference, for each comparison it covers. If it says that the {exposure} had less effect
   in one group than in another, both comparisons have a result.
7. **Only what the paper itself found.** Not background, aims, explanations or the authors' conclusion, unless the
   conclusion holds a result given nowhere else.
8. **If nothing fits, leave the lists empty.** That is a valid answer, for example when an outcome was only used to divide
   people into groups.
