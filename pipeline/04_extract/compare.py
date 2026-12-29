"""Compare the answers of an extraction run. Calls no model.

Two answers have found the same value if they point at the same number in the abstract. What they say about it (field,
group, time, ...) is compared separately, for the numbers both found.

    python pipeline/04_extract/compare.py --config pilots/04_extract-abstracts-1/config.yaml

Writes, next to values.csv: places.csv (one row per number in each abstract: how many answers found it and what they
called it), variation.csv (how much answers differ when only the repeat, the prompt or the model changes), summary.md.
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import extraction as x  # noqa: E402

STATUSES = ["placed", "ambiguous", "no_number", "not_in_quote", "bad_quote"]
ASPECTS = ["value", "field", "group", "group, any name", "time", "outcome_shared", "spread"]


def aspects(rows: list[dict]) -> list[str]:
    """What can be compared in this run. The first iteration of the pilot also had outcome_shared."""
    return [a for a in ASPECTS if a != "outcome_shared" or "outcome_shared" in rows[0]]


def norm(s: str) -> str:
    return x.clean(s).lower()


def arm(s: str) -> str:
    return " vs ".join(sorted(re.split(r"\s+vs\.?\s+", norm(s))))


def signed(value: str) -> str:
    """The first number of a value with its sign, so -4.5 and 4.5 differ; p-values keep < and >."""
    v, n = x.clean(value), x.numbers(x.clean(value))
    if not n:
        return norm(value)
    before = v[:n[0][0]].strip()
    return ("-" if before.endswith("-") else "") + ("<" if "<" in before else ">" if ">" in before else "") + f"{n[0][1]:g}"


def said(rows: list[dict], aspect: str) -> frozenset:
    """What one answer says about one number. A set, since one number can serve several groups or outcomes."""
    how = {"value": lambda r: signed(r["value"]), "field": lambda r: r["field"].lower(), "group": lambda r: arm(r["arm"]),
           "time": lambda r: norm(r["time"]), "outcome_shared": lambda r: norm(r["outcome_shared"]),
           "spread": lambda r: tuple(n for _, n in x.numbers(x.clean(r["spread"])))}[aspect]
    return frozenset(how(r) for r in rows)


def match_groups(a: dict, b: dict) -> dict[str, str]:
    """Which group name in one answer is which name in another, by the numbers they share. One name matches one name, the
    strongest pairs first, so two groups are never taken for the same one."""
    pairs = Counter()
    for p in sorted(a.keys() & b.keys()):
        A, B = said(a[p], "group"), said(b[p], "group")
        for g in A:
            for h in B:
                pairs[g, h] += 1 / (len(A) * len(B))
    match, taken = {}, set()
    for g, h in sorted(pairs, key=lambda k: (-round(pairs[k], 6), k[0] != k[1], k)):
        if g not in match and h not in taken:
            match[g] = h
            taken.add(h)
    return match


def same_groups(a: dict, b: dict, shared: list[int]) -> dict[int, bool]:
    """Whether two answers put each shared number in the same group, whatever they call it."""
    match = match_groups(a, b)
    return {p: {match.get(g) for g in said(a[p], "group")} == said(b[p], "group") for p in shared}


def pct(a: float, b: float) -> str:
    return f"{100 * a / b:.0f}%" if b else "–"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    cfg = yaml.safe_load(ap.parse_args().config.read_text())
    ex = cfg["extraction"]
    out, defs = ROOT / ex["out_dir"], x.definitions()
    with (ROOT / ex["records"]).open(encoding="utf-8") as f:
        recs = {r["record_id"]: r for r in csv.DictReader(f)}
    title = {ref: recs[ref]["title"] for ref in ex["only"]}
    text = {ref: x.clean(recs[ref]["title"] + "\n" + recs[ref]["abstract"]) for ref in ex["only"]}

    # every answer that was given, also those with no rows
    answers = {}
    with (out / "calls.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["stop_reason"] in ("end_turn", "completed"):
                m = json.loads(r["meta"])
                answers[(m["record_id"], m["model_id"], m["prompt_id"], str(m["repeat"]))] = []
    with (out / "values.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["status"], r["places"] = x.locate(text[r["reference"]], r["quote"], r["value"])
            answers[(r["reference"], r["model_id"], r["prompt_id"], r["repeat"])].append(r)
    compared = aspects([r for rows in answers.values() for r in rows])
    named = "outcome_shared" if "outcome_shared" in compared else "outcome"
    found = {}  # answer -> place -> rows
    for k, rows in answers.items():
        found[k] = defaultdict(list)
        for r in rows:
            if r["status"] == "placed" and not r["field"].startswith("tag_"):
                found[k][r["places"][0]].append(r)

    # ---- how much answers differ when one thing changes
    levels = {"Repeat (same model and prompt)": 3, "Prompt (same model)": 2, "Model (same prompt)": 1}
    stats = {name: Counter() for name in levels}
    for name, i in levels.items():
        for a, b in combinations(answers, 2):
            if [j for j in range(4) if a[j] != b[j]] != [i]:
                continue
            s, A, B = stats[name], found[a], found[b]
            shared = sorted(set(A) & set(B))
            s["pairs"] += 1
            s["either"] += len(set(A) | set(B))
            s["shared"] += len(shared)
            groups = same_groups(A, B, shared)
            for aspect in compared:
                s[aspect] += sum(groups[p] if aspect == "group, any name" else said(A[p], aspect) == said(B[p], aspect)
                                 for p in shared)
            for field in defs["fields"]:
                ina, inb = (any(r["field"].lower() == field and r["status"] == "no_number" for r in answers[k])
                            for k in (a, b))
                s["text either"] += ina or inb
                s["text both"] += ina and inb
            for tag in defs["tags"]:
                va, vb = ({norm(r["value"]) for r in answers[k] if r["field"].lower() == tag} for k in (a, b))
                s["tags"] += 1
                s["tags same"] += va == vb
    header = ["What changes", "Pairs", "Numbers found by both, of those found by either", *(f"Same {a}" for a in compared),
              "Fields without a number filled in by both, of either", "Same design tags"]
    table = [[name, s["pairs"], pct(s["shared"], s["either"]), *(pct(s[a], s["shared"]) for a in compared),
              pct(s["text both"], s["text either"]), pct(s["tags same"], s["tags"])] for name, s in stats.items()]
    with (out / "variation.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *table])

    # ---- every number in every abstract
    missed = defaultdict(list)
    names = lambda rows, aspect: "; ".join(  # noqa: E731
        f"{v or '(empty)'} ({n})" for v, n in Counter(norm(r[aspect]) for r in rows).most_common())
    with (out / "places.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reference", "place", "number", "context", "found_by", "answers", "field", "arm", "time", named])
        for ref in ex["only"]:
            mine = [k for k in answers if k[0] == ref]
            # a number is also used if it is the spread, n, unit or a later number of a value, inside the quoted words
            used = set()
            for k in mine:
                for r in answers[k]:
                    q = norm(r["quote"])
                    nums = {n for c in ("value", "spread", "n", "unit") for _, n in x.numbers(x.clean(r[c]))}
                    for m in re.finditer(re.escape(q), text[ref].lower()) if q else []:
                        used |= {p for p, n in x.numbers(text[ref]) if m.start() <= p < m.end() and n in nums}
            for p, n in x.numbers(text[ref]):
                rows = [r for k in mine for r in found[k].get(p, [])]
                context = text[ref][max(0, p - 40):p + 25]
                if not rows and p not in used:
                    missed[ref].append((f"{n:g}", context))
                w.writerow([ref, p, f"{n:g}", context, sum(p in found[k] for k in mine), len(mine),
                            *(names(rows, c) for c in ("field", "arm", "time", named))])

    # ---- summary
    allrows = [r for rows in answers.values() for r in rows]
    md = ["# Extraction pilot: summary", "",
          f"{len(answers)} answers on {len(ex['only'])} abstracts, {len(allrows)} rows. Written by `compare.py`.", "",
          "## How much answers differ when one thing changes", "",
          "Read across: how often two answers find the same numbers and, for the numbers both found, how often they say "
          "the same about them. \"Any name\" counts groups as the same when only their names differ.", "",
          "| " + " | ".join(header) + " |", "|" + "---|" * len(header),
          *("| " + " | ".join(map(str, row)) + " |" for row in table), "",
          "## By model", "",
          "| Model | Answers | Rows per answer | " + " | ".join(STATUSES) + " | `other` | Tag value not on the list |",
          "|" + "---|" * (len(STATUSES) + 5)]
    for m in [m["id"] for m in ex["models"]]:
        ks = [k for k in answers if k[1] == m]
        rows = [r for k in ks for r in answers[k]]
        st = Counter(r["status"] for r in rows)
        bad = sum(r["field"].lower() in defs["tags"]
                  and norm(r["value"]) not in {norm(v) for v in defs["tags"][r["field"].lower()]} | {"not_in_text"}
                  for r in rows)
        md.append(f"| {m} | {len(ks)} | {len(rows) / max(len(ks), 1):.0f} | "
                  + " | ".join(pct(st[s], len(rows)) for s in STATUSES)
                  + f" | {pct(sum(r['field'].lower() == 'other' for r in rows), len(rows))} | {bad} |")
    md += ["", "`placed`: the number was found at one place in the abstract. `ambiguous`: the quote holds the number more "
           "than once, so the row is left out of the comparison. `no_number`: the value is words. `not_in_quote`: the "
           "number is not in the quoted words. `bad_quote`: the quoted words are not in the abstract.", "",
           "## By abstract", "", "| Abstract | Rows per answer (lowest to highest) | Numbers in the text | Extracted by "
           "every answer | By some | By none |", "|---|---|---|---|---|---|"]
    for ref in ex["only"]:
        ks = [k for k in answers if k[0] == ref]
        ns = [p for p, _ in x.numbers(text[ref])]
        per = [sum(p in found[k] for k in ks) for p in ns]
        size = [len(answers[k]) for k in ks] or [0]
        every = sum(c == len(ks) and c > 0 for c in per)
        md.append(f"| {title[ref]} ({ref}) | {min(size)} to {max(size)} | {len(ns)} | {every} | "
                  f"{len(ns) - every - len(missed[ref])} | {len(missed[ref])} |")
    md += ["", "\"By some\" includes numbers used only as a spread or as n.", "",
           "## Names given to the same outcome", "",
           f"`{named}` for numbers that got more than one name, most common first.", ""]
    for ref in ex["only"]:
        seen = Counter()
        for p, _ in x.numbers(text[ref]):
            c = Counter(norm(r[named]) or "(empty)" for k in answers if k[0] == ref for r in found[k].get(p, []))
            if len(c) > 1:
                seen[" / ".join(n for n, _ in c.most_common())] += 1
        if seen:
            md += [f"**{ref}**", "", *(f"- {names_} ({n} numbers)" for names_, n in seen.most_common()), ""]
    md += ["## Numbers nobody extracted", ""]
    for ref, items in missed.items():
        md += [f"**{ref}**", "", *(f"- {n}: “…{c}…”" for n, c in items), ""]
    (out / "summary.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")
    print("\n".join(md[4:14]))
    print(f"wrote places.csv, variation.csv and summary.md to {out}")


if __name__ == "__main__":
    main()
