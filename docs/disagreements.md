# Where the author and the agents disagree

The blob is built by the author together with LLM agents, and they don't always agree. When the author decides
against an agent's advice on something that matters for the method, both views are written down here, with the
author's decision. Neither side is assumed to be right; some of these are open questions the project itself may answer.

Newest entries at the bottom.

**1. Checking accuracy against an outside reference (2026-12-20).**
*Author:* no human-labelled validation and no comparison with values extracted by others. Varying models, prompts,
repeats and combining rules is enough to see the truth, and LLMs with that much redundancy check better than humans
do. Errors that remain will show up downstream and in the open.
*Agent (Claude):* agreed that routine human re-checking isn't needed. Disagreed that variation alone is enough: an
error every model and prompt makes in the same way produces no disagreement, so it can't be seen from inside the
system. It suggested comparing results with independent data (for example, the trials in published reviews, or
values other reviewers extracted) as a cheap outside check, and noted that without one the review can't measure
whether human validation is needed, only wait for errors to be found.
*Decision:* no outside reference. Revisit if readers or later stages turn up errors.

**2. Quotes from full texts (2026-12-23).**
*Author:* don't publish them. Extraction will mostly be right, anyone who disputes a value probably has the paper and
can correct it, and the repository should not become a place for sharing articles.
*Agent (Claude):* agreed for numbers, where a location is enough. For descriptions that rest on wording, a short quote
would let readers without access to a paywalled paper check them.
*Decision:* no quotes from full texts. Locations and reasons are public; quotes stay in the author's cache.
