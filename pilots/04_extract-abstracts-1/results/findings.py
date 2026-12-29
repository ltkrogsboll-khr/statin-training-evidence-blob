"""The figures in the write-up of the extraction pilot (README.md in the folder above) that summary.md doesn't give.

    python pilots/04_extract-abstracts-1/results/findings.py

Reads values.csv and the abstracts; calls no model.
"""
import csv
import importlib.util
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import extraction as x  # noqa: E402

spec = importlib.util.spec_from_file_location("compare", ROOT / "pipeline" / "04_extract" / "compare.py")
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)

RESULTS = {"mean", "median", "range", "count", "percent", "change_pct", "difference", "difference_adjusted",
           "difference_pct", "ratio", "p_within", "p_between", "p_time", "p_trend"}
TAGS = ["tag_subjects", "tag_design", "tag_statin_assignment", "tag_document_type", "tag_training"]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


text = {r["record_id"]: x.clean(r["title"] + "\n" + r["abstract"]) for r in read(HERE.parents[1] / "records.csv")}
rows = read(HERE / "values.csv")
at, found, tags = defaultdict(list), defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(set))
for r in rows:
    r["answer"] = (r["reference"], r["model_id"], r["prompt_id"], r["repeat"])
    status, places = x.locate(text[r["reference"]], r["quote"], r["value"])
    if r["field"] in TAGS:
        tags[r["answer"]][r["field"]].add(r["value"])
    elif status == "placed":
        at[r["reference"], places[0]].append(r)
        found[r["answer"]][places[0]].append(r)
models, prompts = (list(dict.fromkeys(r[c] for r in rows)) for c in ("model_id", "prompt_id"))

# result numbers that at least a third of the 18 answers found, and how many of them each model found
results = {k: {r["answer"] for r in rs} for k, rs in at.items()
           if Counter(r["field"] for r in rs).most_common(1)[0][0] in RESULTS and len({r["answer"] for r in rs}) >= 6}
print(f"{len(results)} result numbers found by at least a third of the answers. Share found, by model and prompt:")
for m in models:
    share = {p: sum((ref, m, p, rep) in got for (ref, _), got in results.items() for rep in "12") / (2 * len(results))
             for p in prompts}
    print(f"  {m}: {sum(share.values()) / len(share):.1%} ", {p: f"{s:.1%}" for p, s in share.items()})

print("How often two answers from the same model agree:")
for m in models:
    for name, differs in (("repeat", 3), ("prompt", 2)):
        n = Counter()
        for a, b in combinations([k for k in found if k[1] == m], 2):
            if [i for i in range(4) if a[i] != b[i]] != [differs]:
                continue
            A, B = found[a], found[b]
            shared = sorted(set(A) & set(B))
            n["either"] += len(set(A) | set(B))
            n["shared"] += len(shared)
            n["group"] += sum(compare.same_groups(A, B, shared).values())
            for c in ("value", "field", "time", "outcome_shared"):
                n[c] += sum(compare.said(A[p], c) == compare.said(B[p], c) for p in shared)
            n["tags"] += sum(tags[a][t] == tags[b][t] for t in TAGS)
            n["tag sets"] += len(TAGS)
        print(f"  {m}, {name} changed: same numbers {n['shared'] / n['either']:.0%},",
              ", ".join(f"{c} {n[c] / n['shared']:.0%}" for c in ("value", "field", "group", "time", "outcome_shared")),
              f", tags {n['tags'] / n['tag sets']:.0%}")

named = [ref for ref in {r["reference"] for r in rows} if " sd" in text[ref].lower() or "standard dev" in text[ref].lower()]
print(f"Abstracts that name a standard deviation: {len(named)}. Rows whose spread is called SD:",
      dict(Counter(r["model_id"] for r in rows if r["spread"].strip() and r["spread_type"] == "SD")))
fall = [r for (ref, p), rs in at.items() if ref == "pmid-28233459" and text[ref][p:p + 4] == "0.6%" for r in rs]
print("Decline of 0.6% given without a minus sign (of 6 per model):",
      dict(Counter(r["model_id"] for r in fall if "-" not in x.clean(r["value"]))))
size = Counter(r["answer"] for r in rows if r["reference"] == "pmid-27428007")
print(f"Rows from the narrative review: {min(size.values())} to {max(size.values())}")
