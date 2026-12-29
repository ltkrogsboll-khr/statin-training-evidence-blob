"""Example of a table made from the data: change in VO2max with training, in every way each paper reports it.

    python pilots/04_extract-draft/example_table.py

Writes example_vo2max.md next to this file. An illustration, not a result.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


values = read("values.csv")
sd = {r["from"]: r["spread"] for r in read("derived.csv")}
have = {r["reference"]: r["have"] for r in read("texts.csv")}
names = {"pmid-23583255": "Mikus 2013", "pmid-24657681": "Rengo 2014", "pmid-34891216": "Kuhlman 2022"}
statin = {(r["reference"], r["arm"]): r["value"] != "none" for r in values if r["field"] == "statin"}


def split(arm):
    """'statin (men)' -> 'statin', 'men'"""
    base, _, sub = arm.partition(" (")
    return base, sub.rstrip(")")


def cell(r):
    text = f"{'' if r['value'][0] in '+-' else '+'}{r['value']}{'%' if r['unit'] == '%' else ' ' + r['unit']}"
    if r["id"] in sd:
        text += f" (SD {sd[r['id']]}, calculated)"
    elif r["spread"]:
        text += f" ({r['spread_type']} {r['spread']})"
    return text + (f", n = {r['n']}" if r["n"] else "")


groups, no_number, left_out = {}, {}, 0
for r in values:
    if r["outcome_shared"] != "VO2max" or r["field"] not in ("mean", "change_pct"):
        continue
    if r["value"] == "no_number":
        no_number[r["reference"], r["outcome"], r["source"]] = r
    elif r["time"] == "change":
        base, sub = split(r["arm"])
        key = (r["reference"], r["outcome"], sub, r["field"], r["source"])
        groups.setdefault(key, {}).setdefault(statin[r["reference"], base], []).append(r)


def p_value(ref, outcome, sub):
    """The reported between-group p-value, wherever in the paper it is given; the full text first."""
    found = [r for r in values if r["reference"] == ref and r["outcome"] == outcome and r["time"] == "change"
             and r["field"] == "p_between" and split(r["arm"].split(" vs ")[0])[1] == sub
             and (r["arm"] == "all" or split(r["arm"].split(" vs ")[0])[0] != split(r["arm"].split(" vs ")[-1])[0])]
    found.sort(key=lambda r: r["source"] == "abstract")
    return found[0]["value"].replace("not_in_text", "not in the text we have") if found else ""


lines = []
for (ref, outcome, sub, field, source), arms in groups.items():
    if len(arms) < 2:
        left_out += 1
        continue
    what = outcome + (f", {sub}" if sub else "")
    cells = ["; ".join(cell(r) for r in arms[s]) for s in (False, True)]
    lines.append((ref, [what, *cells, p_value(ref, outcome, sub), source]))
for (ref, outcome, source), r in no_number.items():
    lines.append((ref, [outcome, "no number", "no number", p_value(ref, outcome, ""), source]))
lines.sort(key=lambda x: list(names).index(x[0]))

out = ["# Example: change in VO2max with training", "",
       "**A draft for illustration, not a result.** Three papers picked to test the format, before any search and "
       "without risk of bias.", "Made from `values.csv` and `derived.csv` by `example_table.py`.", "",
       "| Study | Text we have | Outcome | Without statin | With statin | Between groups, p | Source of the change |",
       "|---|---|---|---|---|---|---|"]
out += ["| " + " | ".join([names[ref], have[ref], *cells]) + " |" for ref, cells in lines]
out += ["", "Values from figures are read off and approximate. "
        f"Left out: {left_out} results reported for only one of the two groups."]
(HERE / "example_vo2max.md").write_text("\n".join(out) + "\n", encoding="utf-8")
