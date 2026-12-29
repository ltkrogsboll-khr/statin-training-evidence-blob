"""Figures in the write-up of iteration 2 that are not in summary.md or right_answers.md. Calls no model.

    python pilots/04_extract-abstracts-2/results/findings.py

Both iterations, the prompt written by Opus, two answers per model and abstract.
"""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from pipeline.lib import extraction as x  # noqa: E402

RESULTS = {"mean", "median", "range", "count", "percent", "change_pct", "measurement", "difference", "difference_adjusted",
           "difference_pct", "ratio", "p_within", "p_between", "p_time", "p_trend"}


def read(path):
    with open(ROOT / path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


TEXT = {r["record_id"]: r["title"] + "\n" + r["abstract"] for r in read("pilots/records.csv")}


def load(folder):
    """(reference, model, repeat) -> place in the abstract -> row; and rows with a spread called SD."""
    found, sd = defaultdict(dict), Counter()
    for r in read(f"pilots/{folder}/results/values.csv"):
        if r["prompt_id"] == "opus-5-6":
            sd[r["model_id"]] += r["spread_type"] == "SD"
            status, places = x.locate(TEXT[r["reference"]], r["quote"], r["value"])
            if status == "placed":
                found[r["reference"], r["model_id"], r["repeat"]][places[0]] = r
    return found, sd


(before, sd_before), (after, sd_after) = load("04_extract-abstracts-1"), load("04_extract-abstracts-2")
old = {k[0] for k in before}
wanted = []  # result numbers that at least a third of iteration 1's answers found
for ref in old:
    n = Counter(p for k, rows in before.items() if k[0] == ref for p, r in rows.items() if r["field"] in RESULTS)
    wanted += [(ref, p) for p, c in n.items() if c >= 2]
print(f"{len(wanted)} result numbers on the {len(old)} old abstracts")
for m in ("opus-5-6", "haiku-5-5", "gpt-6-luna"):
    print(m)
    for name, found, sd, refs in (("before", before, sd_before, old), ("after", after, sd_after, old),
                                  ("new abstracts", after, None, {k[0] for k in after} - old)):
        pairs = [(found[r, m, "1"], found[r, m, "2"]) for r in refs]
        both = sum(len(a.keys() & b.keys()) for a, b in pairs)
        field = sum(a[p]["field"] == b[p]["field"] for a, b in pairs for p in a.keys() & b.keys())
        line = f"  {name}: agrees with itself on {both / sum(len(a.keys() | b.keys()) for a, b in pairs):.1%} of the numbers"
        line += f" and {field / both:.1%} of their fields"
        if sd is not None:
            hit = sum(p in found[r, m, rep] for r, p in wanted for rep in "12") / (2 * len(wanted))
            line += f"; found {hit:.1%} of the result numbers; {sd[m]} rows with an SD"
        print(line)
