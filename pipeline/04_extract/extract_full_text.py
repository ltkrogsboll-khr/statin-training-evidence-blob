"""Extract from full texts: one strong model extracts, a small one checks without seeing the values, and what it answers
differently gets a second look (pipeline/04_extract/methods.md).

    python pipeline/04_extract/extract_full_text.py [--yes]                     # the blob
    python pipeline/04_extract/extract_full_text.py --config config/... [--yes]   # a pilot, on the papers it names

Takes the papers that the abstract showed to be direct, and those that sorting on the full text (pipeline/02_sort/) sent on. The PDFs must be
in the folder `files` names, as <reference id>.pdf, and pdftotext and pdfinfo (poppler) installed. Settings: `full_text` in
config/default.yaml.

Without --yes it sends nothing: it shows the calls of the next step and an estimate for all of them. With --yes it goes on until it is
done, or stops before a step that could take the total above `max_cost`. What has been sent is cached and never paid for twice.
A paper that could not be read or checked is listed and left out, and the others go on.

Writes to data/04_extract/:
  rows_fulltext.csv      the rows as extracted
  values_fulltext.csv    the rows after the second look
  checks_fulltext.csv    one line per row: how the checks answered, whether the quote was found, and the second look
  readings_fulltext.csv  every answer of every check, from which the other counts can be made again
  papers_fulltext.csv    one line per paper: the hash of the PDF, and how many rows were checked, agreed on, changed and disputed
  calls_fulltext.csv     public trace of the calls
  runs_fulltext.csv      one line per run: when, with which version, what it cost and what was left out
A pilot writes to its own folder: these files without `_fulltext`, and
  planted.csv           errors put into a copy of the rows: whether the checks caught them and the second look corrected them
  differences.csv       where the rows differ from an earlier extraction by the same model
  right_answers.csv     the right answers against the rows
  summary.md            counts and costs
"""

import argparse
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline import references  # noqa: E402
from pipeline.lib import extraction as x  # noqa: E402
from pipeline.lib import full_text as ft  # noqa: E402
from pipeline.lib import llm  # noqa: E402
from pipeline.lib.full_text_calls import NOTHING_TO_SEND, Calls, Stop, read, selected, show_left_out, tier, write  # noqa: E402

ROW_COLUMNS = ["id", "reference", *[c for c in ft.COLUMNS if c != "quote"], "by"]
CHECK_COLUMNS = ["id", "reference", "same", "other", "unclear", "no_answer", "differs_in", "other_answers", "quote", "second_look",
                 "reason", "status"]
PLANTED_COLUMNS = ["reference", "kind", "rows", "was", "now", "caught", "second_look", "corrected"]
READING_COLUMNS = ["id", "reference", "rows_of", "model", "reading", "asked_as", "result", "differs_in", "answer", "value", "unit",
                   "spread", "spread_type", "n", "location", "note", "call"]
PAPER_COLUMNS = ["reference", "sha256", "pages", "extracted_by", "checked_by", "rows", "asked_blind", "blind_all_same", "asked_as_statement",
                 "statement_all_same", "sent_back", "changed", "removed", "disputed", "call"]
MIN_ANSWERED = 0.95  # share of the questions a check must answer to count


def papers(cfg: dict) -> tuple[list[str], dict]:
    """The papers to extract from, and those that still have to be sorted on the full text."""
    el, refs = cfg["sorting"], selected(cfg)
    done = {r["reference"]: r for r in read(ROOT / el["out_dir"] / "sorted_fulltext.csv")}
    take, wait = [], {}
    for i, r in refs.items():
        if tier(r) not in el["tiers"]:
            take.append(i)
        elif i not in done:
            wait[i] = "not sorted on the full text yet"
        elif done[i]["tier"] in el["extract"]:
            take.append(i)
    return take, wait


class Run(Calls):
    def __init__(self, cfg: dict, refs, send: bool):
        super().__init__(cfg, cfg["extraction"], refs, send)
        self.defs = x.definitions()
        self.tags = self.defs["tags"]
        known = references.load_all(references.REFS)
        self.abstract_read = {r: isinstance(known.get(r, {}).get("abstract"), dict) for r in self.pdf}

    def drop(self, ref: str, why: str) -> None:
        self.left_out[ref] = why
        self.pdf.pop(ref, None)

    def extract(self) -> dict:
        """Paper -> its rows. A paper without an answer is left out."""
        ex, m = self.ex, self.ex["model"]
        system, schema = ft.prompt(ex["prompt"], ex), ft.rows_schema(self.defs)
        got = self.answers("Extraction", {
            ref: lambda n, ref=ref: self.job(m, system, ft.reader_message(self.defs, self.abstract_read[ref]), schema, ref,
                                             ex["max_tokens"], n, {"step": "extract"})
            for ref in self.pdf}, ex["est_output_tokens"], lambda _, a: bool(a["rows"]))
        for ref in set(self.pdf) - set(got):
            self.drop(ref, "no usable extraction; run again if the call failed")
        return {ref: [{**r, "id": f"{ref}-f{i:03d}", "reference": ref, "by": m["model"]} for i, r in enumerate(got[ref]["rows"], 1)]
                for ref in self.pdf}

    def check(self, sets: dict) -> dict:
        """The checks of each set of rows, by (name, paper) as in `sets`. A set without all its checks is left out."""
        c = self.ex["checks"]
        system, plan, make = ft.prompt(c["look_up_prompt"], self.ex), {}, {}
        for (name, ref), rows in sets.items():
            plan[name, ref] = qs = ft.questions(rows, self.tags)
            message = ft.look_up_message(self.defs, rows, qs)
            for n in range(1, c["readings"] + 1):
                make[name, ref, n] = lambda attempt, n=n, message=message, ref=ref, name=name: self.job(
                    c["model"], system, message, ft.LOOK_UP_SCHEMA, ref, c["max_tokens"], n + c["readings"] * (attempt - 1),
                    {"step": "look up", "rows_of": name})

        def usable(key, a):
            qs = plan[key[:2]]
            said = {i["number"].strip().rstrip(".") for i in a["values"] + a["statements"]}
            return len(said & set(qs)) >= MIN_ANSWERED * len(qs)

        got = self.answers("Checks", make, c["est_output_tokens"], usable)
        out = {}
        for key, qs in plan.items():
            mine = [got[*key, n] for n in range(1, c["readings"] + 1) if (*key, n) in got]
            if len(mine) == c["readings"]:
                out[key] = ft.tally(qs, mine, c["figure_tolerance"])
        return out

    def second_look(self, sets: dict, checks: dict) -> dict:
        """The rulings on each set that was checked: the rows sent back, each with its ruling (None if there was no answer)."""
        ex, make, plan = self.ex, {}, {}
        system, schema = ft.prompt(ex["second_look_prompt"], ex), ft.second_look_schema(self.defs)
        for key, tallies in checks.items():
            name, ref = key
            plan[key] = [{"number": str(i), "row": r, "others": tallies[r["id"]]["others"]} for i, r in enumerate(
                (r for r in sets[key] if tallies[r["id"]]["other"] >= ex["checks"]["object_at"]), 1)]
            if plan[key]:
                message = ft.second_look_message(self.defs, ex, plan[key], self.abstract_read[ref])
                make[key] = lambda n, message=message, ref=ref, name=name: self.job(
                    ex["model"], system, message, schema, ref, ex["checks"]["max_tokens"], n, {"step": "second look", "rows_of": name})
        got = self.answers("Second look", make, ex["est_second_look_tokens"],
                           lambda key, a: {d["number"] for d in plan[key]} <= {_number(r) for r in a["rulings"]})
        out = {}
        for key, disputes in plan.items():
            if disputes and key not in got:
                continue  # not settled; the caller lists it
            rulings = {_number(r): r for r in got[key]["rulings"]} if disputes else {}
            out[key] = [{**d, "ruling": rulings.get(d["number"])} for d in disputes]
        return out

    def estimate_rest(self) -> str:
        """A rough figure for what follows the extraction, before there are any rows to ask about."""
        ex, c = self.ex, self.ex["checks"]
        sets = 2 if "planted_errors" in ex else 1

        def call(model, pages, est):
            pin, pout = llm.PRICES[model["model"]]
            return ((pages * llm.PDF_PAGE_TOKENS + 15000) * pin + est * pout) / 1e6 * (0.5 if self.cfg["mode"] == "batch" else 1)

        pages = [llm.PDFS[d][1] for d in self.pdf.values()]
        checks = sum(call(c["model"], p, c["est_output_tokens"]) for p in pages) * c["readings"] * sets
        looks = sum(call(ex["model"], p, ex["est_second_look_tokens"]) for p in pages) * sets
        return f"After that, checks about ${checks:.2f} and the second look at most about ${looks:.2f}."


def _number(ruling: dict) -> str:
    return ruling["number"].strip().rstrip(".")


def settle(rows: list[dict], disputes: list[dict]) -> tuple[list[dict], dict]:
    """The rows after the second look, and row id -> (ruling, reason, status). A ruling that doesn't fit, such as a change
    without a row, counts as cannot_tell. The row then stays, and is disputed."""
    out, notes = [], {}
    by_id = {d["row"]["id"]: d["ruling"] or {} for d in disputes}
    for r in rows:
        if r["id"] not in by_id:
            out.append(r)
            continue
        g = by_id[r["id"]]
        what, new = g.get("ruling", "cannot_tell"), g.get("row") or []
        if what == "change" and len(new) != 1:
            what = "cannot_tell"
        notes[r["id"]] = (what, g.get("reason", ""), {"change": "changed", "remove": "removed"}.get(what, "disputed"))
        if what != "remove":
            out.append({**r, **new[0]} if what == "change" else r)
    return out, notes


def check_rows(rows: list[dict], tallies: dict, notes: dict, text: str) -> list[dict]:
    out = []
    for r in rows:
        t, (what, why, status) = tallies[r["id"]], notes.get(r["id"], ("", "", ""))
        out.append({"id": r["id"], "reference": r["reference"], **{k: t[k] for k in ("same", "other", "unclear", "no_answer")},
                    "differs_in": "; ".join(f"{k} ({n})" for k, n in t["differs_in"].most_common()),
                    "other_answers": " | ".join(t["others"]), "quote_found": ft.quote_status(r, text), "second_look": what,
                    "reason": why, "status": status})
    # `quote` is where the published file says whether the quote was found; the quote itself is never written
    return [{**{k: v for k, v in ft.without_quotes(r, text).items() if k != "quote_found"}, "quote": r["quote_found"]} for r in out]


def reading_rows(run: Run, key: tuple, tallies: dict) -> list[dict]:
    """Every answer of every check of one set of rows."""
    name, ref = key
    return [ft.without_quotes({**a, "id": i, "reference": ref, "rows_of": name, "model": run.ex["checks"]["model"]["model"],
                               "call": run.used["Checks", (name, ref, a["reading"])]}, run.text[ref])
            for i, t in tallies.items() for a in t["each"]]


def paper_line(run: Run, ref: str, rows: list[dict], tallies: dict, notes: dict) -> dict:
    kind = {r["id"]: q["kind"] for q in ft.questions(rows, run.tags).values() for r in q["rows"]}
    status, n = Counter(s for _, _, s in notes.values()), run.ex["checks"]["readings"]
    same = Counter(kind[i] for i, t in tallies.items() if t["same"] == n)
    asked, digest = Counter(kind.values()), run.pdf[ref]
    return {"reference": ref, "sha256": digest, "pages": llm.PDFS[digest][1], "extracted_by": run.ex["model"]["model"],
            "checked_by": run.ex["checks"]["model"]["model"], "rows": len(rows), "asked_blind": asked["value"], "blind_all_same": same["value"],
            "asked_as_statement": asked["statement"], "statement_all_same": same["statement"], "sent_back": len(notes),
            "changed": status["changed"], "removed": status["removed"], "disputed": status["disputed"], "call": run.used["Extraction", ref]}


# ------------------------------------------------------------------ pilots: how good it is

def _has(words: str, text: str) -> bool:
    """Whether any of the words, with | between, is in the text."""
    return any(w.strip().lower() in text.lower() for w in words.split("|") if w.strip())


def right_answers(path: Path, rows_of: dict) -> list[dict]:
    """Each right answer against the rows. `expect` is `row` (it must be there) or `no row`. Code looks for the numbers and what
    the row calls them; whether a miss is an error is for whoever reads it."""
    out = []
    for a in read(path):
        if a["reference"] not in rows_of:
            continue
        want = ft.signed(a["value"])
        fit = [r for r in rows_of[a["reference"]]
               if (ft.signed(r["value"]) == want if want[1] else r["value"].strip().lower() == a["value"].lower())
               and (not a["field"] or r["field"] in a["field"].split("|"))
               and (not a["arm_has"] or _has(a["arm_has"], r["arm"]))
               and (not a["outcome_has"] or _has(a["outcome_has"], r["outcome"] + " " + r["note"]))
               and (not a["time"] or r["time"] in a["time"].split("|"))
               and (not a["spread_type"] or r["spread_type"] in a["spread_type"].split("|"))]
        out.append({**a, "as_expected": "yes" if bool(fit) == (a["expect"] == "row") else "no", "rows": "; ".join(r["id"] for r in fit[:5])})
    return out


def report(run: Run, sets: dict, checks: dict, looks: dict, planted: list[dict]) -> None:
    out, ex = ROOT / run.ex["out_dir"], run.ex
    rows_of = {ref: rows for (name, ref), rows in sets.items() if name == "rows"}
    clean = lambda r: ft.without_quotes(r, run.text[r["reference"]])  # noqa: E731
    lines = ["# Pilot: extraction from full texts", "", "Written by `extract_full_text.py`. What it means is for whoever reads the files.", "",
             "| Paper | Rows | Looked up blind | Sent back | Changed | Removed | Kept, disputed |", "|---|---|---|---|---|---|---|"]
    for ref, rows in rows_of.items():
        if ("rows", ref) not in looks:
            lines.append(f"| {ref} | {len(rows)} | not checked | | | | |")
            continue
        status = Counter(s for _, _, s in settle(rows, looks["rows", ref])[1].values())
        blind = sum(len(q["rows"]) for q in ft.questions(rows, run.tags).values() if q["kind"] == "value")
        lines.append(f"| {ref} | {len(rows)} | {blind} | {len(looks['rows', ref])} | {status['changed']} | {status['removed']} | {status['disputed']} |")

    for p in planted:
        key = ("rows with errors", p["reference"])
        if key in checks:
            p["caught"] = "yes" if ft.caught(p, checks[key], ex["checks"]["object_at"]) else "no"
        if key in looks:
            after, notes = settle(sets[key], looks[key])
            p["second_look"] = "; ".join(notes[i][0] for i in p["rows"] if i in notes)
            p["corrected"] = "yes" if ft.corrected(p, {r["id"]: r for r in after}) else "no"
    write(out / "planted.csv", PLANTED_COLUMNS, [clean({**p, "rows": " ".join(p["rows"]), **{k: " | ".join(ft._show(r) for r in p[k])
                                                                                           for k in ("was", "now")}}) for p in planted])
    lines += ["", "## Errors put in", "", "| Kind | Put in | Caught by the checks | Corrected by the second look |", "|---|---|---|---|"]
    for kind in dict.fromkeys(p["kind"] for p in planted):
        mine = [p for p in planted if p["kind"] == kind]
        lines.append(f"| {kind} | {len(mine)} | " + " | ".join(str(sum(p.get(k) == "yes" for p in mine)) for k in ("caught", "corrected")) + " |")

    earlier = [r for r in read(ROOT / ex["earlier"]) if r["reference"] in rows_of] if "earlier" in ex else []
    if earlier:
        show = lambda r: ft._show(r) if r else "no row"  # noqa: E731
        diffs = [clean({"reference": ref, "differs_in": d["differs_in"], "earlier": show(d["a"]), "now": show(d["b"])})
                 for ref, rows in rows_of.items()
                 for d in ft.pair_up([r for r in earlier if r["reference"] == ref], rows, run.tags)]
        write(out / "differences.csv", ["reference", "differs_in", "earlier", "now"], diffs)
        n_then, n_now = (sum(ft.looked_up(r, run.tags) for r in rows) for rows in (earlier, [r for rows in rows_of.values() for r in rows]))
        lines += ["", "## Differences from the earlier extraction", "", f"Rows with a number: {n_then} then, {n_now} now.", "",
                  "| In | Places |", "|---|---|"]
        lines += [f"| {k} | {n} |" for k, n in Counter(d["differs_in"] for d in diffs).most_common()]

    ra = [{"list": by, **r} for by, path in ex.get("right_answers", {}).items() for r in right_answers(ROOT / path, rows_of)]
    if ra:
        write(out / "right_answers.csv", list(ra[0]), ra)
        lines += ["", "## Right answers", "", "| List by | As expected | Of |", "|---|---|---|"]
        for by in dict.fromkeys(r["list"] for r in ra):
            mine = [r["as_expected"] for r in ra if r["list"] == by]
            lines.append(f"| {by} | {mine.count('yes')} | {len(mine)} |")
    lines += ["", "## Cost", "", "At list prices, from the tokens used.", "", *run.costs()]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, help="the settings of a pilot; without it, the run is for the blob")
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg = ft.settings(a.config)
    if "compare" in cfg["extraction"]:
        raise SystemExit("That pilot was run with an older version of this script; its settings say which.")
    pilot = a.config is not None
    if pilot and ("only" not in cfg or cfg["extraction"]["out_dir"] == ft.settings()["extraction"]["out_dir"]):
        raise SystemExit("A pilot must name its papers (only) and have a folder of its own (out_dir).")
    take, wait = (cfg["only"], {}) if pilot else papers(cfg)
    run = Run(cfg, take, a.yes)
    ex, suffix = run.ex, "" if pilot else "_fulltext"
    print(f"{len(run.pdf)} papers to extract from.")
    show_left_out({**run.left_out, **wait})
    before, spent, done, new = set(run.left_out), run.spent(), [], False
    try:
        try:
            got = run.extract()
        except Stop:
            if not a.yes:
                print(run.estimate_rest())
            raise
        sets, planted = {("rows", ref): rows for ref, rows in got.items()}, []
        if "planted_errors" in ex:
            for ref, rows in got.items():
                sets["rows with errors", ref], errors = ft.plant(rows, run.tags, ex["planted_errors"], f"{ref}-2")
                planted += [{**p, "reference": ref} for p in errors]
        checks = run.check(sets)
        looks = run.second_look(sets, checks)
        if not a.yes:
            raise Stop(NOTHING_TO_SEND)
        for ref in got:
            if ("rows", ref) not in looks:
                run.left_out[ref] = "not checked or settled; run again if a call failed"
        done = [ref for ref in got if ("rows", ref) in looks]
        out = ROOT / ex["out_dir"]
        had = {r["reference"]: r for r in read(out / f"papers{suffix}.csv")}
        values, lines, as_read, per_paper = [], [], [], []
        for ref in done:
            after, notes = settle(got[ref], looks["rows", ref])
            values += [ft.without_quotes(r, run.text[ref]) for r in after]
            as_read += [ft.without_quotes(r, run.text[ref]) for r in got[ref]]
            lines += check_rows(got[ref], checks["rows", ref], notes, run.text[ref])
            per_paper.append(paper_line(run, ref, got[ref], checks["rows", ref], notes))
        new = any({k: str(v) for k, v in p.items()} != had.get(p["reference"]) for p in per_paper)
        each = [r for key, tallies in checks.items() if key[1] in done for r in reading_rows(run, key, tallies)]
        for name, columns, rows in (("rows", ROW_COLUMNS, as_read), ("values", ROW_COLUMNS, values), ("checks", CHECK_COLUMNS, lines),
                                    ("readings", READING_COLUMNS, each), ("papers", PAPER_COLUMNS, per_paper)):
            path = out / f"{name}{suffix}.csv"
            # a paper that isn't in this run, or didn't get through it, keeps the rows it had
            write(path, columns, sorted([r for r in read(path) if r["reference"] not in done] + rows,
                                        key=lambda r: (r["reference"], r.get("id", ""))))
        if pilot:
            report(run, sets, checks, looks, planted)
        print(f"Done: {len(done)} papers, {len(values)} rows. Spent ${run.spent():.2f} in all. Results in {ex['out_dir']}/.")
        show_left_out({r: w for r, w in run.left_out.items() if r not in before})
    except Stop as e:
        print(e)
    if not a.yes:
        return  # an estimate writes nothing
    run.log(ROOT / ex["out_dir"] / f"calls{suffix}.csv", keep=not pilot)
    run.left_out.update(wait)
    run.log_run(ROOT / ex["out_dir"] / f"runs{suffix}.csv", str(a.config.resolve().relative_to(ROOT)) if pilot else "config/default.yaml", done, spent, new)


if __name__ == "__main__":
    main()
