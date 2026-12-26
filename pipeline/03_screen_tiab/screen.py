"""Screen the references waiting for it: the models describe each title and abstract, and code sorts the study by the
rules in RULES.md.

Works on every reference in references/ that is due for screening, whether one or thousands. Each record is described by
every model x prompt x repeat in the config. Calls go through the cache, so re-running only sends what is missing. Writes
where each study belongs to its reference's file; references whose settings or text have changed since are screened again.
In data/03_screen_tiab/ it writes one row per answer (answers.csv) and the public trace of every call (calls.csv).

Usage:
  python pipeline/03_screen_tiab/screen.py [--limit N] [--yes]
Without --yes it only shows the number of calls and an estimated cost.

With --config it replays a pilot. The pilots have their own table of records and the first question (include, exclude or
unsure); they write decisions.csv and leave the references alone.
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
from pipeline import references  # noqa: E402
from pipeline.lib import describe, directness, llm, screening  # noqa: E402
from pipeline.lib.extraction import clean  # noqa: E402

ANSWERS = ["record_id", "model_id", "prompt_id", "generator", "framing", "repeat", "paper", "exposed", "population",
           "condition", "comparison", "differ", "outcomes", "marks", "quotes_missing", "answer", "stop_reason",
           "served_model", "key", "text", "settings"]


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


def quotes_missing(answer: dict, rec: dict) -> int:
    """How many of the quotes are not in the title or abstract."""
    text = clean(f"{rec['title']}\n{rec['abstract']}").lower()
    quotes = [v for part in (answer, *answer["comparisons"], *answer["outcomes"]) for k, v in part.items()
              if k.endswith("quote") and v.strip()]
    return sum(clean(q).strip("\"'. ").lower() not in text for q in quotes)


def answer_row(meta: dict, rec: dict, call: dict, claim: dict) -> dict:
    row = {**meta, "stop_reason": call["stop_reason"], "served_model": call["served_model"], "key": call["key"]}
    a = call["parsed"]
    if a:
        r = directness.reading(a, claim)
        row |= {q: r[q][1] for q in ("population", "condition", "comparison", "differ", "exposed")}
        row |= {"paper": a["paper"], "outcomes": "; ".join(sorted({c for _, c in r["outcome"][1]})),
                "marks": " / ".join(r[e][0] for e in directness.ELEMENTS), "quotes_missing": quotes_missing(a, rec),
                "answer": json.dumps(a, ensure_ascii=False)}
    return row


def disease(answers: list) -> str:
    """The commonest wording; the shortest if several are equally common."""
    named = Counter(a["disease"].strip() for a in answers if a["disease"].strip())
    return min(named, key=lambda d: (-named[d], len(d), d)) if named else ""


def sort_study(ref: dict, per_model: dict, claim: dict) -> dict:
    """The screening step of one reference, from {model: [answer, ...]}."""
    title_only = not isinstance(ref["abstract"], dict)
    result = directness.combine({m: [directness.reading(a, claim) for a in answers] for m, answers in per_model.items()},
                                title_only)
    why = directness.reason(result)
    if result["tier"] == "unresolved" and set(ref.get("publication_types", [])) & references.NO_DATA_TYPES:
        # a comment often has the title of the study it is about, so the title alone can't show it
        result["tier"], why = "no_own_data", "Has no abstract, and PubMed lists it as a comment or editorial."
    tags = {"strength_training": result["strength_training"]}
    ill = disease([a for answers in per_model.values() for a in answers])
    return {"outcome": result["tier"], "date": references.today(), "by": "screener", "reason": why,
            "marks": result["marks"], "tags": {**tags, **({"disease": ill} if ill else {})},
            "models_differ": result["models_differ"], "answers": result["answers"]}


def record_results(refs: dict, records: list[dict], jobs: list[dict], cache, claim: dict, settings: str) -> None:
    """Write where each study belongs to its reference's file. A reference missing a call, or without a usable answer from
    one of the models, keeps waiting."""
    answers, incomplete = {}, set()
    for j in jobs:
        rid, call = j["meta"]["record_id"], cache.get(j["key"])
        if not call:
            incomplete.add(rid)
            continue
        mine = answers.setdefault(rid, {}).setdefault(j["meta"]["model_id"], [])
        if call["parsed"]:
            mine.append(call["parsed"])
    done = Counter()
    for r in records:
        rid = r["record_id"]
        if rid in incomplete or not all(answers[rid].values()):
            done["still waiting for answers"] += 1
            continue
        ref = refs[rid]
        step = {**sort_study(ref, answers[rid], claim), "text": r["text"], "settings": settings}
        done[step["outcome"]] += 1
        ref["steps"] = {**ref.get("steps", {}), "screening": step}
        ref["steps"] = {k: ref["steps"][k] for k in references.STEPS if k in ref["steps"]}
        references.save(ref, references.REFS)
    print("written to the reference files: " + ", ".join(f"{n} {t}" for t, n in done.most_common()))


def make_jobs(sc: dict, records: list[dict], prompts: list[dict], message, schema: dict) -> list[dict]:
    jobs = []
    for rec in records:
        user = message(rec)
        for m in sc["models"]:
            for pr in prompts:
                for rep in range(1, sc["repeats"] + 1):
                    params = llm.build_params(m["model"], pr["instructions"], user, schema, m["effort"],
                                              sc.get("max_tokens", 8000))
                    jobs.append(llm.make_job(params, rep, {
                        "record_id": rec["record_id"], "model_id": m["id"], "prompt_id": pr["id"],
                        "generator": pr["generator"], "framing": pr["framing"], "repeat": rep}))
    return jobs


def write_rows(out: Path, fields: list[str], rows: list[dict]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def pilot_row(meta: dict, call: dict) -> dict:
    parsed = call["parsed"] or {}
    return {**meta, "decision": parsed.get("decision", "no-answer"), "reason": parsed.get("reason", ""),
            "quote": parsed.get("quote", ""), "stop_reason": call["stop_reason"], "served_model": call["served_model"],
            "key": call["key"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=describe.DEFAULT_CONFIG, type=Path)
    ap.add_argument("--limit", type=int, help="screen only the first N records")
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    sc = cfg["screening"]
    pilot = "records" in sc
    if not pilot and a.config.resolve() != describe.DEFAULT_CONFIG:
        raise SystemExit("Only config/default.yaml writes to the reference files. Give other runs a table of records.")
    prompts = describe.load_prompts(ROOT / cfg["prompts"]["out_dir"])
    cache = llm.Cache(ROOT / sc["cache"])
    if pilot:
        with (ROOT / sc["records"]).open(encoding="utf-8") as f:
            records = list(csv.DictReader(f))
        frozen, schema = screening.frozen(), screening.ANSWER_SCHEMA
        message = lambda rec: screening.user_message(frozen, rec)  # noqa: E731
    else:
        claim = describe.load_claim()
        settings, schema = describe.settings_fingerprint(cfg, claim), describe.schema(claim)
        message = lambda rec: describe.user_message(claim, rec)  # noqa: E731
        refs, records = waiting_references(settings)
        if not records:
            print("No references to screen.")
            return
    if a.limit:
        records = records[:a.limit]

    jobs = make_jobs(sc, records, prompts, message, schema)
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

    calls = [(j, cache.get(j["key"])) for j in jobs if cache.get(j["key"])]
    if pilot:
        out = ROOT / sc["out_dir"] / "decisions.csv"
        fields = ["record_id", "model_id", "prompt_id", "generator", "framing", "repeat",
                  "decision", "reason", "quote", "stop_reason", "served_model", "key"]
        write_rows(out, fields, [pilot_row(j["meta"], c) for j, c in calls])
    else:  # answers pile up over time; each row says which text and settings it belongs to
        out = ROOT / sc["out_dir"] / "answers.csv"
        by_id = {r["record_id"]: r for r in records}
        now = {(j["key"], settings) for j, _ in calls}
        old = []
        if out.exists():
            with out.open(encoding="utf-8") as f:
                old = [r for r in csv.DictReader(f) if (r["key"], r["settings"]) not in now]
        write_rows(out, ANSWERS, old + [
            {**answer_row(j["meta"], by_id[j["meta"]["record_id"]], c, claim),
             "text": by_id[j["meta"]["record_id"]]["text"], "settings": settings} for j, c in calls])
    print(f"wrote {out} ({len(calls)} rows; {len(jobs) - len(calls)} calls not yet answered)")
    llm.write_log(cache, jobs, out.parent / "calls.csv", keep=not pilot)
    print(f"wrote {out.parent / 'calls.csv'} (public trace of the cache)")
    if not pilot:
        record_results(refs, records, jobs, cache, claim, settings)


if __name__ == "__main__":
    main()
