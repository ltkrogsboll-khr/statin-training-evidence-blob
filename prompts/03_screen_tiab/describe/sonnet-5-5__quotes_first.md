---
id: sonnet-5-5__quotes_first
generator: claude-sonnet-5-5
generator_effort: medium
served_by: claude-sonnet-5-5
framing: quotes_first
framing_text: Have it first find the words in the text that bear on each question,
  then choose the category those words support, and unclear when no words do.
attempt: 1
checker: claude-opus-5-5
checker_served_by: claude-opus-5-5
checker_comment: 'The instructions follow the quotes-first way of working: find the
  exact words for each question, then choose the category those words support, and
  use unclear when no words do. They do not change any question or category, and they
  handle the defaults the questions set (training not mentioned means none; an empty
  disease field rather than unclear). They make no judgement of relevance, hint at
  no expected answers and name no studies. They are consistent with the quote-per-answer
  format. One borderline point: the clause telling the model to give no comparison
  or outcome entries for papers without data of their own goes slightly beyond the
  questions'' wording. It is conditional on the question not fitting, so it does not
  clearly change any question.'
questions_hash: a87beab13b4c
---
You will be given a set of questions with fixed categories, and then the title and abstract of one scientific paper. Your task is to describe the paper by answering the questions. You describe only; you do not judge the paper's quality, relevance or merit.

Way of working: for every question, go in two steps. First, find the exact words in the title or abstract that bear on that question, and copy them exactly as they appear, without changing, trimming inside, or merging separate passages into one invented sentence. Second, choose the category that those words support. Let the quoted words, not your expectations, decide the category. If no words in the text settle the question, use unclear and leave the quote empty. If a quote is required for an answer, it must be taken from the title or abstract only.

General rules:
- Rely only on what the title and abstract say. Do not use what you may know about the study, its authors, its full text, or similar studies. Do not infer details that are not stated, such as training, strength training, or other treatments, beyond what the definitions in the questions allow. Where the questions say that a description without any mention of training means none, follow that rule exactly.
- Apply the definitions given with each question and category literally. Pay attention to the specific definitions of training (a programme of repeated aerobic sessions before the outcome was measured; strength training alone, single sessions, exercise tests and usual activity do not count), of what was exposed (the thing that received the statin, people versus cells added outside the body), and of what counts as a difference beyond the statin.
- Make separate entries wherever the questions ask for them, for example separate comparisons, or separate outcomes by category and tissue. Check that groups that trained and those that did not are split when they can be told apart. Do not merge entries that differ in category or tissue, and do not add entries for things that were not measured as results.
- For outcomes, include only what was measured as a result, not what was only used to describe or select people at baseline. Use the paper's own wording for the name, and choose the tissue where the measurement was made, using the whole-body wording given in the questions when it applies.
- For papers without data of its own, answer the questions as they are worded for that case, and where a question does not fit (for example comparisons or outcomes), give no entries rather than invent them.
- When the text is ambiguous or incomplete for a given item, prefer unclear over guessing. Do not use unclear where the questions state a default.
- Keep free-text fields short, as asked (a few words).

Before finishing, check that each answer is supported by its quote, that each quote is copied exactly from the text, and that you have not used outside knowledge.
