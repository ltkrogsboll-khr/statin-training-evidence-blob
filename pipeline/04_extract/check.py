"""Check an extraction run against the list of right answers, next to an earlier run. Calls no model.

    python pipeline/04_extract/check.py --config pilots/04_extract-abstracts-2/config.yaml

The settings name the list, the earlier run and the prompt both runs share. Writes right_answers.md next to values.csv.

- A row about a number: right if every row the answer has for that number says what the list says; missing if it has none.
- `none`: right if no row rests on those words. Design tags don't count as rows here.
- Design tags: right if the answer has a comparison with those tags, whatever it calls the groups. An empty tag in the
  list means that the text leaves it open. Extra sets are those that match no comparison on the list.
"""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import extraction as x  # noqa: E402

DIMS = ["tag_design", "tag_statin_assignment", "tag_training"]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def answers(ex: dict, prompt: str) -> dict:
    """(reference, model, repeat) -> rows, for one prompt; also the answers without rows."""
    out = {}
    for c in read(ROOT / ex["out_dir"] / "calls.csv"):
        m = json.loads(c["meta"])
        if m["prompt_id"] == prompt and c["stop_reason"] in ("end_turn", "completed"):
            out[m["record_id"], m["model_id"], str(m["repeat"])] = []
    for r in read(ROOT / ex["out_dir"] / "values.csv"):
        if r["prompt_id"] == prompt:
            out[r["reference"], r["model_id"], r["repeat"]].append(r)
    return out


def says(row: dict, column: str) -> str:
    v = x.clean(row.get(column, "")).lower()
    if column == "value":
        n = x.numbers(v)
        return ("-" if n and v[:n[0][0]].strip().endswith("-") else "") + (f"{n[0][1]:g}" if n else v)
    return v


def check_row(text: str, rows: list[dict], a: dict) -> tuple[str, str]:
    rows = [r for r in rows if not r["field"].startswith("tag_")]
    if a["column"] == "row":
        start = text.lower().find(x.clean(a["words_or_comparison"]).lower())
        end = start + len(x.clean(a["words_or_comparison"]))
        for r in rows:
            q = x.clean(r["quote"]).lower()
            p = text.lower().find(q) if q else -1
            if p >= 0 and p < end and p + len(q) > start:
                return "wrong", f"{r['field']}: {r['value']}"[:60]
        return "right", ""
    place = x.locate(text, a["words_or_comparison"], a["number"])[1]
    mine = [r for r in rows if x.locate(text, r["quote"], r["value"])[1] == place]
    got = {says(r, a["column"]) for r in mine}
    if not got:
        return "missing", ""
    return ("right" if got == {x.clean(a["right_answer"]).lower()} else "wrong"), " / ".join(sorted(got))


def tag_sets(rows: list[dict]) -> set[tuple]:
    sets = defaultdict(dict)
    for r in rows:
        if r["field"] in DIMS:
            sets[x.clean(r["arm"]).lower()][r["field"]] = x.clean(r["value"]).lower()
    return {tuple(s.get(d, "") for d in DIMS) for s in sets.values()}


def check(ans: dict, right: list[dict], text: dict) -> tuple[dict, dict]:
    """Verdicts per right answer, (verdict, what was said) for each answer; and extra tag sets per answer."""
    out, extra = defaultdict(dict), {}
    comparisons = defaultdict(lambda: defaultdict(dict))
    for a in right:
        if a["column"] in DIMS:
            comparisons[a["reference"]][a["words_or_comparison"]][a["column"]] = x.clean(a["right_answer"]).lower()
    for k, rows in ans.items():
        ref = k[0]
        for a in (a for a in right if a["reference"] == ref and a["column"] not in DIMS):
            name = (ref, a["words_or_comparison"], a["column"], a["right_answer"])
            if a["column"] == "tag_document_type":
                got = {x.clean(r["value"]).lower() for r in rows if r["field"] == "tag_document_type"}
                out[name][k] = ("right" if got == {a["right_answer"]} else "wrong", " / ".join(sorted(got)))
            else:
                out[name][k] = check_row(text[ref], rows, a)
        got = tag_sets(rows)
        fits = lambda want, s: all(not want.get(d) or want[d] == v for d, v in zip(DIMS, s))  # noqa: E731
        for comparison, want in comparisons[ref].items():
            out[ref, comparison, "design tags", ", ".join(want.get(d) or "(open)" for d in DIMS)][k] = (
                "right" if any(fits(want, s) for s in got) else "wrong", " | ".join(", ".join(s) for s in sorted(got)))
        extra[k] = sum(not any(fits(w, s) for w in comparisons[ref].values()) for s in got)
    return out, extra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    cfg = yaml.safe_load(ap.parse_args().config.read_text())
    ex, ck = cfg["extraction"], cfg["check"]
    before = yaml.safe_load((ROOT / ck["before"]).read_text())["extraction"]
    right = read(ROOT / ck["right_answers"])
    text = {r["record_id"]: x.clean(r["title"] + "\n" + r["abstract"]) for r in read(ROOT / ex["records"])}
    runs = {"before": check(answers(before, ck["prompt"]), right, text),
            "after": check(answers(ex, ck["prompt"]), right, text)}
    old = set(before["only"])
    kinds = {"About a number": lambda c: c not in ("row", "design tags", "tag_document_type"),
             "No row expected": lambda c: c == "row", "Design tags": lambda c: c == "design tags"}
    models = [m["id"] for m in ex["models"]]

    def share(run, model, kind, refs):
        got = [v for name, by in run[0].items() if name[0] in refs and kinds[kind](name[2])
               for k, (v, _) in by.items() if k[1] == model]
        return f"{100 * got.count('right') / len(got):.0f}% of {len(got)}" if got else "–"

    md = ["# Right answers", "", f"Written by `check.py`, which explains the counting. Prompt `{ck['prompt']}` in both runs; "
          "each model answered twice per abstract. The list was written after the first run, with its errors in view.", "",
          "| Model | Kind | Same abstracts, before | Same abstracts, after | New abstracts, after |", "|---|---|---|---|---|"]
    new = set(ex["only"]) - old
    for m in models:
        for kind in kinds:
            md.append(f"| {m} | {kind} | {share(runs['before'], m, kind, old)} | {share(runs['after'], m, kind, old)} | "
                      f"{share(runs['after'], m, kind, new)} |")
    md += ["", "Sets of design tags that match no comparison on the list, per answer:", ""]
    for m in models:
        n = lambda run, refs: (lambda v: f"{sum(v) / len(v):.1f}" if v else "–")(  # noqa: E731
            [e for k, e in run[1].items() if k[1] == m and k[0] in refs])
        md.append(f"- {m}: {n(runs['before'], old)} before, {n(runs['after'], old)} after, {n(runs['after'], new)} on the new "
                  "abstracts")
    md += ["", "## Not right after the change", "", "| Abstract | Where | Column | Right answer | Model | Said (answers) |",
           "|---|---|---|---|---|---|"]
    for (ref, where, column, want), by in runs["after"][0].items():
        for m in models:
            bad = Counter(said or v for k, (v, said) in by.items() if k[1] == m and v != "right")
            if bad:
                said = "; ".join(f"{s} ({n})" for s, n in bad.items()).replace("|", "·")
                md.append(f"| {ref} | {where} | {column} | {want} | {m} | {said} |")
    out = ROOT / ex["out_dir"] / "right_answers.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[4:22]))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
