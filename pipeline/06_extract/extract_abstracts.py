"""Extract from the abstracts of the references in the blob: one call per abstract.

    python pipeline/06_extract/extract_abstracts.py [--limit N] [--yes]

Takes every reference in references/ that screening has sent on and no later step has excluded. Settings: `extraction` in
config/default.yaml. Without --yes it only counts the calls and estimates the cost. A reference is done until its text, the
definitions, the prompt or the model changes.

Writes to data/06_extract/:
  values.csv  one row per value, in the format of this stage's README; other references keep their rows
  checks.csv  what the code could not confirm; the rows stay in values.csv
  calls.csv   public trace of the calls
"""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from extract import load_prompts  # noqa: E402
from pipeline import references  # noqa: E402
from pipeline.lib import extraction as x  # noqa: E402
from pipeline.lib import llm  # noqa: E402

COLUMNS = ["id", "reference", "arm", "outcome", "outcome_shared", "time", "field", "value", "unit", "spread", "spread_type",
           "n", "origin", "source", "location", "conflict", "note", "by"]
CHECKS = ["id", "reference", "problem", "field", "value", "location"]
SENT_ON = ("include", "unresolved", "skipped")


def read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def sent_on(ref: dict) -> bool:
    steps = ref.get("steps", {})
    return (steps.get("screening", {}).get("outcome") in SENT_ON
            and steps.get("eligibility", {}).get("outcome") != "exclude")


def ready(refs: dict) -> list[dict]:
    """The references to extract from; says how many are left out and why."""
    left = Counter()
    out = []
    for r in refs.values():
        if "screening" not in r.get("steps", {}):
            left["not screened yet"] += 1
        elif not sent_on(r):
            left["excluded"] += 1
        elif "abstract" not in r:
            left["abstract not found yet"] += 1
        elif r["abstract"] == "none":
            left["has no abstract"] += 1
        else:
            out.append(r)
    print(f"{len(out)} references to extract from. Left out: "
          + (", ".join(f"{n} {why}" for why, n in left.items()) or "none"))
    return out


def problem(row: dict, text: str, tags: dict) -> str:
    """What the code can't confirm about a row; empty if nothing."""
    if row["field"] in tags and row["value"] not in [*tags[row["field"]], "not_in_text"]:
        return "not an allowed value for this tag"
    if not row["quote"].strip():
        return "" if row["value"] == "not_in_text" else "no quote"
    if x.clean(row["quote"]).lower() not in x.clean(text).lower():
        return "quote is not in the abstract"
    have = {n for _, n in x.numbers(x.clean(row["quote"]))}
    if any(n not in have for part in ("value", "spread") for _, n in x.numbers(x.clean(row[part]))):
        return "number is not in the quote"
    return ""


def rows_of(rec: dict | None) -> list[dict]:
    return ((rec or {}).get("parsed") or {}).get("rows", [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, help="only the first N references that are not done")
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    ex = yaml.safe_load(x.CLAIM_CONFIG.read_text(encoding="utf-8"))["extraction"]
    defs, prompt = x.definitions(), ROOT / ex["prompt"]
    system, schema = load_prompts(defs, prompt.parent)[prompt.stem], x.schema(defs)
    out, cache = ROOT / ex["out_dir"], llm.Cache(ROOT / ex["cache"])
    refs = {r["id"]: r for r in ready(references.load_all(references.REFS))}

    def job(ref: dict, attempt: int) -> dict:
        rec = {"title": ref["title"], "abstract": ref["abstract"]["text"]}
        params = llm.build_params(ex["model"]["model"], system, x.user_message(defs, rec), schema, ex["model"]["effort"],
                                  ex["max_tokens"])
        return llm.make_job(params, attempt, {"record_id": ref["id"], "model_id": ex["model"]["id"], "attempt": attempt})

    # done: the last logged call for the reference is the one that would be made now
    last = {json.loads(c["meta"])["record_id"]: c["key"] for c in read(out / "calls.csv")}
    attempts = range(1, ex["attempts"] + 1)
    due = [r for r in refs.values() if last.get(r["id"]) not in {job(r, n)["key"] for n in attempts}][:a.limit]
    todo = [j for j in (job(r, 1) for r in due) if not cache.get(j["key"])]
    batch = ex["mode"] == "batch"
    cost, _ = llm.estimate_cost(todo, ex["est_output_tokens"], batch)
    print(f"{len(refs) - len(due)} not in this run (done, or beyond --limit), {len(due)} in it; {len(todo)} calls to send, "
          f"about ${cost:.2f} ({ex['mode']}).")
    if todo and not a.yes:
        print("Run with --yes to send.")
        return
    if not due:
        return

    # an answer without rows looks valid, so it is asked for again
    jobs, final = [], {}
    waiting = due
    for n in attempts:
        now = [job(r, n) for r in waiting]
        new = [j for j in now if not cache.get(j["key"])]
        if new and not a.yes:
            print(f"{len(new)} answers were empty. Run with --yes to ask again. Nothing written.")
            return
        if new:
            if batch:
                llm.run_batch(new, cache, ROOT / ex["batch_state"])
            else:
                llm.run_direct(new, cache, ex.get("concurrency", 16))
        answered = [j for j in now if cache.get(j["key"])]
        jobs += answered
        final.update({j["meta"]["record_id"]: j for j in answered if rows_of(cache.get(j["key"]))})
        ids = {j["meta"]["record_id"] for j in answered} - set(final)
        waiting = [r for r in waiting if r["id"] in ids]
        if not waiting:
            break

    # a reference whose call failed is not settled: it keeps what it had and stays due
    settled = {*final, *(r["id"] for r in waiting)}
    values = [r for r in read(out / "values.csv") if r["reference"] not in settled]
    checks = [r for r in read(out / "checks.csv") if r["reference"] not in settled]
    for rid, j in final.items():
        text = refs[rid]["title"] + "\n" + refs[rid]["abstract"]["text"]
        for i, r in enumerate(rows_of(cache.get(j["key"])), 1):
            row = {**{c: r.get(c, "") for c in COLUMNS}, "id": f"{rid}-a{i:03d}", "reference": rid, "source": "abstract",
                   "location": r["quote"], "by": ex["model"]["model"]}
            values.append(row)
            why = problem(r, text, defs["tags"])
            if why:
                checks.append({**{c: row.get(c, "") for c in CHECKS}, "problem": why})
    for r in waiting:
        checks.append({**dict.fromkeys(CHECKS, ""), "reference": r["id"], "problem": f"no rows after {ex['attempts']} attempts"})
    write(out / "values.csv", COLUMNS, sorted(values, key=lambda r: r["id"]))
    write(out / "checks.csv", CHECKS, sorted(checks, key=lambda r: (r["reference"], r["id"])))
    llm.write_log(cache, [j for j in jobs if j["meta"]["record_id"] in settled], out / "calls.csv", keep=True)
    print(f"{len(final)} references extracted, {len(due) - len(final)} without an answer. "
          f"{len(values)} rows in all; {len(checks)} listed in checks.csv.")


if __name__ == "__main__":
    main()
