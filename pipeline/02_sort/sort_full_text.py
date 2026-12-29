"""Sort the papers the abstract could not settle, now from the full text (pipeline/02_sort/README.md#the-second-pass-on-the-full-text).

    python pipeline/02_sort/sort_full_text.py [--yes]

Takes the references whose tier is under `sorting.tiers` in config/default.yaml (`full_text`) and that have a PDF. Without --yes it only
counts the calls and estimates the cost. The questions, marks and rules are those of the first pass, on the abstract.

Writes to data/02_sort/:
  answers_fulltext.csv   one row per paper, model and reading, with the places the answers rest on but no quotes
  sorted_fulltext.csv    where each paper belongs, and why
  calls_fulltext.csv     public trace of the calls
  runs_fulltext.csv      one line per run: when, with which version, what it cost and what was left out
It doesn't change the files in references/.
"""

import argparse
import copy
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import describe, directness  # noqa: E402
from pipeline.lib import full_text as ft  # noqa: E402
from pipeline.lib.full_text_calls import NOTHING_TO_SEND, Calls, Stop, read, selected, show_left_out, tier, write  # noqa: E402

ANSWERS = ["reference", "model_id", "reading", "answer", "key"]
SORTED = ["reference", "before", "tier", "reason", *directness.ELEMENTS, "differ", "models_differ", "sha256"]


def questions(claim: dict, title: str) -> str:
    """The questions of the first pass, about a whole paper."""
    text = describe.questions(claim)
    for old, new in (("Describe the paper below", "Describe the attached paper"), ("the title or abstract", "the paper"),
                     ("empty if there are none.", "empty if there are none. Every `location` is the place: the section, table or figure, and the page.")):
        if old not in text:
            raise SystemExit(f"describe.questions() no longer says {old!r}; change sort_full_text.py to match")
        text = text.replace(old, new)
    return f"{text}\n\nThe paper is attached. Its title: {title.strip()}"


def schema(claim: dict) -> dict:
    """The answers of the first pass, with a location next to every quote."""
    def add(node):
        if isinstance(node, dict):
            for v in node.values():
                add(v)
            if "properties" in node:
                node["properties"] = {n: v for k, v in node["properties"].items() for n, v in
                                      ([(k, v), (k[:-len("quote")] + "location", v)] if k.endswith("quote") else [(k, v)])}
                node["required"] = list(node["properties"])
        return node
    return add(copy.deepcopy(describe.schema(claim)))


def sort(answers: dict, claim: dict) -> dict:
    """Where a paper belongs, from {model: [answer, ...]}. Differs from the first pass in one way: what the full text doesn't have is
    missing, not left out, so without an outcome in scope the paper is out of scope."""
    result = directness.combine({m: [directness.reading(a, claim) for a in own] for m, own in answers.items()})
    if result["tier"] == "provisionally_direct" and result["marks"]["outcome"]["mark"] == "off":
        result["tier"] = "out_of_scope"
    return {**result, "reason": directness.reason(result)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg, claim = ft.settings(), describe.load_claim()
    el = cfg["sorting"]
    refs = {i: r for i, r in selected(cfg).items() if tier(r) in el["tiers"]}
    run = Calls(cfg, el, refs, a.yes)
    print(f"{len(refs)} papers to sort on the full text, {len(run.pdf)} with a PDF that can be used.")
    show_left_out(run.left_out)
    spent = run.spent()
    if not run.pdf:
        return
    system, form = ft.prompt(el["prompt"], cfg["extraction"]), schema(claim)
    n = el["readings"]
    make = {(ref, m["id"], i): lambda attempt, ref=ref, m=m, i=i: run.job(
        m, system, questions(claim, refs[ref]["title"]), form, ref, el["max_tokens"], i + n * (attempt - 1), {"step": "sort", "reading": i})
        for ref in run.pdf for m in el["models"] for i in range(1, n + 1)}
    out = ROOT / el["out_dir"]
    try:
        got = run.answers("Sorting", make, el["est_output_tokens"], lambda *_: True)
        if not a.yes:
            raise Stop(NOTHING_TO_SEND)
    except Stop as e:
        print(e)
        return
    per_paper: dict = defaultdict(lambda: defaultdict(list))
    for (ref, m, _), answer in got.items():
        per_paper[ref][m].append(answer)
    # sorted only with every reading in; the others wait for the next run
    done = {ref: own for ref, own in per_paper.items() if sum(map(len, own.values())) == n * len(el["models"])}
    keys = {(j["meta"]["record_id"], j["meta"]["model_id"], j["meta"]["reading"]): j["key"] for j in run.jobs}
    answers = [{"reference": ref, "model_id": m, "reading": i, "key": keys[ref, m, i],
                "answer": json.dumps(ft.without_quotes(got[ref, m, i], run.text[ref]), ensure_ascii=False)} for ref, m, i in got if ref in done]
    rows = []
    for ref, own in done.items():
        r = sort(own, claim)
        rows.append({"reference": ref, "before": tier(refs[ref]), "tier": r["tier"], "reason": r["reason"], "differ": r["differ"],
                     **{e: f"{v['mark']}: {', '.join(v['what'])}".rstrip(": ") for e, v in r["marks"].items()},
                     "models_differ": ", ".join(r["models_differ"]), "sha256": run.pdf[ref]})
    for name, columns, new in (("answers", ANSWERS, answers), ("sorted", SORTED, rows)):
        path = out / f"{name}_fulltext.csv"
        write(path, columns, sorted([r for r in read(path) if r["reference"] not in done] + new, key=lambda r: r["reference"]))
    run.log(out / "calls_fulltext.csv", keep=True)
    run.log_run(out / "runs_fulltext.csv", "config/default.yaml", sorted(done), spent)
    for r in sorted(rows, key=lambda r: (r["tier"], r["reference"])):
        print(f"  {r['tier']}: {r['reference']}  {refs[r['reference']]['title'][:70]}")
    print(f"Sorted {len(done)} of {len(run.pdf)}. Spent ${run.spent():.2f} in all. Results in {el['out_dir']}/.")
    if len(done) < len(run.pdf):
        print("Run again for the rest: " + ", ".join(sorted(set(run.pdf) - set(done))))


if __name__ == "__main__":
    main()
