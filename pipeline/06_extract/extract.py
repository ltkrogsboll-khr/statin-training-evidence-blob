"""Extract from abstracts: every record x model x prompt x repeat.

The system prompt is a checked prompt from generate_prompts.py. The user message is fixed by code: the definitions word
for word from this stage's README, the rules for the task, and the title and abstract.

Usage:
  python pipeline/06_extract/extract.py --config config/pilot-06_extract.yaml [--yes]
Without --yes it only counts the calls and estimates the cost. Pilot only: it reads a table of records and leaves the
reference files alone.
"""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import extraction, llm  # noqa: E402


def load_records(ex: dict) -> list[dict]:
    with (ROOT / ex["records"]).open(encoding="utf-8") as f:
        recs = {r["record_id"]: r for r in csv.DictReader(f)}
    return [recs[i] for i in ex["only"]]


def build_jobs(cfg: dict) -> list[dict]:
    ex, prompt_dir = cfg["extraction"], ROOT / cfg["prompts"]["out_dir"]
    manifest = json.loads((prompt_dir / "manifest.json").read_text())
    defs = extraction.definitions()
    blank = extraction.user_message(defs, {"title": "[the title]", "abstract": "[the abstract]"})
    if hashlib.sha256(blank.encode()).hexdigest()[:12] != manifest["task_hash"]:
        raise SystemExit("The definitions have changed since the prompts were written. Run generate_prompts.py again.")
    schema, jobs = extraction.schema(defs), []
    prompts = {p["id"]: (prompt_dir / p["file"]).read_text(encoding="utf-8").split("---\n", 2)[2].strip()
               for p in manifest["prompts"]}
    for rec in load_records(ex):
        user = extraction.user_message(defs, rec)
        for m in ex["models"]:
            for pid, text in prompts.items():
                params = llm.build_params(m["model"], text, user, schema, m["effort"], ex["max_tokens"])
                jobs += [llm.make_job(params, rep, {"record_id": rec["record_id"], "model_id": m["id"],
                                                    "prompt_id": pid, "repeat": rep})
                         for rep in range(1, ex["repeats"] + 1)]
    return jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    ex = cfg["extraction"]
    cache, jobs = llm.Cache(ROOT / ex["cache"]), build_jobs(cfg)
    mode = {m["id"]: m.get("mode", ex["mode"]) for m in ex["models"]}
    todo = [j for j in jobs if not cache.get(j["key"])]
    print(f"{len(jobs)} calls; {len(jobs) - len(todo)} cached, {len(todo)} to send.")
    cost, send = 0, {}
    for how in ("direct", "batch"):
        send[how] = [j for j in todo if mode[j["meta"]["model_id"]] == how]
        subtotal, per_model = llm.estimate_cost(send[how], ex["est_output_tokens"], how == "batch")
        cost += subtotal
        for model, (n, c) in per_model.items():
            print(f"  {model}: {n} calls, about ${c:.2f} ({how})")
    if todo and not a.yes:
        print(f"Estimated cost about ${cost:.2f}. Run with --yes to send.")
        return
    if todo:
        failed = llm.run_direct(send["direct"], cache, ex["concurrency"])
        if send["batch"]:
            failed += llm.run_batch(send["batch"], cache, ROOT / ex["batch_state"])
        print(f"sent; {failed} did not succeed (not cached, will be retried on the next run)")

    out = ROOT / ex["out_dir"]
    out.mkdir(parents=True, exist_ok=True)
    n = unanswered = 0
    with (out / "values.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["reference", "model_id", "prompt_id", "repeat", "row", *extraction.COLUMNS, "key"],
                           lineterminator="\n")
        w.writeheader()
        for j in jobs:
            rec, m = cache.get(j["key"]), j["meta"]
            if not rec or rec["parsed"] is None:
                unanswered += 1
                continue
            for i, r in enumerate(rec["parsed"]["rows"], 1):
                n += 1
                w.writerow({"reference": m["record_id"], "model_id": m["model_id"], "prompt_id": m["prompt_id"],
                            "repeat": m["repeat"], "row": i, **r, "key": j["key"]})
    llm.write_log(cache, jobs, out / "calls.csv")
    print(f"wrote {n} rows to {out / 'values.csv'}; {unanswered} calls without a usable answer")


if __name__ == "__main__":
    main()
