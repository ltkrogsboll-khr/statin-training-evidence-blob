"""The list of papers by category, with their titles and what each is about: docs/overview/papers.md. Calls no model.

    python pipeline/paper_list.py        (or pipeline/update.py, which also redraws the rest)

It shows what each paper studied, not what it found. The titles are the exception: they are the authors' own words, and some
state the finding, but a paper is hard to recognise without its title.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import overview, references, status  # noqa: E402
from pipeline.lib import extraction  # noqa: E402
from pipeline.lib.directness import ELEMENTS  # noqa: E402
from pipeline.overview import md, show  # noqa: E402
from pipeline.run_figure import link, name  # noqa: E402

FILE = "docs/overview/papers.md"
CLOSE = ("direct", "provisionally_direct")
MAX_OUTCOMES = 6  # how many outcomes to name before "and n more"


def title(d: overview.Data, i: str) -> str:
    """The paper's name, linked to what we have on it, its title and PubMed."""
    ref = d.refs[i]
    source = f" ([{'PubMed' if ref.get('pmid') else 'source'}]({link(ref)}))" if link(ref) else ""
    shared = [o for o, r in d.refs.items() if o != i and ref.get("study") and r.get("study") == ref["study"] and d.status[o] == "included"]
    same = "<br>Appears to report the same study as " + ", ".join(
        d.paper(o) + f" (PubMed {d.refs[o].get('pmid')})" * (name(d.refs[o]) == name(ref)) for o in shared) if shared else ""
    return f"**{d.linked(i)}**{source}<br>{md(ref['title'].rstrip('.'))}{same}"


def distinct(values) -> str:
    return "; ".join(dict.fromkeys(values))


def by_group(rows: list[dict], first: str, rest: tuple) -> list[str]:
    """What each group got, such as a statin and its dose. Details given for a group without a name for what it got are left out."""
    out = []
    for r in rows:
        if r["field"] == first and r["value"] not in ("none", "not_in_text", "control group") and not re.search(r"^mixed|non-users", r["value"]):
            details = [show(x) for f in rest for x in rows if x["field"] == f and x["arm"] in (r["arm"], "all") and x["value"] != "not_in_text"]
            out.append(", ".join([show(r), *details]))
    return out


def outcomes(d: overview.Data, i: str) -> str:
    """What was measured, from sorting; with the names from the extraction where sorting only says `other`."""
    what = d.refs[i]["steps"]["screening"]["marks"]["outcome"]["what"]
    if "other" not in what or i not in d.rows:
        return ", ".join(what) or "unclear"
    names = list(dict.fromkeys(r["outcome"] for r in d.rows[i] if r["outcome"] and not re.match(r"(age|sex|BMI|correlation|association)\b|pre-treatment", r["outcome"])))
    more = len(names) - MAX_OUTCOMES
    return ", ".join(names[:MAX_OUTCOMES]) + (f", and {more} more" if more > 0 else "") if names else ", ".join(what)


def why_provisional(marks: dict) -> str:
    unclear = [overview.HEADINGS[e].lower() for e in ELEMENTS if marks[e]["mark"] == "unclear"]
    reasons = ["the abstract names no outcome in scope"] * (marks["outcome"]["mark"] == "off") + [f"unclear {', '.join(unclear)}"] * bool(unclear)
    return "; ".join(reasons) or "see how it was sorted"


def about(d: overview.Data, i: str, best: dict) -> str:
    """People, statin, training and number, shortened from the detailed extraction."""
    rows = [r for r in d.rows.get(i, []) if r["origin"] == "own"]
    people = [r for r in rows if r["field"] == "population"]
    people = [r for r in people if r["arm"] == "all"] or people
    f, tier = best.get(i), d.refs[i]["steps"]["screening"]["outcome"]
    some = " (some groups)" if f and f["comparison"]["training"] == "some groups trained" else ""
    how = overview.ASSIGNMENT[f["comparison"]["assignment"]].lower() if f else "not stated"
    lines = [("People", distinct(map(show, people)) or "not stated"),
             ("Number", f["people"].replace("?", "not stated") if f else "not stated"),
             ("Statin", distinct(by_group(rows, "statin", ("dose",))) or "not stated"),
             ("On the statin", how),
             ("Training", distinct(by_group(rows, "training", ("training_frequency", "duration"))) + some or "not stated")]
    if tier == "provisionally_direct":
        marks = d.refs[i]["steps"]["screening"]["marks"]
        lines += [("Measured", outcomes(d, i)), ("Provisional because", why_provisional(marks))]
    return "<br>".join(f"**{k}:** {md(v)}" for k, v in lines)


def studied(d: overview.Data, i: str) -> list[str]:
    """What sorting found, one cell per element."""
    s = d.refs[i]["steps"]["screening"]
    cells = [", ".join(s["marks"][e]["what"]) or "unclear" for e in ELEMENTS]
    if s["tags"].get("disease"):
        cells[0] += f": {s['tags']['disease']}"
    return [md(c) for c in cells]


def page(d: overview.Data) -> str:
    def ordered(ids):
        return sorted(ids, key=lambda i: (d.refs[i].get("year", ""), i))

    best = {f["ref"]: f for f in overview.features(d, {})}
    tiers = {t: ordered(i for g, *_, ids in overview.grouped(d) if g == t for i in ids) for t in status.MEANING}
    out = ["# The papers", "", overview.HEAD, "",
           f"{sum(map(len, tiers.values()))} papers by category: "
           + ", ".join(f"[{references.TIER_NAMES[t].lower()}](#{status.anchor(t)}) ({len(ids)})" for t, ids in tiers.items()) + ". They are sorted from "
           "their abstracts by [the rules](../../RULES.md), and direct does not mean good evidence.", "",
           "- **Titles are the authors' own words,** and some state a finding. Don't read an answer off them: they say nothing about how strong "
           "the study is.",
           "- **A paper's name** leads to its page, with its design, the extracted values and the quotes they rest on.",
           f"- **What it is about** is shortened from the extraction. {d.basis()}", ""]
    for t, ids in tiers.items():
        if not ids:
            continue
        out += [f"## {references.TIER_NAMES[t]}", "", f"{len(ids)} papers. {status.MEANING[t]}.", ""]
        if t in CLOSE:
            out += overview.table(["Paper", "What it is about"], [[title(d, i), about(d, i, best)] for i in ids])
        else:
            out += overview.table(["Paper", "Population", "Who trained", "Compared with", "Measured"], [[title(d, i), *studied(d, i)] for i in ids])
        out.append("")
    unresolved = ordered(i for i, s in d.status.items() if s == "unresolved")
    if unresolved:
        out += ["## Unresolved", "", f"{len(unresolved)} papers with too little to sort them.", "", *(f"- {title(d, i)}" for i in unresolved), ""]
    others = [i for i in d.order if d.status[i] == "review"]
    if others:
        out += ["## Reviews, guidelines and protocols", "", "Read too, but without results of their own, so they are not counted above.", "",
                *overview.table(["Paper", "Type"], [[title(d, i), d.kind[i]] for i in others]), ""]
    select = extraction.selection()
    missing = [i for i, s in d.status.items() if s != "waiting" and extraction.selected(d.refs[i], select) and i not in d.rows]
    if missing:
        out += ["## Selected for detailed extraction, but not extracted yet", "",
                *(f"- {d.paper(i)}" + " (has no abstract)" * (d.refs[i].get("abstract") == "none") for i in missing), ""]
    return "\n".join(out)


def main():
    (ROOT / FILE).write_text(page(overview.Data()), encoding="utf-8")
    print(f"wrote {FILE}")


if __name__ == "__main__":
    main()
