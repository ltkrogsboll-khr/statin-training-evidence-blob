"""Run several approaches to extraction on the same abstracts.

    python pipeline/04_extract/approaches.py --config pilots/04_extract-abstracts-3-approaches/config.yaml [--yes]

An approach is a set of models and prompts, a number of readings, and either the whole task in one call or two steps: first the study
and its groups, then the results. Both steps see the whole text. All readings in the second step get the same list of
groups, taken from the first step's most typical answer (see groups()).

Without --yes it only counts the calls and estimates the cost. The second step can't be built before the first is
answered, so its cost is estimated with an empty list of groups. Writes values.csv and calls.csv for each approach.
"""

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from extract import load_prompts, load_records, send  # noqa: E402
from pipeline.lib import extraction as x  # noqa: E402
from pipeline.lib import llm  # noqa: E402


def rows_of(rec: dict | None) -> list[dict]:
    return ((rec or {}).get("parsed") or {}).get("rows", [])


def groups(answers: list[list[dict]]) -> str:
    """The groups for the second step, one per line. Every group has a `statin` row, so each answer gives a number of groups
    with and without a statin. The first answer with the most common pair of numbers is used."""
    lists = []
    for rows in answers:
        g = {}
        for r in rows:
            if r["field"] == "statin" and " vs " not in r["arm"]:
                g.setdefault(x.clean(r["arm"]), x.clean(r["value"]))
        lists.append(g)
    kind = [(sum(v.lower() == "none" for v in g.values()), sum(v.lower() != "none" for v in g.values())) for g in lists]
    if not kind:
        return "- (none)"
    chosen = lists[kind.index(Counter(kind).most_common(1)[0][0])]
    return "\n".join(f"- {name} (statin: {statin})" for name, statin in chosen.items()) or "- (none)"


def step_jobs(cfg: dict, ap: dict, step: str, defs: dict, listed: dict) -> list[dict]:
    ex = cfg["extraction"]
    prompts = load_prompts(defs, ROOT / cfg["prompts"]["out_dir"] / step, step)
    prompts = {pid: t for pid, t in prompts.items() if pid in ap["prompts"]}  # those that passed the check
    repeats, left = divmod(ap["readings"], len(ap["models"]) * len(prompts))
    if left:
        raise SystemExit(f"{ap['id']}, {step}: {ap['readings']} readings can't be shared equally by the models and prompts.")
    models = {m["id"]: m for m in ex["models"]}
    schema, jobs = x.schema(defs, step), []
    for rec in load_records(ex):
        user = x.user_message(defs, rec, step, listed.get(rec["record_id"], ""))
        reading = 0
        for mid in ap["models"]:
            for pid in prompts:
                params = llm.build_params(models[mid]["model"], prompts[pid], user, schema, models[mid]["effort"],
                                          ex["max_tokens"])
                for rep in range(1, repeats + 1):
                    reading += 1
                    jobs.append(llm.make_job(params, rep, {
                        "record_id": rec["record_id"], "approach": ap["id"], "step": step, "reading": reading,
                        "model_id": mid, "prompt_id": pid, "repeat": rep}))
    return jobs


def write(cache: llm.Cache, jobs: list[dict], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    empty = 0
    with (out / "values.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["reference", "step", "reading", "model_id", "prompt_id", "repeat", "row", *x.COLUMNS, "key"],
                           lineterminator="\n")
        w.writeheader()
        for j in jobs:
            rec, m = cache.get(j["key"]), j["meta"]
            empty += not rec or rec["parsed"] is None
            for i, r in enumerate(rows_of(rec), 1):
                w.writerow({"reference": m["record_id"], **{k: m[k] for k in ("step", "reading", "model_id", "prompt_id", "repeat")},
                            "row": i, **r, "key": j["key"]})
    llm.write_log(cache, jobs, out / "calls.csv")
    print(f"wrote {out}; {empty} calls without a usable answer")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    ex, defs = cfg["extraction"], x.definitions()
    cache, all_jobs, listed = llm.Cache(ROOT / ex["cache"]), {p["id"]: [] for p in ex["approaches"]}, {}
    cost = 0
    # first everything that needs no groups, together; then the second steps
    for first in (True, False):
        now = []
        for p in ex["approaches"]:
            for step in p["steps"]:
                if (step != "results") == first:
                    jobs = step_jobs(cfg, p, step, defs, listed.get(p["id"], {}))
                    all_jobs[p["id"]] += jobs
                    now += jobs
        print("First calls:" if first else "Second step of the split task:")
        cost += send(now, cache, ex, a.yes)
        if a.yes and any(not cache.get(j["key"]) for j in now):
            raise SystemExit("Some calls did not succeed. Run again to retry them before going on.")
        for p in ex["approaches"]:
            if first and "study" in p["steps"]:
                by_ref = {}
                for j in all_jobs[p["id"]]:
                    by_ref.setdefault(j["meta"]["record_id"], []).append(rows_of(cache.get(j["key"])))
                listed[p["id"]] = {ref: groups(answers) for ref, answers in by_ref.items()}
    if cost:
        print(f"Estimated cost about ${cost:.2f}. Run with --yes to send.")
        return
    for aid, jobs in all_jobs.items():
        write(cache, jobs, ROOT / ex["out_dir"] / aid)


if __name__ == "__main__":
    main()
