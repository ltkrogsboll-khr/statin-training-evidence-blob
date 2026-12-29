"""Overview tables and figures, drawn from the references and the extracted values. Calls no model.

    python pipeline/overview.py        (or pipeline/update.py, which also redraws the flow diagram)

Reads references/, the extracted values and their corrections in data/04_extract/, and config/outcome_names.csv. Writes to
docs/overview/:
  studies.md       one row per study: people, statin, training
  designs.md       one row per study paper: what its design has and lacks; with designs.svg
  combinations.md  which combinations of population, condition, comparator and outcome were studied, from
                   screening; with combinations.svg
  comparisons.md   one row per statin comparison: how the statin was assigned, who trained; with comparisons.svg
  corrections.md   every correction of an extracted value, with what the model said
and to data/04_extract/ the values with the corrections put in: values_corrected.csv and values_short_corrected.csv.

The overviews show what the studies are, not what they add up to (AGENTS.md). Nothing is pooled, converted or resolved.
References found to be out of scope at a later step are left out.
"""

import csv
import re
import sys
import textwrap
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import references  # noqa: E402
from pipeline.lib import corrected_values, describe, extraction  # noqa: E402
from pipeline.lib.directness import ELEMENTS, TIERS  # noqa: E402
from pipeline.run_figure import INK, MUTED, NEW, OLD, link, name  # noqa: E402

VALUES = ROOT / "data" / "04_extract" / "values.csv"
SHORT = VALUES.with_name("values_short.csv")
FULL = VALUES.with_name("values_fulltext.csv")
CORRECTIONS = VALUES.with_name("corrections.csv")
NAMES = ROOT / "config" / "outcome_names.csv"
OUT = ROOT / "docs" / "overview"

# the order of rows and columns, with the label shown; a value that is not here stops the script
TRAINING = {"all groups trained": "All groups trained", "some groups trained": "Some groups trained",
            "none trained": "None trained", "not_in_text": "Not stated"}
ASSIGNMENT = {"randomised": "Randomised", "already on it or not": "Already on it or not",
              "assigned without randomisation": "Assigned without randomisation",
              "no comparison without statin": "No comparison without statin", "not_in_text": "Not stated"}
DESIGNS = {"randomised parallel": "randomised, parallel", "randomised cross-over": "randomised, cross-over",
           "non-randomised trial": "non-randomised trial", "cohort": "cohort", "case-control": "case-control",
           "cross-sectional": "cross-sectional", "single group before–after": "one group, before–after",
           "case report": "case report", "not_in_text": "not stated"}
FEATURES = ["Statin randomised", "Group without statin", "All groups trained", "Blinded"]
MARKS = {"yes": "●", "some": "◐", "no": "○", "not stated": "?"}
FITNESS = "Fitness reported with and without statin"
PEOPLE = {"n_screened": "screened", "n_randomised": "randomised", "n_completed": "completed", "n_analysed": "analysed",
          "n": ""}
NUMBERS = {"mean", "median", "change_pct", "difference", "difference_adjusted", "difference_pct", "ratio", "range"}
NOT_RESULTS = {"measurement", "primary_outcome"}
SHOWN = [t for t in TIERS if t in ("direct", "provisionally_direct", "indirect", "separate")]
HEADINGS = {"population": "Population", "condition": f"Population ({describe.load_claim()['condition']['name']})",
            "comparison": "Comparator", "outcome": "Outcome"}
HEAD = "Drawn by `python pipeline/update.py`. Don't edit by hand."


# ------------------------------------------------------------------ reading
def read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_columns(path: Path) -> list[str]:
    with path.open(newline="", encoding="utf-8") as f:
        return next(csv.reader(f))


class Data:
    def __init__(self):
        settings = describe.current_settings()
        self.refs = references.load_all(references.REFS)
        self.status = {i: references.standing(r, settings)[0] for i, r in self.refs.items()}
        self.rows, self.left_out = defaultdict(list), set()
        claim = describe.load_claim()
        rows, fixes, stale = corrected_values.load(CORRECTIONS, self.refs, claim), [], []
        self.values = {}
        for path, short in ((VALUES, False), (SHORT, True)):
            self.values[path], used, notes = corrected_values.apply(read(path), [c for c in rows if corrected_values.is_short(c["id"]) == short])
            fixes, stale = fixes + used, stale + notes
        self.stale = stale
        self.corrections = defaultdict(list)  # those in use, by reference
        for c in fixes:
            self.corrections[c["reference"]].append(c)
        for r in self.values[VALUES]:
            if self.status.get(r["reference"], "out_of_scope") == "out_of_scope":
                self.left_out.add(r["reference"])
            else:
                self.rows[r["reference"]].append(r)
        self.short = {r["reference"] for r in self.values[SHORT]}
        self.full = {r["reference"] for r in read(FULL)} if FULL.exists() else set()
        self.kind = {i: next((r["value"] for r in rs if r["field"] == "tag_document_type"), "not stated")
                     for i, rs in self.rows.items()}
        self.comparisons = self._comparisons()
        best = {}
        for c in self.comparisons:  # already in order, so the first is the study's best
            best.setdefault(c["ref"], len(best))
        self.order = sorted(self.rows, key=lambda i: (best.get(i, len(best)), self.refs[i].get("year", ""), i))

    def _comparisons(self) -> list[dict]:
        tags = defaultdict(dict)
        for i, rows in self.rows.items():
            for r in rows:
                if self.kind[i] in ("study", "protocol") and r["field"].startswith("tag_"):
                    tags[i, r["arm"]][r["field"]] = r["value"]
        out = [{"ref": i, "arm": arm, "design": t.get("tag_design", "not_in_text"),
                "assignment": t.get("tag_statin_assignment", "not_in_text"),
                "training": t.get("tag_training", "not_in_text")}
               for (i, arm), t in tags.items() if set(t) != {"tag_document_type"}]
        for c in out:
            for value, known in ((c["training"], TRAINING), (c["assignment"], ASSIGNMENT),
                                 (c["design"], DESIGNS)):
                if value not in known:
                    raise SystemExit(f"{c['ref']}: unknown tag '{value}'")
        return sorted(out, key=lambda c: (list(TRAINING).index(c["training"]), list(ASSIGNMENT).index(c["assignment"]),
                                          self.refs[c["ref"]].get("year", ""), c["ref"]))

    def basis(self) -> str:
        sources = {r["source"] for rows in self.rows.values() for r in rows}
        n = len(self.full)
        if n and sources == {"abstract"}:
            return (f"This rests on the abstracts. The values from the full text{'s' * (n > 1)} of {n} paper{'s' * (n > 1)} are kept apart and "
                    "not used here yet.")
        return ("Everything rests on the abstract." if sources == {"abstract"} else
                f"The values come from: {', '.join(sorted(sources))}.")

    def coverage(self, shown) -> str:
        """Which papers a table built on values.csv shows, and which it leaves out."""
        shown = set(shown)
        included = {i for i, s in self.status.items() if s == "included"}
        others = Counter("protocol" if self.kind[i] == "protocol" else
                         {"separate": "listed separately"}.get(self.status[i], self.status[i]) for i in shown - included)
        rest = included - shown
        out = f"{len(shown)} papers: {len(shown & included)} of the {len(included)} included"
        out += "".join(f", {n} {what}" for what, n in sorted(others.items())) + "."
        if rest & self.short:
            out += (f" Another {len(rest & self.short)} included papers have only the [short extraction]"
                    "(../../pipeline/04_extract/methods.md#short-extraction-for-the-other-indirect-studies) and are not shown here.")
        if rest - self.short:
            out += f" {len(rest - self.short)} included papers have nothing extracted for this table."
        return out

    def label(self, i: str) -> str:
        """Name and year, marked if it is not an ordinary included study."""
        marks = [self.kind[i]] * (self.kind[i] == "protocol") + ["unresolved"] * (self.status[i] == "unresolved")
        return name(self.refs[i]) + (f" ({', '.join(marks)})" if marks else "")

    def linked(self, i: str) -> str:
        return f"[{md(self.label(i))}]({link(self.refs[i])})" + corrected(self.refs[i]) \
            + " ([values corrected](corrections.md))" * bool(self.corrections.get(i))

    def statin(self, i: str, arm: str) -> str:
        """Statin and dose of one group."""
        got = [show(r) for f in ("statin", "dose") for r in self.rows[i] if r["arm"] == arm and r["field"] == f]
        return ", ".join(got) or "not stated"


# ------------------------------------------------------------------ words
def md(s: str) -> str:
    return re.sub(r"([\[\]*_<>|`~])", r"\\\1", " ".join(s.split()))


def show(r: dict) -> str:
    """Value and unit; words for the two codes."""
    if r["value"] == "not_in_text":
        return "not stated"
    unit = r["unit"]
    return r["value"] + (unit if unit == "%" else f" {unit}" if unit else "")


def corrected(ref: dict) -> str:
    """A mark after a paper whose screening answers someone corrected."""
    return " ([sorting corrected](../../data/02_sort/summary.md#corrections))" * bool(ref["steps"]["screening"].get("corrected"))


def table(head: list[str], rows: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows]


# ------------------------------------------------------------------ the pages
def studies(d: Data) -> str:
    def people(rows):
        out = []
        for r in rows:
            if r["field"] in PEOPLE and r["origin"] == "own":
                who = "" if r["arm"] == "all" else f"{r['arm']}: "
                out.append(" ".join(f"{who}{r['value']} {PEOPLE[r['field']]}".split()))
        return out

    def by_group(rows, fields):
        groups = {}
        for f in fields:
            for r in rows:
                if r["field"] == f:
                    groups.setdefault(r["arm"], []).append(show(r))
        return [("" if arm == "all" else f"{arm}: ") + ", ".join(v) for arm, v in groups.items()]

    def cell(items):
        return "<br>".join(md(x) for x in items) or "not stated"

    rows, others, shown = [], [], []
    for i in d.order:
        rs = d.rows[i]
        if d.kind[i] not in ("study", "protocol"):
            others.append([d.linked(i), d.kind[i], md(d.refs[i]["title"].rstrip("."))])
            continue
        population = [("" if r["arm"] == "all" else f"{r['arm']}: ") + show(r) for r in rs if r["field"] == "population"]
        training = by_group(rs, ("training", "training_frequency", "session_length", "training_intensity", "duration"))
        trained = {c["training"] for c in d.comparisons if c["ref"] == i}
        shown.append(i)
        rows.append([d.linked(i), cell(population), cell(people(rs)),
                     cell(by_group(rs, ("statin", "dose", "statin_duration"))),
                     "none" if trained == {"none trained"} and not training else cell(training)])
    out = ["# Studies", "", HEAD, "",
           d.coverage(shown), "",
           f"In the order of [the comparisons](comparisons.md). {d.basis()} "
           "A number without a word after it is one the paper doesn't explain (randomised, completed or analysed). "
           "Two papers can report the same study.", "",
           *table(["Paper", "People", "Number", "Statin, by group", "Training"], rows)]
    if others:
        out += ["", "## Reviews and guidelines", "", *table(["Paper", "Type", "Title"], others)]
    select = extraction.selection()
    missing = [i for i, s in d.status.items() if s != "waiting" and extraction.selected(d.refs[i], select) and i not in d.rows]
    if missing:
        out += ["", "## Nothing extracted yet", "",
                *(f"- [{md(name(d.refs[i]))}]({link(d.refs[i])}): {md(d.refs[i]['title'].rstrip('.'))}"
                  + (" (has no abstract)" if d.refs[i].get("abstract") == "none" else "") for i in missing)]
    return "\n".join(out) + "\n"


def number(s: str):
    """A count as an integer, also when it is written in words up to ninety-nine; None if it can't be read."""
    units = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
             "seventeen eighteen nineteen").split()
    tens = "twenty thirty forty fifty sixty seventy eighty ninety".split()
    s = s.lower().replace(",", "").strip()
    if s.isdigit():
        return int(s)
    parts = re.split(r"[\s-]+", s)
    if len(parts) <= 2 and all(w in units + tens for w in parts):
        return sum(units.index(w) if w in units else 20 + 10 * tens.index(w) for w in parts)
    return None


def people(d: Data, i: str) -> str:
    """People in the paper: the number for all groups, otherwise the sum over the groups of its statin comparisons."""
    groups = {s for c in d.comparisons if c["ref"] == i for s in c["arm"].split(" vs ")}
    for field in ("n_analysed", "n_completed", "n_randomised", "n"):
        found = {r["arm"]: number(r["value"]) for r in d.rows[i] if r["field"] == field and r["origin"] == "own"}
        if found.get("all"):
            return f"{found['all']:,}"
    for field in ("n_analysed", "n_completed", "n_randomised", "n"):
        found = {r["arm"]: number(r["value"]) for r in d.rows[i] if r["field"] == field and r["origin"] == "own"}
        if groups and all(found.get(g) for g in groups):
            return f"{sum(found[g] for g in groups):,}"
    return "?"


def fitness_reported(d: Data, c: dict, names: dict) -> str:
    """Whether fitness is given for both sides of a comparison, or as a difference between them."""
    sides = c["arm"].split(" vs ")
    rows = [r for r in d.rows[c["ref"]] if names.get(r["outcome"]) == "yes" and r["field"] not in NOT_RESULTS]

    def covers(rs):
        arms = {r["arm"] for r in rs}
        if len(sides) == 1:  # one group with itself; a result for all groups together covers it
            return bool(arms & {c["arm"], "all"})
        # the paper may give each side only by subgroup, such as "A women" and "B women": the same one on both sides counts
        subgroups = [{a[len(s):] for a in arms if " vs " not in a and re.match(re.escape(s) + r" \w", a)} for s in sides]
        return (set(sides) <= arms or any(set(sides) <= set(a.split(" vs ")) for a in arms)
                or bool(set.intersection(*subgroups)))

    numbers = [r for r in rows if r["field"] in NUMBERS and r["value"] != "no_number"]
    return "in numbers" if covers(numbers) else "in words or p-value" if covers(rows) else "no"


def features(d: Data, names: dict) -> list[dict]:
    """One row per study paper, for the comparison that bears most directly on the claim: training first, then a group
    without statin, then how the statin was assigned."""
    def without(c):
        got = [next((r["value"] for r in d.rows[c["ref"]] if r["arm"] == s and r["field"] == "statin"), None)
               for s in c["arm"].split(" vs ")]
        return "no" if len(got) == 1 else "yes" if "none" in got else "not stated" if None in got else "no"

    def place(c):
        return list(TRAINING).index(c["training"]), without(c) != "yes", list(ASSIGNMENT).index(c["assignment"])

    out = []
    for i in d.rows:
        cs = [c for c in d.comparisons if c["ref"] == i]
        if d.kind[i] != "study" or not cs:
            continue
        c = min(cs, key=place)
        blinding = [r["value"].lower() for r in d.rows[i] if r["field"] == "blinding" and r["value"] != "not_in_text"]
        out.append({
            "ref": i, "comparison": c, "design": DESIGNS[c["design"]], "people": people(d, i),
            # two groups that are both on a statin say nothing about fitness without one
            "fitness": "no" if " vs " in c["arm"] and without(c) == "no" else fitness_reported(d, c, names),
            "Statin randomised": "yes" if c["design"].startswith("randomised") else
                                 "not stated" if c["design"] == "not_in_text" else "no",
            "Group without statin": without(c),
            "All groups trained": {"all groups trained": "yes", "some groups trained": "some", "none trained": "no",
                                   "not_in_text": "not stated"}[c["training"]],
            "Blinded": "not stated" if not blinding else
                       "no" if any(w in b for b in blinding for w in ("open", "unblind", "not blind")) else "yes"})
    return sorted(out, key=lambda f: (list(TRAINING).index(f["comparison"]["training"]),
                                      list(ASSIGNMENT).index(f["comparison"]["assignment"]),
                                      d.refs[f["ref"]].get("year", ""), f["ref"]))


def designs(d: Data, names: dict) -> str:
    rows = [[d.linked(f["ref"]), md(f["comparison"]["arm"]), f["design"], *(MARKS[f[x]] for x in FEATURES),
             f["fitness"], f["people"]] for f in features(d, names)]
    return "\n".join([
        "# What each study's design has", "", HEAD, "", "![What each study's design has](designs.svg)", "",
        f"{d.coverage(f['ref'] for f in features(d, names))} {d.basis()}", "",
        f"- **Marks:** {MARKS['yes']} yes, {MARKS['some']} some groups, {MARKS['no']} no, {MARKS['not stated']} not "
        "stated. The marks are not added up: this is a description, not a rating.",
        "- **One comparison per paper,** the one that bears most directly on the claim: training first, then a group "
        "without statin, then how the statin was assigned. The others are in [the comparisons](comparisons.md).",
        f"- **{FITNESS}:** whether the paper gives fitness for both sides of that comparison, or the difference between "
        "them. \"No\" can mean that it gives only one side, all groups together, only people on a statin, or an outcome that "
        "may not be fitness ([`unsure`](../../config/outcome_names.csv)).",
        "- **People:** the paper's total or, if it gives none, the sum over the groups in its statin comparisons.", "",
        *table(["Paper", "Comparison", "Design", *FEATURES, FITNESS, "People"], rows)]) + "\n"


def comparisons(d: Data) -> str:
    rows = []
    for c in d.comparisons:
        sides = c["arm"].split(" vs ")
        rows.append([d.linked(c["ref"]), md(c["arm"]) + (" (before and after)" if len(sides) == 1 else ""),
                     md(" vs ".join(d.statin(c["ref"], s) for s in sides)), TRAINING[c["training"]].lower(),
                     ASSIGNMENT[c["assignment"]].lower(), c["design"].replace("not_in_text", "not stated")])
    return "\n".join([
        "# Statin comparisons", "", HEAD, "", "![Which comparisons there are](comparisons.svg)", "",
        d.coverage(c["ref"] for c in d.comparisons), "",
        "A paper is in every cell where it has a comparison, so it can appear more than once. "
        + d.basis(), "",
        f"{len(rows)} comparisons, sorted by who trained and then by how people came to be on the statin. The tags are "
        "defined in [the extraction stage](../../prompts/04_extract/definitions.md#design-tags).", "",
        *table(["Paper", "Comparison", "Statin", "Who trained", "Statin assignment", "Design"], rows)]) + "\n"


def was(c: dict) -> str:
    """What the model said, for a corrected row; the unit only if it was changed."""
    old = c.get("was")
    return "" if not old else show(old) if old["unit"] != c["unit"] else old["value"]


def corrections(d: Data) -> str:
    by_id = {r["id"]: r["corrected"] for rows in d.values.values() for r in rows if "corrected" in r}
    out = []
    for i in sorted(d.corrections, key=lambda i: (d.refs[i].get("year", ""), i)):
        for c in d.corrections[i]:
            what = corrected_values.kind(c)
            out.append([f"[{md(name(d.refs[i]))}]({link(d.refs[i])})", md(c["arm"]), md(" ".join(x for x in (c["field"].replace("_", " "),
                        f"of {c['outcome']}" * bool(c["outcome"])) if x)),
                        {"added": "nothing", "removed": md(c["replaces"])}.get(what) or md(was(by_id[c["id"]])),
                        "removed" if what == "removed" else md(show(c)), md(c["reason"]), f"{md(c['by'])}, {c['date']}"])
    return "\n".join([
        "# Corrected values", "", HEAD, "",
        f"{len(out)} extracted rows in {len(d.corrections)} papers, from [`corrections.csv`](../../data/04_extract/corrections.csv). "
        "[How to make one](../../CONTRIBUTING.md#correcting-an-error). Corrections in sorting are "
        "[listed there](../../data/02_sort/summary.md#corrections).", "",
        *table(["Paper", "Group or comparison", "What", "The model said", "Corrected to", "Why", "By"], out)]) + "\n"


def write_corrected(path: Path, rows: list[dict]):
    """The values with the corrections put in, next to the file they come from. The last column says what was corrected."""
    def mark(r):
        c = r.get("corrected")
        return "" if not c else f"{f'was: {was(c)}' if 'was' in c else 'added'}. {c['reason']} ({c['by']}, {c['date']})"

    columns = [*read_columns(path), "corrected"]
    with path.with_name(f"{path.stem}_corrected.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, columns, restval="", extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows({**r, "corrected": mark(r)} for r in rows)


def grouped(d: Data) -> list[tuple]:
    """The papers screened in tiers, grouped by tier, population, condition, comparison and the mark of the outcome:
    (tier, [the four cells], [whether each is the target], [ids]), the largest groups first within a tier."""
    groups, named = defaultdict(list), defaultdict(Counter)
    for i, r in d.refs.items():
        s = r.get("steps", {}).get("screening", {})
        if d.status[i] == "waiting" or s.get("outcome") not in SHOWN or "marks" not in s:
            continue
        m = s["marks"]
        what = [(m[e]["what"] or ["unclear"])[0] for e in ELEMENTS[:-1]]
        what[0] = "cells" if what[0].endswith(" cells") else what[0]  # which cells is in papers.csv
        key = (SHOWN.index(s["outcome"]), *what, *(m[e]["mark"] for e in ELEMENTS))
        groups[key].append(i)
        named[key].update({o.split(" (")[0] for o in m["outcome"]["what"]})  # the tissue is in papers.csv
    out = []
    for key, ids in sorted(groups.items(), key=lambda x: (x[0][0], -len(x[1]), x[0])):
        marks = key[4:]
        outcome = {"off": "none in scope", "unclear": "unclear"}.get(marks[-1]) or ", ".join(
            o for o, _ in sorted(named[key].items(), key=lambda x: (-x[1], x[0])))
        out.append((SHOWN[key[0]], [*key[1:4], outcome], [m == "target" for m in marks],
                    sorted(ids, key=lambda i: (d.refs[i].get("year", ""), i))))
    return out


def combinations(d: Data, claim: dict) -> str:
    """The figure, and the papers behind each of its rows."""
    rows = grouped(d)
    head = ["Result", *HEADINGS.values(), "Number", "Papers"]
    return "\n".join([
        "# What the papers studied", "", HEAD, "", "![What the papers studied, by combination](combinations.svg)", "",
        f"{sum(len(ids) for *_, ids in rows)} papers: the {sum(len(r[3]) for r in rows if r[0] != 'separate')} included and "
        f"{sum(len(r[3]) for r in rows if r[0] == 'separate')} listed separately. They are sorted from their abstracts by [the rules](../../RULES.md), for the "
        "comparison in each paper that is closest to the target. It shows what was studied, not what was found, and direct does "
        "not mean good evidence. What counts as the target "
        "or an accepted substitute: [`config/claim.yaml`](../../config/claim.yaml).", "",
        "A row with several outcomes covers papers that measured one or more of them. One row per paper, with the tissue and "
        "what the models differ on: [`papers.csv`](../../data/02_sort/papers.csv).", "",
        "Bold is the target:", "",
        *(f"- **{HEADINGS[e]}:** {claim[e]['question']}" for e in ELEMENTS), "",
        *table(head, [[references.TIER_NAMES[t], *(f"**{md(c)}**" if hit else md(c) for c, hit in zip(cells, target)),
                       str(len(ids)), ", ".join(f"[{md(name(d.refs[i]))}]({link(d.refs[i])})" + corrected(d.refs[i]) for i in ids)]
                      for t, cells, target, ids in rows])]) + "\n"


def combination_figure(d: Data, claim: dict) -> str:
    rows = grouped(d)
    xs, widths, x_bar, width, step = [20, 150, 280, 450], [122, 122, 162, 400], 870, 1070, 24
    unit = 150 / max((len(ids) for *_, ids in rows), default=1)
    parts, y, last = [], 116, None

    def text(x, y, s, size=13, color=INK, weight="normal"):
        parts.append(f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' font-weight='{weight}'>{escape(s)}</text>")

    text(20, 28, "What the papers studied", 17, weight="600")
    for x, w, e in zip(xs, widths, ELEMENTS):
        if e != "condition":  # it is part of the population, under the same heading
            text(x + 6, 58, HEADINGS[e], weight="600")
        for n, line in enumerate(textwrap.wrap(claim[e]["question"], w // 6)):
            text(x + 6, 80 + 15 * n, line, 12, MUTED)
    parts.append(f"<path d='M{xs[0] + 6} 64 H{xs[1] + widths[1]}' stroke='#c9d0d6'/>")
    text(x_bar, 58, "Papers", weight="600")
    for t, cells, target, ids in rows:
        if t != last:
            last = t
            y += 8
            parts.append(f"<path d='M20 {y - 6} H{width - 20}' stroke='#c9d0d6'/>")
            text(26, y + 14, f"{references.TIER_NAMES[t]}: {sum(len(r[3]) for r in rows if r[0] == t)}", weight="600")
            y += step
        for x, w, cell, hit in zip(xs, widths, cells, target):
            if hit:
                parts.append(f"<rect x='{x}' y='{y + 2}' width='{w}' height='{step - 4}' rx='3' fill='#d3e5fa'/>")
            text(x + 6, y + 16, cell)
        parts.append(f"<rect x='{x_bar}' y='{y + 5}' width='{len(ids) * unit:.1f}' height='14' rx='2' fill='{NEW}'/>")
        text(round(x_bar + len(ids) * unit + 6), y + 16, str(len(ids)), 12, MUTED)
        y += step
    parts.append(f"<rect x='20' y='{y + 14}' width='22' height='12' rx='2' fill='#d3e5fa'/>")
    text(48, y + 24, "The target: what the claim is about. The other cells say what the papers had instead.", 12, MUTED)
    means = claim["exposure"]["means"].strip().rstrip(".")
    text(20, y + 42, f"The intervention is a {claim['exposure']['name']} in every row: {means[0].lower()}{means[1:]}. Papers without "
         "one are out of scope.", 12, MUTED)
    text(20, y + 60, "What was studied, not what was found. Direct does not mean good evidence. Sorted from the abstracts.",
         12, MUTED)
    return svg(width, y + 76, parts)


# ------------------------------------------------------------------ the figure
def svg(width: int, height: int, parts: list) -> str:
    return "\n".join([f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' "
                      "font-family='system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif'>",
                      f"<rect width='{width}' height='{height}' fill='#ffffff'/>", *parts, "</svg>\n"])


def design_figure(d: Data, names: dict) -> str:
    rows = features(d, names)
    x_design, x_marks, gap, x_fitness, x_people, width, step = 215, 425, 84, 752, 945, 970, 25
    parts, y, last = [], 104, None

    def text(x, y, s, size=13, color=INK, weight="normal", anchor="start"):
        parts.append(f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' font-weight='{weight}' "
                     f"text-anchor='{anchor}'>{escape(s)}</text>")

    def head(x, words, anchor="start"):
        for n, s in enumerate(reversed(words)):
            text(x, 90 - 16 * n, s, 12, weight="600", anchor=anchor)

    text(20, 28, "What each study's design has", 17, weight="600")
    head(20, ["Paper"])
    head(x_design, ["Design"])
    for k, f in enumerate(FEATURES):
        first, _, rest = f.rpartition(" ")
        head(x_marks + k * gap, [first, rest] if first else [rest], "middle")
    head(x_fitness, ["Fitness reported with", "and without statin"])
    head(x_people, ["People"], "end")
    for f in rows:
        if f["comparison"]["training"] != last:  # a line between the training groups
            last = f["comparison"]["training"]
            y += 6
            parts.append(f"<path d='M20 {y - 3} H{x_people}' stroke='#c9d0d6'/>")
        mid = y + step / 2
        text(20, mid + 4, d.label(f["ref"]))
        text(x_design, mid + 4, f["design"], color=MUTED)
        for k, feature in enumerate(FEATURES):
            x, v = x_marks + k * gap, f[feature]
            if v == "not stated":
                text(x, mid + 5, "?", color=MUTED, anchor="middle")
                continue
            parts.append(f"<circle cx='{x}' cy='{mid}' r='6.5' fill='{NEW if v == 'yes' else '#ffffff'}' "
                         f"stroke='{OLD if v == 'no' else NEW}' stroke-width='1.5'/>")
            if v == "some":
                parts.append(f"<path d='M{x} {mid - 6.5} a6.5 6.5 0 0 0 0 13 Z' fill='{NEW}'/>")
        text(x_fitness, mid + 4, f["fitness"], color=INK if f["fitness"] == "in numbers" else MUTED,
             weight="600" if f["fitness"] == "in numbers" else "normal")
        text(x_people, mid + 4, f["people"], anchor="end")
        y += step
    text(20, y + 26, "Filled: yes. Half: some groups. Empty: no. ?: not stated. One comparison per paper, the most direct "
         "one. A description, not a rating.", 12, MUTED)
    text(20, y + 44, d.basis(), 12, MUTED)
    return svg(width, y + 60, parts)


def figure(d: Data) -> str:
    cells = defaultdict(list)
    for c in d.comparisons:
        who = d.label(c["ref"])
        if who not in cells[c["assignment"], c["training"]]:
            cells[c["assignment"], c["training"]].append(who)
    rows = [a for a in ASSIGNMENT if any(k[0] == a for k in cells)]
    cols = [t for t in TRAINING if any(k[1] == t for k in cells)]
    left, col, line, pad, top = 190, 225, 19, 14, 78
    width = left + col * len(cols) + 20
    parts, y = [], top

    def text(x, y, s, size=13, color=INK, weight="normal"):
        parts.append(f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' font-weight='{weight}'>{escape(s)}</text>")

    text(20, 28, "Which statin comparisons there are", 17, weight="600")
    for k, t in enumerate(cols):
        text(left + k * col + pad, top - 14, TRAINING[t], weight="600")
    for a in rows:
        h = max(len(cells.get((a, t), [])) for t in cols) * line + 2 * pad
        words, lines = ASSIGNMENT[a].split(), [""]
        for w in words:
            if len(lines[-1]) + len(w) > 20:
                lines.append("")
            lines[-1] = f"{lines[-1]} {w}".strip()
        h = max(h, len(lines) * line + 2 * pad)
        for n, s in enumerate(lines):
            text(20, y + pad + 13 + n * line, s, weight="600")
        for k, t in enumerate(cols):
            who = cells.get((a, t), [])
            parts.append(f"<rect x='{left + k * col + 2}' y='{y + 2}' width='{col - 4}' height='{h - 4}' rx='4' "
                         f"fill='{'#e6f0fb' if who else '#f5f6f7'}'/>")
            for n, s in enumerate(who):
                text(left + k * col + pad, y + pad + 13 + n * line, s)
        y += h
    text(20, y + 24, "Rows: how people came to be with or without the statin. "
         "A paper with several comparisons can be in several cells.", 12, MUTED)
    text(20, y + 42, d.basis(), 12, MUTED)
    height = y + 58
    return svg(width, height, parts)


def main() -> list[str]:
    """Draw everything; returns what needs a person's attention."""
    d, notes, claim = Data(), [], describe.load_claim()
    listed = {r["outcome"]: r["fitness"] for r in read(NAMES)}
    bad = sorted(o for o, f in listed.items() if f not in ("yes", "no", "unsure"))
    if bad:
        raise SystemExit(f"{NAMES.name}: fitness must be yes, no or unsure for: {', '.join(bad)}")
    used = {r["outcome"] for rows in d.rows.values() for r in rows if r["outcome"]}
    new = sorted(used - set(listed))
    if new:
        notes.append(f"{len(new)} outcome names are not in config/outcome_names.csv, so they don't count "
                     "as fitness in the design matrix:\n    " + "\n    ".join(new))
    if d.left_out:
        notes.append(f"Extracted but left out, since they are out of scope or gone: {', '.join(sorted(d.left_out))}")
    other = sorted({d.label(i) for i, rows in d.rows.items() for r in rows
                    if r["field"] == "tag_subjects" and r["value"] in ("animals", "cells")})
    if other:
        notes.append(f"Animal or cell studies are mixed with the human ones in the tables and figures: {', '.join(other)}. "
                     "The plan for showing them separately is in pipeline/README.md")
    notes += [f"Correction {s}" for s in d.stale]
    for path, rows in d.values.items():
        write_corrected(path, rows)
    OUT.mkdir(parents=True, exist_ok=True)
    for file, content in {"studies.md": studies(d), "designs.md": designs(d, listed), "combinations.md": combinations(d, claim), "combinations.svg": combination_figure(d, claim),
                          "designs.svg": design_figure(d, listed), "comparisons.md": comparisons(d), "corrections.md": corrections(d),
                          "comparisons.svg": figure(d)}.items():
        (OUT / file).write_text(content, encoding="utf-8")
    print(f"wrote the tables and figures to {OUT.relative_to(ROOT)}")
    return notes


if __name__ == "__main__":
    for note in main():
        print(f"- {note}")
