"""Figures in the write-up of the three approaches that are not in approaches.md. Calls no model.

    python pilots/04_extract-abstracts-3-approaches/results/findings.py
"""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from pipeline.lib import extraction as x  # noqa: E402

HERE, READINGS = Path(__file__).parent, {"one-strong": 2, "many-cheap": 12, "cheap-split": 12}
BIAS = ["blinding", "registration", "primary_outcome", "n_screened", "n_randomised", "n_completed", "n_analysed", "n",
        "training_adherence"]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


verdicts, consensus = read(HERE / "verdicts.csv"), read(HERE / "consensus.csv")
share = {(r["reference"], r["place"], r["approach"], r["aspect"]): float(r["share"]) for r in consensus}
found = {(r["reference"], r["place"], r["approach"]): float(r["found"]) for r in consensus}
print(f"{len(verdicts)} differences read, {sum(v['question'] == 'settled' for v in verdicts)} with one right answer")
for a in READINGS:
    c, sure = Counter(), Counter()
    for v in verdicts:
        kind = "design tags" if v["about"].startswith("tag_") else "numbers"
        verdict = v[f"verdict: {a}"]
        c[kind, verdict] += v["question"] == "settled"
        if verdict in ("wrong", "no clear answer") and v["question"] == "settled" and kind == "numbers":
            k = (v["reference"], v["place"], a)
            s = 1 - found.get(k, 0) if v["about"] == "found" else share[*k, v["about"]]
            sure["all readings agreed" if s > 1 - 1e-9 else "readings differed"] += 1
    print(a, {f"{k}, {v}": n for (k, v), n in sorted(c.items()) if n})
    print("   numbers, when not right:", dict(sure))

print("\nFields close to risk of bias, and other facts about the study")
study = [f for f in x.definitions()["steps"]["study"] if f not in BIAS + ["other"]]
for a, n in READINGS.items():
    by = defaultdict(set)
    for r in read(HERE / a / "values.csv"):
        by[r["reference"], r["field"]].add(r["reading"])
    for name, fields in (("risk of bias", BIAS), ("other", study)):
        sizes = [len(s) / n for (_, f), s in by.items() if f in fields]
        print(f"  {a}, {name}: {sum(s == 1 for s in sizes)} of {len(sizes)} filled in by all readings, "
              f"{sum(s >= 0.5 for s in sizes)} by at least half")
    print(f"  {a}, by at least half / by any:",
          {f: f"{sum(len(s) / n >= 0.5 for (_, g), s in by.items() if g == f)}/{sum(g == f for _, g in by)}" for f in BIAS})
