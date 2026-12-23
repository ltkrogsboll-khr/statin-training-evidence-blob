"""Screen on title and abstract: every record x model x prompt x repeat.

By default it screens the references waiting for screening (references/) and writes each result to the reference's
file. A run whose settings name a table of records (the pilots) screens that table and leaves the references alone.

The system prompt is a checked prompt from generate_prompts.py. The user message is fixed by this code:
the claim and the inclusion rule word for word (read from METHODS.md), the record, and the answer format.
Answers come back in a fixed JSON format (decision, reason, quote).

Usage:
  python pipeline/03_screen_tiab/screen.py [--config config/default.yaml] [--limit N] [--yes]
Without --yes it only counts the calls and estimates the cost. --limit N screens only the first N records.
"""

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline import references  # noqa: E402
from pipeline.lib import llm, methods  # noqa: E402
from pipeline.lib.screening import (ANSWER_SCHEMA, DECISIONS, DEFAULT_CONFIG, deciding_rule, load_prompts,  # noqa: E402
                                    outcome, settings_fingerprint, user_message)



def waiting_references(settings: str) -> tuple[dict, list[dict]]:
    """All references, and those waiting for screening as records. One whose abstract hasn't been found yet stays
    waiting: it is not screened on its title alone."""
    refs = references.load_all(references.REFS)
    waiting = [r for r in refs.values() if references.due(r, settings) == "screening"]
    held = [r for r in waiting if "abstract" not in r]
    for r in held:
        print(f"  not screened, abstract not found yet: {r['id']}")
    return refs, [{"record_id": r["id"], "title": r["title"], "text": references.fingerprint(r),
                   "abstract": r["abstract"]["text"] if isinstance(r["abstract"], dict) else ""}
                  for r in waiting if r not in held]


def record_results(refs: dict, records: list[dict], jobs: list[dict], cache, cfg: dict, settings: str) -> None:
    """Write each decision to its reference's file. A reference missing an answer keeps waiting."""
    why = {"include": cfg["combine"]["clear_include"]["description"],
           "unresolved": "Sent on, but not a clear include.",
           "exclude": f"Not sent on by the rule: {deciding_rule(cfg)['description']}"}
    counts, incomplete = {}, set()
    for j in jobs:
        rid, model = j["meta"]["record_id"], j["meta"]["model_id"]
        rec = cache.get(j["key"])
        if not rec:
            incomplete.add(rid)
            continue
        d = (rec["parsed"] or {}).get("decision", "no-answer")
        counts.setdefault(rid, {}).setdefault(model, Counter())[d] += 1
    done = Counter()
    for r in records:
        rid = r["record_id"]
        result = outcome(counts.get(rid, {}), cfg, bool(r["abstract"])) if rid not in incomplete else "no-answer"
        done[result] += 1
        if result == "no-answer":
            continue
        ref = refs[rid]
        ref["steps"] = {**ref.get("steps", {}), "screening": {
            "outcome": result, "date": references.today(), "by": "screener", "reason": why[result],
            "counts": {m: {d: c[d] for d in (*DECISIONS, "no-answer") if d != "no-answer" or c[d]}
                       for m, c in counts[rid].items()},
            "text": r["text"], "settings": settings}}
        ref["steps"] = {k: ref["steps"][k] for k in references.STEPS if k in ref["steps"]}
        references.save(ref, references.REFS)
    print(f"written to the reference files: {done['include']} include, {done['unresolved']} unresolved, "
          f"{done['exclude']} exclude; "
          f"{done['no-answer']} still waiting for answers")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=DEFAULT_CONFIG, type=Path)
    ap.add_argument("--limit", type=int, help="screen only the first N records")
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    sc = cfg["screening"]
    proto = methods.load()
    cache = llm.Cache(ROOT / sc["cache"])
    from_refs = "records" not in sc
    if from_refs:
        settings = settings_fingerprint(cfg)
        if settings != settings_fingerprint(yaml.safe_load(DEFAULT_CONFIG.read_text())):
            raise SystemExit("Only config/default.yaml writes to the reference files. Give other runs a table of records.")
        refs, records = waiting_references(settings)
        if not records:
            print("No references to screen.")
            return
    else:
        with (ROOT / sc["records"]).open(encoding="utf-8") as f:
            records = list(csv.DictReader(f))
    if a.limit:
        records = records[:a.limit]
    prompts = load_prompts(ROOT / cfg["prompts"]["out_dir"])

    jobs = []
    for rec in records:
        user = user_message(proto, rec)
        for m in sc["models"]:
            for pr in prompts:
                for rep in range(1, sc["repeats"] + 1):
                    params = llm.build_params(m["model"], pr["instructions"], user, ANSWER_SCHEMA, m["effort"],
                                              sc.get("max_tokens", 8000))
                    jobs.append(llm.make_job(params, rep, {
                        "record_id": rec["record_id"], "model_id": m["id"], "prompt_id": pr["id"],
                        "generator": pr["generator"], "framing": pr["framing"], "repeat": rep}))

    todo = [j for j in jobs if not cache.get(j["key"])]
    batch = sc.get("mode", "batch") == "batch"
    cost, per_model = llm.estimate_cost(todo, sc.get("est_output_tokens", 800), batch)
    print(f"{len(records)} records x {len(sc['models'])} models x {len(prompts)} prompts x {sc['repeats']} repeats "
          f"= {len(jobs)} calls; {len(jobs) - len(todo)} cached, {len(todo)} to send ({sc.get('mode', 'batch')}).")
    for model, (n, c) in per_model.items():
        print(f"  {model}: {n} calls, about ${c:.2f}")
    if todo and not a.yes:
        print(f"Estimated cost about ${cost:.2f}. Run with --yes to send.")
        return
    if todo:
        if batch:
            failed = llm.run_batch(todo, cache, ROOT / sc["batch_state"])
        else:
            failed = llm.run_direct(todo, cache, sc.get("concurrency", 16))
        print(f"sent; {failed} did not succeed (not cached, will be retried on the next run)")

    out = ROOT / sc["out_dir"] / "decisions.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    fields = ["record_id", "model_id", "prompt_id", "generator", "framing", "repeat",
              "decision", "reason", "quote", "stop_reason", "served_model", "key"]
    old = []
    if from_refs:  # answers pile up over time; each row says which text and settings it belongs to
        fields += ["text", "settings"]
        now = {(j["key"], settings) for j in jobs if cache.get(j["key"])}
        if out.exists():
            with out.open(encoding="utf-8") as f:
                old = [r for r in csv.DictReader(f) if (r["key"], r["settings"]) not in now]
    extra = {r["record_id"]: {"text": r["text"], "settings": settings} for r in records} if from_refs else {}
    missing = 0
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(old)
        for j in jobs:
            rec = cache.get(j["key"])
            if not rec:
                missing += 1
                continue
            parsed = rec["parsed"] or {}
            w.writerow({**j["meta"], "decision": parsed.get("decision", "no-answer"),
                        "reason": parsed.get("reason", ""), "quote": parsed.get("quote", ""),
                        "stop_reason": rec["stop_reason"], "served_model": rec["served_model"], "key": j["key"],
                        **extra.get(j["meta"]["record_id"], {})})
    print(f"wrote {out} ({len(jobs) - missing} rows; {missing} calls not yet answered)")
    llm.write_log(cache, jobs, out.parent / "calls.csv", keep=from_refs)
    print(f"wrote {out.parent / 'calls.csv'} (public trace of the cache)")
    if from_refs:
        record_results(refs, records, jobs, cache, cfg, settings)


if __name__ == "__main__":
    main()
