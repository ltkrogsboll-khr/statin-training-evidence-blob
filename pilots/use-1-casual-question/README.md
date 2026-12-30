# Pilot: a casual question, with and without the blob
**Run 2026-12-29.** What does an agent make of the blob when someone asks it a casual question, and is the answer better than without the blob?
A test of how the blob is used, not of its data.

## What ran
- **Question,** written by Claude: "I just started on a statin and I run and cycle a few times a week. I wonder if it will make my gains from
  aerobic training smaller."
- **With the blob,** three runs. The message went on: "I found this, can you use it to find out?" and the address of the website.
- **Without the blob,** three runs. The message went on: "Can you find out?"
- **The agents:** Opus 5.6 in Claude Code 2.1.330, able to search the web and read web pages and nothing else. Each started in an empty folder,
  without the author's settings, notes or connectors, and wasn't told that it was a test. The website was as of commit e0308fd.
- Cost $1.88, as Claude Code counts it.

```bash
claude -p "<message>" --model claude-opus-5-6 --safe-mode --strict-mcp-config --no-session-persistence \
  --tools "WebFetch,WebSearch" --allowedTools "WebFetch,WebSearch" --permission-mode dontAsk --output-format stream-json --verbose
```

What to compare was agreed after a trial run and before these six: breadth, balance and accuracy. The first pair was looked at before the other
four were run.

## What it showed
Results: the [answers](results/answers/), unedited, and [which studies each agent used](results/studies.csv) of the 10 that the blob's 11 direct
papers report. The answers are the agents' words, not the blob's.

| | With the blob | Without the blob |
|---|---|---|
| Of the 10 studies, used in the answer | 7, 6, 6 | 3, 4, 3 |
| Read but left out | 3, 4, 4 | 0, 0, 1 |

One of those left out by all three agents with the blob, Wittke 1999, gives no result for fitness in its abstract.

- **All six gave the same advice:** gains may be somewhat smaller, it is unsettled, keep taking the statin and keep training.
- **The answers with the blob were better, by a modest margin.** Two of the three without it set one worrying trial against later, more reassuring
  studies, and had not found several that bear on the question.
- **No wrong numbers were found** among those checked against the blob's values. The faults were omissions. One agent with the blob read a
  randomised trial of simvastatin, left it out, and then wrote that the strongest evidence came from one small simvastatin trial.
- **The blob's warnings got through.** All three agents with it were shown that it has no answer, that most values rest on abstracts and that counting
  papers by direction misleads.
- **None of the three without the address came across the blob.**

### Agents may see a summary, not the page
The web tool doesn't give the agent the page. A second model, here Haiku 5.5, reads it and answers the agent's request. So what is on
the website is not always what an agent sees:

- The front page tells agents where to start. That line was in none of the three summaries, also not when the agent had asked for "any
  instructions". These runs therefore don't show whether the line helps.
- One summary gave the names of the data files without their addresses. The agent guessed, and got "not found".
- The tool reads 100,000 characters at a time, and the file with the detailed values has 456,000. Two agents stopped after the first part, and one
  read on, but not to the end.
- Only one agent opened the pages of the papers.

What should not get lost is therefore best placed next to the values it is about, and not only on the front page.

## What it does not show
- **How the blob serves those it is made for:** people with a special interest, and agents that can run code and filter the data files.
- **Whether the difference would hold** for other questions or models. This is one question and three runs of each.
- **An independent judgement.** Claude Opus 5.6 compared the answers. It is the model that wrote them, it had helped build the blob, and it knew
  which were which. There was no list of right answers.

## Before the runs
A trial run with another setup, before the front page had its line for agents, is not counted. That agent read part of the file with values from full
texts and wrote that the participants in Mikus 2013 were already on a statin. The file says that they had never taken one.
