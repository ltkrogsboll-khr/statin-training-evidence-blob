"""Screen records on title and abstract: every record x model x prompt x repeat.

The system prompt is a checked prompt from generate_prompts.py. The user message is fixed by this code:
the claim and the inclusion rule word for word (read from the protocol), the record, and the answer format.
Answers come back in a fixed JSON format (decision, reason, quote).

Usage:
  python pipeline/03_screen_tiab/screen.py --config config/pilot-03_screen_tiab.yaml [--limit N] [--yes]
Without --yes it only counts the calls and estimates the cost. --limit N screens only the first N records.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import llm, protocol  # noqa: E402

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "decision": {"type": "string", "enum": ["include", "exclude", "unsure"]},
        "reason": {"type": "string"},
        "quote": {"type": "string"},
    },
    "required": ["decision", "reason", "quote"],
    "additionalProperties": False,
}


def user_message(proto: dict, rec: dict) -> str:
    abstract = rec["abstract"].strip() or "[No abstract available. Decide on the title alone.]"
    return (f"Claim:\n{proto['claim']}\n\n"
            f"Inclusion rule:\n{proto['inclusion_rule']}\n\n"
            f"Record:\nTitle: {rec['title'].strip()}\nAbstract:\n{abstract}\n\n"
            "Answer with:\n"
            "- decision: include, exclude or unsure\n"
            "- reason: one or two sentences\n"
            "- quote: the words from the title or abstract your decision rests on, copied exactly")


def load_prompts(prompt_dir: Path) -> list[dict]:
    manifest = json.loads((prompt_dir / "manifest.json").read_text())
    out = []
    for p in manifest["prompts"]:
        text = (prompt_dir / p["file"]).read_text(encoding="utf-8")
        _, front, body = text.split("---\n", 2)
        out.append({**p, "front": yaml.safe_load(front), "instructions": body.strip()})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--limit", type=int, help="screen only the first N records")
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    sc = cfg["screening"]
    proto = protocol.load()
    cache = llm.Cache(ROOT / sc["cache"])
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
    missing = 0
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for j in jobs:
            rec = cache.get(j["key"])
            if not rec:
                missing += 1
                continue
            parsed = rec["parsed"] or {}
            w.writerow({**j["meta"], "decision": parsed.get("decision", "no-answer"),
                        "reason": parsed.get("reason", ""), "quote": parsed.get("quote", ""),
                        "stop_reason": rec["stop_reason"], "served_model": rec["served_model"], "key": j["key"]})
    print(f"wrote {out} ({len(jobs) - missing} rows; {missing} calls not yet answered)")
    llm.write_log(cache, jobs, out.parent / "calls.csv")
    print(f"wrote {out.parent / 'calls.csv'} (public trace of the cache)")


if __name__ == "__main__":
    main()
