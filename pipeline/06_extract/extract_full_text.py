"""Extract from full texts: one strong model extracts, small models check without seeing the values, and what they answer
differently gets a second look (pipeline/06_extract/methods.md).

    python pipeline/06_extract/extract_full_text.py --config config/pilot-06_extract-fulltext.yaml [--yes]

So far only for the pilot, which runs it for each model under `compare` and puts errors into a copy of one extraction. The run for
the blob is added when the pilot has been read. The PDFs must be in the folder `files` names, as <reference id>.pdf, and
pdftotext and pdfinfo (poppler) installed.

Without --yes it sends nothing: it shows the calls of the next step and an estimate for all of them. With --yes it goes on until it is
done, or stops before a step that could take the total above `max_cost`. What has been sent is cached and never paid for twice.

Writes to out_dir:
  <model>/rows.csv      the rows as extracted, without quotes
  <model>/checks.csv    one line per row: how the checks answered, whether the quote was found, and the second look
  <model>/gaps.csv      values that enough checks found and the extraction lacks
  <model>/values.csv    the rows after the second look, for the models that get one
  planted.csv           the errors put in, and whether the checks caught them
  differences.csv       where two models differ, as A and B; which is which is in differences_key.csv
  right_answers.csv     the right answers against each model's rows
  summary.md            counts and costs
  calls.csv             public trace of the calls
"""

import argparse
import csv
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import extraction as x  # noqa: E402
from pipeline.lib import full_text as ft  # noqa: E402
from pipeline.lib import llm  # noqa: E402

ROW_COLUMNS = ["id", "reference", *[c for c in ft.COLUMNS if c != "quote"], "by"]
CHECK_COLUMNS = ["id", "reference", "same", "other", "unclear", "differs_in", "other_answers", "quote", "second_look", "reason", "status"]
GAP_COLUMNS = ["reference", "found_by", *[c for c in ft.COLUMNS if c != "quote"], "second_look", "reason"]
ANSWER_COLUMNS = ["id", "reference", "what", "value", "field", "arm_has", "outcome_has", "time", "spread_type", "expect", "location", "trap"]
TIMEOUT = 1200  # seconds; a whole paper takes longer than an abstract
# Output tokens per call for the estimate, including thinking. Guesses until the pilot has run.
EST_CHECK, EST_SECOND_LOOK = 12000, 12000


class Stop(Exception):
    """Nothing more can be done in this run."""


def write(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, columns, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


class Run:
    def __init__(self, cfg: dict, send: bool):
        self.cfg, self.ex, self.send = cfg, cfg["extraction"], send
        self.defs = x.definitions()
        self.tags = self.defs["tags"]
        self.cache = llm.Cache(ROOT / self.ex["cache"])
        self.jobs: list[dict] = []
        self.pdf, self.text = {}, {}
        for ref in cfg["only"]:
            path = ROOT / cfg["files"] / f"{ref}.pdf"
            if not path.exists():
                raise SystemExit(f"The PDF is missing: {path.relative_to(ROOT)}")
            self.pdf[ref] = llm.add_pdf(path, ft.pages(path))
            self.text[ref] = ft.pdf_text(path)

    # -------------------------------------------------------------- calls
    def is_batch(self, model: dict) -> bool:
        return self.cfg["mode"] == "batch" and model["id"] not in self.cfg.get("direct", [])

    def job(self, model: dict, system: str, message: str, schema: dict, ref: str, max_tokens: int, repeat: int, meta: dict) -> dict:
        params = llm.pdf_params(llm.build_params(model["model"], system, message, schema, model["effort"], max_tokens), self.pdf[ref])
        return llm.make_job(params, repeat, {"record_id": ref, "model_id": model["id"], **meta})

    def cost(self, jobs: list[dict], est: int) -> float:
        direct = set(self.cfg.get("direct", []))
        batch = [j for j in jobs if self.cfg["mode"] == "batch" and j["meta"]["model_id"] not in direct]
        rest = [j for j in jobs if j not in batch]
        return llm.estimate_cost(batch, est, True)[0] + llm.estimate_cost(rest, est, False)[0]

    def spent(self) -> float:
        return sum(llm.actual_cost(r) for r in self.cache.items.values())

    def ask(self, name: str, jobs: list[dict], est: int) -> None:
        """Send what is not cached. Raises Stop if something is left without an answer."""
        self.jobs += jobs
        todo = list({j["key"]: j for j in jobs if not self.cache.get(j["key"])}.values())
        if not todo:
            return
        cost, spent = self.cost(todo, est), self.spent()
        print(f"{name}: {len(todo)} calls to send, about ${cost:.2f}. Spent so far ${spent:.2f}.", flush=True)
        if not self.send:
            raise Stop("Run with --yes to send.")
        if spent + cost > self.cfg["max_cost"]:
            raise Stop(f"That could take the total above max_cost (${self.cfg['max_cost']}). Nothing sent.")
        direct = set(self.cfg.get("direct", []))
        batch = [j for j in todo if self.cfg["mode"] == "batch" and j["meta"]["model_id"] not in direct]
        llm.run_direct([j for j in todo if j not in batch], self.cache, self.cfg["concurrency"], TIMEOUT)
        if batch:
            llm.run_batch(batch, self.cache, ROOT / self.ex["batch_state"])
        left = [j for j in todo if not self.cache.get(j["key"])]
        if left:
            raise Stop(f"{len(left)} calls got no answer. Run again to send them again.")

    def answer(self, job: dict) -> dict | None:
        rec = self.cache.get(job["key"]) or {}
        if rec and rec.get("parsed") is None:
            print(f"  no usable answer ({rec.get('stop_reason')}): {job['meta']}")
        return rec.get("parsed")

    # -------------------------------------------------------------- steps
    def extract(self, models: list[dict]) -> dict:
        system, schema = ft.prompt(self.ex["prompt"], self.ex), ft.rows_schema(self.defs)
        jobs = {(m["id"], ref): self.job(m, system, ft.reader_message(self.defs), schema, ref, self.ex["max_tokens"], 1, {"step": "extract"})
                for m in models for ref in self.pdf}
        self.ask("Extraction", list(jobs.values()), self.ex["est_output_tokens"])
        out = {}
        for (mid, ref), j in jobs.items():
            rows = (self.answer(j) or {}).get("rows", [])
            if not rows:
                raise Stop(f"{mid} gave no rows for {ref}. Look at the answer in the cache before going on.")
            out[mid, ref] = [{**r, "id": f"{ref}-f{i:03d}", "reference": ref, "by": j["params"]["model"]} for i, r in enumerate(rows, 1)]
        return out

    def check(self, sets: dict) -> dict:
        """The checks of each set of rows: how each row was answered, and the gaps. A set is known by its name and paper."""
        c = self.ex["checks"]
        look, gaps = (ft.prompt(c[k], self.ex) for k in ("look_up_prompt", "gaps_prompt"))
        plan, jobs = {}, []
        for (name, ref), rows in sets.items():
            qs = ft.questions(rows, self.tags)
            two = [("look up", look, ft.look_up_message(self.defs, rows, qs), ft.LOOK_UP_SCHEMA),
                   ("gaps", gaps, ft.gaps_message(self.defs, self.ex, rows), ft.rows_schema(self.defs))]
            made = {step: [self.job(m, system, message, schema, ref, c["max_tokens"], n, {"step": step, "rows_of": name})
                           for m in self.cfg["small_models"] for n in range(1, c["readings"] + 1)]
                    for step, system, message, schema in two}
            plan[name, ref] = (qs, made)
            jobs += made["look up"] + made["gaps"]
        self.ask("Checks", jobs, EST_CHECK)
        return {key: {"tally": ft.tally(qs, [self.answer(j) for j in made["look up"]], c["figure_tolerance"]),
                      "gaps": ft.find_gaps(sets[key], [self.answer(j) for j in made["gaps"]], c["gap_at"])}
                for key, (qs, made) in plan.items()}

    def second_look(self, sets: dict, checks: dict, models: dict) -> dict:
        """The rulings on each set: number -> ruling, with the row or gap it is about."""
        jobs, plan = [], {}
        for (mid, ref), rows in sets.items():
            got = checks[mid, ref]
            disputes = [{"row": r, "others": got["tally"][r["id"]]["others"]} for r in rows
                        if got["tally"][r["id"]]["other"] >= self.ex["checks"]["object_at"]]
            disputes += [{"row": None, "gap": g, "others": [ft._show(g["row"])]} for g in got["gaps"]]
            for i, d in enumerate(disputes, 1):
                d["number"] = str(i)
            plan[mid, ref] = (disputes, None)
            if disputes:
                j = self.job(models[mid], ft.prompt(self.ex["second_look_prompt"], self.ex),
                             ft.second_look_message(self.defs, self.ex, disputes), ft.second_look_schema(self.defs), ref,
                             self.ex["checks"]["max_tokens"], 1, {"step": "second look"})
                plan[mid, ref] = (disputes, j)
                jobs.append(j)
        self.ask("Second look", jobs, EST_SECOND_LOOK)
        out = {}
        for key, (disputes, j) in plan.items():
            rulings = {r["number"].strip().rstrip("."): r for r in ((self.answer(j) or {}).get("rulings", []) if j else [])}
            out[key] = [{**d, "ruling": rulings.get(d["number"])} for d in disputes]
        return out


def settle(rows: list[dict], disputes: list[dict]) -> tuple[list[dict], dict]:
    """The rows after the second look, and row id -> (ruling, reason, status). A ruling that doesn't fit, such as a change
    without a row, counts as cannot_tell. The row then stays, and is disputed."""
    out, notes, added = [], {}, []
    by_id = {d["row"]["id"]: d for d in disputes if d["row"]}
    for r in rows:
        d = by_id.get(r["id"])
        if not d:
            out.append(r)
            continue
        g = d["ruling"] or {}
        what, new = g.get("ruling", "cannot_tell"), g.get("row") or []
        if what not in ("keep", "change", "remove") or (what == "change" and len(new) != 1):
            what = "cannot_tell"
        notes[r["id"]] = (what, g.get("reason", ""), "disputed" if what in ("keep", "cannot_tell") else {"change": "changed", "remove": "removed"}[what])
        if what != "remove":
            out.append({**r, **new[0]} if what == "change" else r)
    for d in disputes:
        g = d["ruling"] or {}
        if d["row"] is None and g.get("ruling") == "add" and len(g.get("row") or []) == 1:
            added.append(g["row"][0])
    ref, by = rows[0]["reference"], rows[0]["by"]
    out += [{**r, "id": f"{ref}-f{len(rows) + i:03d}", "reference": ref, "by": by} for i, r in enumerate(added, 1)]
    return out, notes


# ------------------------------------------------------------------ what the pilot shows

def _has(words: str, text: str) -> bool:
    """Whether any of the words, with | between, is in the text."""
    return any(w.strip().lower() in text.lower() for w in words.split("|") if w.strip())


def right_answers(path: Path, sets: dict, tags: dict) -> list[dict]:
    """Each right answer against each model's rows. `expect` is `row` (it must be there) or `no row`. Code looks for the numbers and
    shows what the row calls them; whether that is right is for whoever reads it."""
    if not path.exists():
        return []
    out = []
    with path.open(newline="", encoding="utf-8") as f:
        answers = list(csv.DictReader(f))
    for a in answers:
        for (mid, ref), rows in sets.items():
            if ref != a["reference"]:
                continue
            want = ft.signed(a["value"])
            fit = [r for r in rows if ft.signed(r["value"]) == want] if want[1] else [r for r in rows if a["value"].lower() == r["value"].strip().lower()]
            if a["field"]:
                fit = [r for r in fit if r["field"] in a["field"].split("|")]
            if a["arm_has"]:
                fit = [r for r in fit if _has(a["arm_has"], r["arm"])]
            if a["outcome_has"]:
                fit = [r for r in fit if _has(a["outcome_has"], r["outcome"] + " " + r["note"])]
            if a["time"]:
                fit = [r for r in fit if r["time"] in a["time"].split("|")]
            if a["spread_type"]:
                fit = [r for r in fit if r["spread_type"] in a["spread_type"].split("|")]
            ok = bool(fit) == (a["expect"] == "row")
            out.append({**a, "model": mid, "as_expected": "yes" if ok else "no", "rows": "; ".join(r["id"] for r in fit[:5])})
    return out


def report(run: Run, sets: dict, checks: dict, looks: dict, planted: list[dict]) -> None:
    out, ex, tags = ROOT / run.ex["out_dir"], run.ex, run.tags
    at = ex["checks"]["object_at"]
    clean = lambda r: ft.without_quotes(r, run.text[r["reference"]])  # noqa: E731
    lines = ["# Pilot: extraction from full texts", "", "Written by `extract_full_text.py`. What it means is for whoever reads the files.", "",
             "| Model | Paper | Rows | Looked up | Sent back | Gaps | Quotes not found |", "|---|---|---|---|---|---|---|"]
    models = [m["id"] for m in ex["compare"]]
    for mid in models:
        rows_out, checks_out, gaps_out, values = [], [], [], []
        for ref in run.pdf:
            rows, got, disputes = sets[mid, ref], checks[mid, ref], looks.get((mid, ref))
            after, notes = settle(rows, disputes) if disputes is not None else (rows, {})
            values += after
            rows_out += rows
            quotes = {r["id"]: ft.quote_status(r, run.text[ref]) for r in rows}
            for r in rows:
                t, (what, why, status) = got["tally"][r["id"]], notes.get(r["id"], ("", "", ""))
                checks_out.append({"id": r["id"], "reference": ref, **{k: t[k] for k in ("same", "other", "unclear")},
                                   "differs_in": "; ".join(f"{k} ({n})" for k, n in t["differs_in"].most_common()),
                                   "other_answers": " | ".join(t["others"]), "quote": quotes[r["id"]], "second_look": what, "reason": why,
                                   "status": status or ("sent back" if t["other"] >= at else "")})
            ruled = [d["ruling"] or {} for d in disputes or [] if d["row"] is None]
            for i, g in enumerate(got["gaps"]):
                r = ruled[i] if i < len(ruled) else {}
                gaps_out.append({**g["row"], "reference": ref, "found_by": len(g["by"]), "second_look": r.get("ruling", ""), "reason": r.get("reason", "")})
            lines.append(f"| {mid} | {ref} | {len(rows)} | {sum(ft.looked_up(r, tags) for r in rows)} | "
                         f"{sum(got['tally'][r['id']]['other'] >= at for r in rows)} | {len(got['gaps'])} | "
                         f"{sum('not found' in q for q in quotes.values())} |")
        write(out / mid / "rows.csv", ROW_COLUMNS, [clean(r) for r in rows_out])
        write(out / mid / "checks.csv", CHECK_COLUMNS, [clean(r) for r in checks_out])
        write(out / mid / "gaps.csv", GAP_COLUMNS, [clean(r) for r in gaps_out])
        if mid in ex["second_look"]:
            write(out / mid / "values.csv", ROW_COLUMNS, [clean(r) for r in values])

    write(out / "planted.csv", ["reference", "kind", "rows", "was", "now", "caught"], [clean(p) for p in planted])
    lines += ["", "## Errors put in", "", "| Kind | Put in | Caught |", "|---|---|---|"]
    kinds = Counter(p["kind"] for p in planted)
    lines += [f"| {k} | {n} | {sum(p['caught'] == 'yes' for p in planted if p['kind'] == k)} |" for k, n in kinds.items()]

    diffs, key = [], []
    one, two = models[:2]
    show = lambda r: ft._show(r) if r else "no row"  # noqa: E731
    for ref in run.pdf:
        rng = random.Random(f"names-{ref}")
        for d in ft.pair_up(sets[one, ref], sets[two, ref], tags):
            n = f"d{len(diffs) + 1}"
            a_is_one = rng.random() < 0.5
            a, b = (d["a"], d["b"]) if a_is_one else (d["b"], d["a"])
            diffs.append(clean({"number": n, "reference": ref, "differs_in": d["differs_in"], "A": show(a), "B": show(b)}))
            key.append({"number": n, "A": one if a_is_one else two, "B": two if a_is_one else one})
    write(out / "differences.csv", ["number", "reference", "differs_in", "A", "B"], diffs)
    write(out / "differences_key.csv", ["number", "A", "B"], key)
    lines += ["", f"## Where {one} and {two} differ", "", "| In | Places |", "|---|---|"]
    lines += [f"| {k} | {n} |" for k, n in Counter(d["differs_in"] for d in diffs).most_common()]

    ra = [{"list": by, **r} for by, path in ex["right_answers"].items() for r in right_answers(ROOT / path, sets, tags)]
    if ra:
        write(out / "right_answers.csv", list(ra[0]), ra)
        lines += ["", "## Right answers", "", "| List by | Model | As expected | Of |", "|---|---|---|---|"]
        for by in dict.fromkeys(r["list"] for r in ra):
            for m in models:
                mine = [r["as_expected"] for r in ra if r["list"] == by and r["model"] == m]
                lines.append(f"| {by} | {m} | {mine.count('yes')} | {len(mine)} |")

    lines += ["", "## Cost", "", "At list prices, from the tokens used.", "", "| Step | Model | Calls | Cost |", "|---|---|---|---|"]
    costs: dict = {}
    for j in {j["key"]: j for j in run.jobs}.values():
        rec = run.cache.get(j["key"])
        c = costs.setdefault((j["meta"]["step"], j["meta"]["model_id"]), [0, 0.0])
        c[0] += 1
        c[1] += llm.actual_cost(rec)
    lines += [f"| {s} | {m} | {n} | ${c:.2f} |" for (s, m), (n, c) in costs.items()]
    lines.append(f"| **All** | | {sum(n for n, _ in costs.values())} | **${sum(c for _, c in costs.values()):.2f}** |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def estimate_rest(run: Run) -> str:
    """A rough figure for everything after the extraction, before there are any rows to ask about."""
    ex, pages = run.ex, sum(llm.PDFS[d][1] for d in run.pdf.values())
    n, sets = len(run.pdf), len(ex["compare"]) + 1  # one more set for the planted errors
    tin = pages / n * llm.PDF_PAGE_TOKENS + 15000

    def call(model, est):
        pin, pout = llm.PRICES[model["model"]]
        return (tin * pin + est * pout) / 1e6 * (0.5 if run.is_batch(model) else 1)

    checks = sum(call(m, EST_CHECK) for m in run.cfg["small_models"]) * ex["checks"]["readings"] * 2 * sets * n
    looks = sum(call(m, EST_SECOND_LOOK) for m in ex["compare"] if m["id"] in ex["second_look"]) * n
    return f"After that, checks about ${checks:.2f} and the second look about ${looks:.2f}."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg = ft.settings(a.config)
    if "compare" not in cfg["extraction"] or "only" not in cfg:
        raise SystemExit("Only the pilot can be run so far: give its settings with --config.")
    run = Run(cfg, a.yes)
    ex, models = run.ex, {m["id"]: m for m in cfg["extraction"]["compare"]}
    try:
        try:
            sets = run.extract(list(models.values()))
        except Stop:
            if not a.yes:
                print(estimate_rest(run))
            raise
        source, planted, with_errors = ex["planted_errors"], [], {}
        for ref in run.pdf:
            rows, errors = ft.plant(sets[source["in"], ref], run.tags, source["per_paper"], f"{ref}-1")
            with_errors[f"{source['in']} with errors", ref] = rows
            planted += [{**p, "reference": ref} for p in errors]
        every = run.check({**sets, **with_errors})
        for p in planted:
            got = every[f"{source['in']} with errors", p["reference"]]
            p["caught"] = "yes" if ft.caught(p, got["tally"], got["gaps"], ex["checks"]["object_at"]) else "no"
            p.update(rows=" ".join(p["rows"]), was=ft._show(p["was"]), now="" if p["kind"] == "row removed" else ft._show(p["now"]))
        chosen = {k: v for k, v in sets.items() if k[0] in ex["second_look"]}
        looks = run.second_look(chosen, every, models)
        report(run, sets, every, looks, planted)
        print(f"Done. Spent ${run.spent():.2f} in all. Results in {ex['out_dir']}/.")
    except Stop as e:
        print(e)
    sent = [j for j in run.jobs if run.cache.get(j["key"])]
    if sent:
        llm.write_log(run.cache, list({j["key"]: j for j in sent}.values()), ROOT / ex["out_dir"] / "calls.csv")


if __name__ == "__main__":
    main()
