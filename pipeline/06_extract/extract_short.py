"""The short extraction of indirect studies from their abstracts: each model fills in the form, and code makes it rows.

    python pipeline/06_extract/extract_short.py [--config FILE] [--yes]

Settings: `short_extraction` in config/default.yaml or the file given. Takes the references its `select` picks that the
comprehensive extraction does not take, or those listed in `only`. Without --yes it only counts the calls and estimates the
cost. A reference is done until its text, the form, the categories or the models change.

Writes to out_dir:
  values_short.csv  one row per value from every answer, with the columns of values.csv
  places.csv        where each study's results belong, and whether the models agree
  checks_short.csv  what the code could not confirm; the rows stay
  calls_short.csv   public trace of the calls
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from extract import send  # noqa: E402
from extract_abstracts import COLUMNS, read, write  # noqa: E402
from pipeline import references  # noqa: E402
from pipeline.lib import describe, extraction, llm, short  # noqa: E402

VALUES = [*COLUMNS, "reading"]
PLACES = ["reference", "population", "condition", "comparison", "outcome", "tissue", "tier", "status", "found_by"]
CHECKS = ["reference", "by", "reading", "problem", "where"]


def chosen(cfg: dict) -> list[dict]:
    refs = references.load_all(references.REFS)
    if "only" in cfg:
        return [refs[i] for i in cfg["only"]]
    long = extraction.selection()
    picked = [r for r in refs.values() if extraction.selected(r, cfg["select"]) and not extraction.selected(r, long)]
    out = [r for r in picked if isinstance(r.get("abstract"), dict)]
    print(f"{len(out)} references for the short extraction; {len(picked) - len(out)} left out without an abstract.")
    return out


def jobs_for(ref: dict, cfg: dict, claim: dict) -> list[dict]:
    system, schema = short.form(claim), short.schema(claim)
    return [llm.make_job(llm.build_params(m["model"], system, short.user_message(ref), schema, m["effort"], cfg["max_tokens"]),
                         n, {"record_id": ref["id"], "model_id": m["id"], "reading": n})
            for m in cfg["models"] for n in range(1, cfg["readings"] + 1)]


def results(ref: dict, jobs: list[dict], cache, claim: dict) -> tuple[list, list, list]:
    """Rows, places and checks for one reference whose calls are all answered."""
    values, checks, answers = [], [], {}
    text = ref["title"] + "\n" + ref["abstract"]["text"]
    for j in jobs:
        m, a = j["meta"], cache.get(j["key"])["parsed"]
        by = {"by": m["model_id"], "reading": m["reading"]}
        answers.setdefault(m["model_id"], []).append(a)
        for i, r in enumerate(short.rows(a, claim["exposure"]["name"]), 1):
            values.append({**dict.fromkeys(VALUES, ""), **{k: v for k, v in r.items() if k in VALUES}, **by,
                           "id": f"{ref['id']}-s-{m['model_id']}-{m['reading']}-{i:03d}", "reference": ref["id"],
                           "source": "abstract", "location": r["quote"]})
        checks += [{"reference": ref["id"], **by, "problem": p, "where": w} for p, w in short.problems(a, text)]
        if not a["results"]:
            checks.append({"reference": ref["id"], **by, "problem": "nothing to extract, says the model", "where": ""})
    return values, [{"reference": ref["id"], **p} for p in short.combine(answers, claim)], checks


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, default=describe.DEFAULT_CONFIG)
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args(argv)
    cfg, claim = yaml.safe_load(a.config.read_text(encoding="utf-8"))["short_extraction"], describe.load_claim()
    cache, out = llm.Cache(ROOT / cfg["cache"]), ROOT / cfg["out_dir"]
    refs = {r["id"]: r for r in chosen(cfg)}
    jobs = {i: jobs_for(r, cfg, claim) for i, r in refs.items()}

    # done: the logged calls for the reference are the ones that would be made now
    logged = {}
    for c in read(out / "calls_short.csv"):
        logged.setdefault(json.loads(c["meta"])["record_id"], set()).add(c["key"])
    due = [i for i in refs if logged.get(i) != {j["key"] for j in jobs[i]}]
    print(f"{len(refs) - len(due)} done, {len(due)} to do.")
    if not due:
        return
    wanted = [j for i in due for j in jobs[i]]
    if cost := send(wanted, cache, cfg, a.yes):
        print(f"Estimated cost about ${cost:.2f}. Run with --yes to send.")
        return

    ready = [i for i in due if all((cache.get(j["key"]) or {}).get("parsed") for j in jobs[i])]
    parts = {"values_short.csv": VALUES, "places.csv": PLACES, "checks_short.csv": CHECKS}
    new = {name: [] for name in parts}
    for i in ready:
        for name, rows in zip(parts, results(refs[i], jobs[i], cache, claim)):
            new[name] += rows
    for name, columns in parts.items():
        kept = [r for r in read(out / name) if r["reference"] not in ready]
        write(out / name, columns, sorted(kept + new[name], key=lambda r: r["reference"]))
    old = {k for i in ready for k in logged.get(i, ())}
    log = out / "calls_short.csv"
    if old:  # calls that a new form or model has replaced
        rows = read(log)
        write(log, list(rows[0]), [r for r in rows if r["key"] not in old])
    llm.write_log(cache, [j for i in ready for j in jobs[i]], log, keep=True)
    print(f"{len(ready)} references written to {out}; {len(due) - len(ready)} without all their answers, still to do.")


if __name__ == "__main__":
    main()
