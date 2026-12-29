"""Tests of the extraction from full texts with made-up answers. They call no model and change no file in the repository.

    python -m unittest discover tests
"""

import base64
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "pipeline" / "04_extract"), str(ROOT / "pipeline" / "02_sort")]
import extract_full_text as run_ft  # noqa: E402
import sort_full_text  # noqa: E402
from pipeline.lib import describe, extraction, llm  # noqa: E402
from pipeline.lib import full_text as ft  # noqa: E402

PILOT = ROOT / "pilots" / "04_extract-fulltext-2" / "config.yaml"
DEFS = extraction.definitions()
TAGS = DEFS["tags"]
PAPER = ("Fitness rose from 26.1 (SD 4.0) to 28.7 (SD 4.2) with exercise. With statin it was 25.4 (SD 3.9) before and 25.8 "
         "(SD 4.1) after. The change differed between groups (P < 0.005). All participants trained five days a week for twelve weeks.")


def row(arm="exercise", time="before", value="26.1", spread="4.0", field="mean", outcome="VO2peak", **more):
    base = {**dict.fromkeys(ft.COLUMNS, ""), "arm": arm, "outcome": outcome, "time": time, "field": field, "value": value,
            "unit": "ml/kg/min", "spread": spread, "spread_type": "SD" if spread else "none", "origin": "own", "source": "text",
            "location": "Results, p. 3", "quote": value}
    return {**base, **more}


ROWS = [row(), row(time="after", value="28.7", spread="4.2"), row("statin", value="25.4", spread="3.9"),
        row("statin", "after", "25.8", "4.1"),
        row("statin vs exercise", "change", "< 0.005", "", "p_between", unit="", quote="P < 0.005"),
        row("exercise", "", "none", "", "statin", "", unit="", quote="with exercise"),
        row("statin", "", "simvastatin", "", "statin", "", unit="", quote="With statin"),
        row("statin vs exercise", "", "randomised", "", "tag_statin_assignment", "", unit="", quote="")]


def numbered(rows=ROWS):
    return [{**r, "id": f"r-f{i:03d}", "reference": "r", "by": "m"} for i, r in enumerate(rows, 1)]


def looked_up(rows, wrong=None):
    """A checker's answer that agrees with every row, except those in `wrong` (row id -> value)."""
    values, statements = [], []
    for n, q in ft.questions(rows, TAGS).items():
        r = q["rows"][0]
        if q["kind"] == "value":
            values.append({"number": n, "answer": "found", "value": (wrong or {}).get(r["id"], r["value"]), "unit": "", "spread": r["spread"],
                           "spread_type": r["spread_type"], "n": "", "location": "p. 3", "note": ""})
        else:
            statements.append({"number": n, "answer": "supported", "location": "p. 3", "note": ""})
    return {"values": values, "statements": statements}


class Pdf(unittest.TestCase):
    def test_hash_in_the_call_and_file_when_sent(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "a.pdf"
            path.write_bytes(b"%PDF-1.4 made up")
            digest = llm.add_pdf(path, 2)
            for model in ("claude-opus-5-6", "gpt-6-luna"):
                p = llm.pdf_params(llm.build_params(model, "s", "question", {}, "medium"), digest)
                self.assertIn(digest, json.dumps(p))
                sent = json.dumps(llm.sendable(p))
                self.assertIn(base64.b64encode(b"%PDF-1.4 made up").decode(), sent)
                self.assertNotIn(digest, sent)
                self.assertLess(sent.index("base64"), sent.index("question"))
                self.assertGreater(llm.estimate_cost([llm.make_job(p, 1, {})], 0, False)[0], 0)
            path.write_bytes(b"another file")
            with self.assertRaises(SystemExit):
                llm.sendable(p)

    def test_calls_without_pdf_are_as_before(self):
        p = llm.build_params("claude-opus-5-6", "s", "u", {}, "medium")
        self.assertIs(llm.sendable(p), p)


class Asking(unittest.TestCase):
    def test_checkers_are_not_shown_the_values(self):
        rows = numbered()
        message = ft.look_up_message(DEFS, rows, ft.questions(rows, TAGS))
        asked = message[message.index("Values to look up"):message.index("Statements to check")]
        for v in ("26.1", "28.7", "25.4", "25.8", "0.005"):
            self.assertNotIn(v, asked)

    def test_rows_that_ask_the_same(self):
        def dose(value, note, **more):
            return row("statin", "", value, "", "dose", "", unit="mg/day", note=note, **more)
        kinds = lambda rows: [(q["kind"], len(q["rows"])) for q in ft.questions(numbered(rows), TAGS).values()]  # noqa: E731
        # told apart by the drug, and the question doesn't show a number that is in a note
        rows = [dose("40", "simvastatin"), dose("20", "atorvastatin")]
        self.assertEqual(kinds(rows), [("value", 1)] * 2)
        self.assertIn("about: atorvastatin", str(ft.questions(numbered(rows), TAGS)))
        self.assertNotIn("about", ft.questions(numbered([dose("40", "40 mg in the abstract")]), TAGS)["v1"]["text"])
        # the same drug twice, and a value with two spreads: shown as statements, with what sets them apart
        self.assertEqual(kinds([dose("10", "simvastatin"), dose("20", "simvastatin")]), [("statement", 1)] * 2)
        two = [row(spread="4.0"), row(spread="24.1 to 28.1", spread_type="CI95")]
        self.assertEqual(kinds(two), [("statement", 1)] * 2)
        self.assertIn("spread 24.1 to 28.1 (CI95)", str(ft.questions(numbered(two), TAGS)))
        # two values that contradict each other share a question
        self.assertEqual(kinds([row(conflict="a"), row(value="27", conflict="a")]), [("value", 2)])

    def test_abstract_that_has_not_been_read(self):
        self.assertNotIn("has not been read", ft.reader_message(DEFS))
        self.assertIn("has not been read", ft.reader_message(DEFS, False))
        ex = ft.settings(PILOT)["extraction"]
        d = [{"number": "1", "row": numbered()[0], "others": ["27"]}]
        self.assertNotIn("has not been read", ft.second_look_message(DEFS, ex, d))
        self.assertIn("has not been read", ft.second_look_message(DEFS, ex, d, False))

    def test_prompts_are_filled_in(self):
        ex = ft.settings(PILOT)["extraction"]
        text = ft.prompt(ex["prompt"], ex)
        self.assertNotIn("{", text)
        self.assertNotIn("<!--", text)
        self.assertIn("maximal or peak oxygen uptake", text)
        self.assertNotIn("blood lipids", text)


class Comparing(unittest.TestCase):
    def answer(self, **more):
        return {"answer": "found", "value": "26.1", "unit": "", "spread": "4.0", "spread_type": "SD", "n": "", "location": "", "note": "", **more}

    def test_compare(self):
        r = row()
        for change, result in [({}, ("same", "")), ({"value": "26.2"}, ("other", "value")), ({"value": "-26.1"}, ("other", "sign")),
                               ({"spread": "4.1"}, ("other", "spread")), ({"spread_type": "SE"}, ("other", "spread type")),
                               ({"answer": "unclear"}, ("unclear", "")), ({"answer": "not_in_paper"}, ("other", "not in the paper"))]:
            self.assertEqual(ft.compare(r, self.answer(**change), 0.1), result)
        self.assertEqual(ft.compare(row(source="figure"), self.answer(value="27", spread=""), 0.1), ("same", ""))
        p = row(field="p_between", value="P < 0.005", spread="")
        self.assertEqual(ft.compare(p, self.answer(value="<0.005", spread="", spread_type="none"), 0.1), ("same", ""))
        self.assertEqual(ft.compare(p, self.answer(value="0.005", spread="", spread_type="none"), 0.1), ("other", "sign"))

    def test_two_values_in_the_paper(self):
        rows = numbered([row(value="18", spread="", field="n_completed", conflict="n"), row(value="19", spread="", field="n_completed", conflict="n")])
        t = ft.tally(ft.questions(rows, TAGS), [looked_up(rows)] * 6, 0.1)
        self.assertEqual((t["r-f001"]["same"], t["r-f002"]["unclear"], t["r-f002"]["other"]), (6, 6, 0))

    def test_a_skipped_question_is_not_an_answer(self):
        rows = numbered()
        a = looked_up(rows)
        t = ft.tally(ft.questions(rows, TAGS), [a, {**a, "values": a["values"][1:]}], 0.1)["r-f001"]
        self.assertEqual((t["same"], t["no_answer"], t["other"]), (1, 1, 0))


class Planting(unittest.TestCase):
    def test_errors_are_caught_by_checks_that_are_right(self):
        rows = numbered()
        wrong, planted = ft.plant(rows, TAGS, 6, "seed")
        self.assertEqual(rows, numbered())
        self.assertGreaterEqual(len({p["kind"] for p in planted}), 4)
        used = [i for p in planted for i in p["rows"]]
        self.assertEqual(len(used), len(set(used)))
        truth = {r["id"]: r for r in rows}
        qs = ft.questions(wrong, TAGS)
        answers = []
        for _ in range(6):
            a = {"values": [], "statements": []}
            for n, q in qs.items():
                r, t = q["rows"][0], truth[q["rows"][0]["id"]]
                if q["kind"] == "value":
                    a["values"].append({"number": n, "answer": "found", "value": t["value"], "unit": "", "spread": t["spread"],
                                        "spread_type": t["spread_type"], "n": "", "location": "", "note": ""})
                else:
                    a["statements"].append({"number": n, "answer": "supported" if r["value"] == t["value"] else "contradicted", "location": "", "note": ""})
            answers.append(a)
        tallies = ft.tally(qs, answers, 0.1)
        for p in planted:
            self.assertTrue(ft.caught(p, tallies, 3), p["kind"])
            self.assertTrue(ft.corrected(p, truth), p["kind"])
            self.assertFalse(ft.corrected(p, {r["id"]: r for r in wrong}), p["kind"])
            self.assertFalse(ft.corrected(p, {}), p["kind"])


class Pairing(unittest.TestCase):
    def test_same_rows_under_other_group_names(self):
        a = numbered()
        names = {"exercise": "EX", "statin": "EX+S", "statin vs exercise": "EX+S vs EX"}
        b = [{**r, "arm": names[r["arm"]]} for r in a]
        self.assertEqual(ft.pair_up(a, b, TAGS), [])
        b[0] = {**b[0], "time": "after"}
        b[3] = {**b[3], "value": "25.9"}
        self.assertEqual(sorted(d["differs_in"] for d in ft.pair_up(a, b, TAGS)), ["only one has it", "only one has it", "time"])


class Publishing(unittest.TestCase):
    def test_no_quotes(self):
        r = {**numbered()[0], "note": "All participants trained five days a week for twelve weeks. The change differed between groups."}
        self.assertNotIn("removed", ft.without_quotes(numbered()[0], PAPER)["value"])
        r["note"] = "It says: with statin it was 25.4 (SD 3.9) before and 25.8 (SD 4.1) after"
        out = ft.without_quotes(r, PAPER)
        self.assertNotIn("quote", out)
        self.assertIn("removed", out["note"])

    def test_no_quotes_deep_in_an_answer(self):
        a = {"paper": "own data", "paper_quote": "x", "outcomes": [{"quote": "y", "location": "p. 3", "name": PAPER}]}
        self.assertEqual(ft.without_quotes(a, PAPER), {"paper": "own data", "outcomes": [
            {"location": "p. 3", "name": "[removed: words from the paper]"}]})

    def test_scans_are_refused(self):
        self.assertTrue(ft.no_text(" \n 12", 1))
        self.assertTrue(ft.no_text("x" * 600, 10))
        self.assertFalse(ft.no_text("x" * 6000, 10))

    def test_quote_status(self):
        self.assertEqual(ft.quote_status(row(quote="rose from 26.1 (SD 4.0)"), PAPER), "quote found")
        self.assertEqual(ft.quote_status(row(quote="rose from 26.2"), PAPER), "quote not found")


class Batches(unittest.TestCase):
    def test_split_by_size(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "a.pdf"
            path.write_bytes(b"%PDF" + b"x" * 96)
            digest = llm.add_pdf(path, 1)
            jobs = [llm.make_job(llm.pdf_params(llm.build_params("gpt-6-luna", "s", "q", {}, "medium"), digest), n, {}) for n in range(5)]
            jobs.append(llm.make_job(llm.build_params("gpt-6-luna", "s", "no file", {}, "medium"), 1, {}))
            with mock.patch.object(llm, "MAX_BATCH_BYTES", 250):
                self.assertEqual([len(p) for p in llm._parts(jobs, 100)], [2, 2, 2])
            self.assertEqual([len(p) for p in llm._parts(jobs, 4)], [4, 2])


class Runs(unittest.TestCase):
    """Whole runs with a stand-in for the models."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.sent = []
        for ref in ("r", "s"):
            (self.d / f"{ref}.pdf").write_bytes(b"%PDF made up " + ref.encode())
        self.cfg = ft.settings(PILOT)
        self.cfg.update(only=["r", "s", "missing"], files=str(self.d))
        paths = {"cache": str(self.d / "c.jsonl"), "batch_state": str(self.d / "b.json"), "out_dir": str(self.d / "out")}
        self.cfg["extraction"].update(**paths, right_answers={}, planted_errors=4)
        self.cfg["sorting"].update(**paths)

    def reply(self, job):
        m, rows = job["meta"], numbered()
        if m["step"] == "extract":
            return {"rows": ROWS}
        if m["step"] == "look up":
            return looked_up(rows, {"r-f001": "27.0"})  # all say 27.0 for the first row
        # as many rulings as asked for; the first is about the first row
        asked = json.dumps(job["params"]).count("The extracted row:")
        return {"rulings": [{"number": str(n), "ruling": "change" if n == 1 else "keep", "reason": "why", "location": "p. 3",
                             "row": [row(value="27.0")] if n == 1 else []} for n in range(1, asked + 1)]}

    def send(self, jobs, cache, *_):
        for j in jobs:
            self.sent.append(j)
            parsed = self.reply(j)
            if parsed != "failed":
                cache.put({"key": j["key"], "created": "", "mode": "batch", "batch_id": None, "repeat": j["repeat"], "meta": j["meta"],
                           "params": j["params"], "served_model": "", "stop_reason": "end_turn", "parsed": parsed,
                           "usage": {"input_tokens": 1000, "output_tokens": 100}})
        return 0

    def go(self, module, *args):
        said = StringIO()
        with (mock.patch.object(ft, "settings", side_effect=lambda path=None: self.cfg if path or module is sort_full_text else
                                {"extraction": {"out_dir": "x"}}),
              mock.patch.object(ft, "pages", return_value=1), mock.patch.object(ft, "pdf_text", return_value=PAPER * 5),
              mock.patch.object(llm, "run_direct", self.send), mock.patch.object(llm, "run_batch", self.send),
              mock.patch.object(sys, "argv", ["x", *args]), redirect_stdout(said)):
            module.main()
        return said.getvalue()

    def extract(self, *args):
        return self.go(run_ft, "--config", str(PILOT), *args)

    def out(self, name):
        return run_ft.read(self.d / "out" / name)

    def test_extraction(self):
        said = self.extract()
        self.assertEqual(self.sent, [])
        self.assertIn("no PDF: missing", said)
        self.assertIn("After that, checks", said)
        said = self.extract("--yes")
        n = len(self.sent)
        self.assertIn("Done: 2 papers", said)
        self.extract("--yes")
        self.assertEqual(len(self.sent), n)  # the second time everything came from the cache
        files = {f: f.read_bytes() for f in (self.d / "out").iterdir()}
        (self.d / "out" / "values.csv").unlink()
        self.assertIn("Run with --yes to write", self.extract())  # an estimate writes nothing, also when nothing has to be sent
        self.assertEqual({f: f.read_bytes() for f in (self.d / "out").iterdir()}, {f: b for f, b in files.items() if f.name != "values.csv"})
        self.extract("--yes")
        values = {r["id"]: r for r in self.out("values.csv")}
        self.assertEqual((values["r-f001"]["value"], len(values)), ("27.0", 2 * len(ROWS)))
        self.assertEqual({r["id"]: r["status"] for r in self.out("checks.csv") if r["status"]}["r-f001"], "changed")
        self.assertNotIn("quote", values["r-f001"])
        self.assertEqual(self.out("checks.csv")[0]["quote"], "quote found")
        self.assertEqual(len(self.out("planted.csv")), 8)
        # what is needed to count again: the row before it was changed, every reading, and the version
        self.assertEqual({r["id"]: r["value"] for r in self.out("rows.csv")}["r-f001"], "26.1")
        readings = [r for r in self.out("readings.csv") if r["rows_of"] == "rows"]
        self.assertEqual(len(readings), 2 * 3 * len(ROWS))
        first = [r for r in readings if r["id"] == "r-f001"]
        self.assertEqual([(r["value"], r["result"], r["differs_in"]) for r in first], [("27.0", "other", "value")] * 3)
        self.assertLessEqual({r["call"] for r in readings}, {c["key"] for c in self.out("calls.csv")})
        paper = self.out("papers.csv")[0]
        self.assertEqual((paper["reference"], paper["sent_back"], paper["changed"]), ("r", "1", "1"))
        self.assertEqual(int(paper["blind_all_same"]), int(paper["asked_blind"]) - 1)
        runs = self.out("runs.csv")
        self.assertEqual(len(runs), 1)  # the second run sent nothing
        self.assertEqual((runs[0]["done"], len(runs[0]["commit"])), ("r s", 40))
        self.assertIn("missing: no PDF", runs[0]["left_out"])
        self.assertIn("Corrected by the second look", (self.d / "out" / "summary.md").read_text())

    def test_one_bad_paper_does_not_stop_the_others(self):
        good = self.reply
        self.reply = lambda j: None if j["meta"]["step"] == "extract" and j["meta"]["record_id"] == "s" else good(j)
        said = self.extract("--yes")
        self.assertEqual(sum(j["meta"]["step"] == "extract" and j["meta"]["record_id"] == "s" for j in self.sent), 2)  # asked again once
        self.assertIn("Done: 1 papers", said)
        self.assertIn("no usable extraction", said)
        self.assertEqual({r["reference"] for r in self.out("values.csv")}, {"r"})

    def test_a_check_without_an_answer(self):
        good = self.reply
        # cut off the first time: asked again, and then it counts
        self.reply = lambda j: None if j["meta"]["step"] == "look up" and j["repeat"] == 2 else good(j)
        self.assertIn("Done: 2 papers", self.extract("--yes"))
        self.assertEqual({r["no_answer"] for r in self.out("checks.csv")}, {"0"})

    def test_a_call_that_fails(self):
        good = self.reply
        self.reply = lambda j: "failed" if j["meta"]["step"] == "look up" and j["meta"]["record_id"] == "s" else good(j)
        said = self.extract("--yes")
        self.assertIn("Done: 1 papers", said)  # a paper is not let through with fewer checks
        self.assertIn("not checked or settled", said)
        self.reply = good
        self.assertIn("Done: 2 papers", self.extract("--yes"))
        self.assertEqual({r["reference"] for r in self.out("values.csv")}, {"r", "s"})

    def test_stops_at_max_cost(self):
        self.cfg["extraction"]["max_cost"] = 0.01
        self.assertIn("Nothing sent", self.extract("--yes"))
        self.assertEqual(self.sent, [])

    def test_scan(self):
        with mock.patch.object(ft, "MIN_PAGE_TEXT", 10 ** 6):
            self.assertIn("no text layer", self.extract("--yes"))
        self.assertEqual(self.sent, [])


class Sorting(Runs):
    """Sorting on the full text."""
    test_extraction = test_one_bad_paper_does_not_stop_the_others = test_a_check_without_an_answer = None
    test_a_call_that_fails = test_stops_at_max_cost = test_scan = None

    def reply(self, job):
        c = {"groups": "statin or not", "population": "people", "condition": "all", "comparison": "no statin",
             "strength_training": "no", "differ": "no"}
        c |= {f"{k}_{w}": "x" for k in ("population", "condition", "comparison", "differ") for w in ("quote", "location")}
        return {"paper": "own data", "paper_quote": PAPER, "paper_location": "p. 1", "exposed": "yes", "exposed_quote": "x",
                "exposed_location": "p. 1", "disease": "", "comparisons": [c],
                "outcomes": [{"name": "VO2max", "outcome": self.outcome, "tissue": "whole body during exercise", "quote": "x", "location": "p. 2"}]}

    def sort(self, outcome):
        self.outcome = outcome
        refs = {i: {"title": "A study", "steps": {"screening": {"outcome": "provisionally_direct"}}} for i in ("r", "s", "missing")}
        with mock.patch.object(sort_full_text, "selected", return_value=refs):
            said = self.go(sort_full_text), self.sent[:], self.go(sort_full_text, "--yes")
        self.assertEqual(said[1], [])
        path = self.d / "out" / "sorted_fulltext.csv"
        rows = self.out("sorted_fulltext.csv")
        path.unlink()
        with mock.patch.object(sort_full_text, "selected", return_value=refs):
            self.assertIn("Run with --yes to write", self.go(sort_full_text))
        self.assertFalse(path.exists())
        return rows

    def test_direct(self):
        rows = self.sort("cardiorespiratory fitness")
        self.assertEqual([(r["reference"], r["tier"]) for r in rows], [("r", "direct"), ("s", "direct")])
        self.assertEqual(len(self.sent), 12)
        text = (self.d / "out" / "answers_fulltext.csv").read_text()
        self.assertNotIn("quote", text)
        self.assertIn("p. 2", text)

    def test_missing_on_the_full_text_means_missing(self):
        claim = describe.load_claim()
        off = next(n for n, c in claim["outcome"]["categories"].items() if c["mark"] == "off")
        self.assertEqual({r["tier"] for r in self.sort(off)}, {"out_of_scope"})

    def test_questions_are_about_the_paper(self):
        text = sort_full_text.questions(describe.load_claim(), "A study")
        self.assertNotIn("abstract", text)
        self.assertIn("population_location", json.dumps(sort_full_text.schema(describe.load_claim())))


class Signs(unittest.TestCase):
    def test_a_sign_after_a_word_for_about_counts(self):
        for v in ("-5.5", "−5.5", "approximately -5.5", "About −5.5", "~-5.5", "≈ −5.5", "approx. -5.5", "ca. -5.5"):
            self.assertEqual(ft.signed(v), ("-", (5.5,)), v)
        self.assertEqual(ft.signed("approximately 5.5"), ("", (5.5,)))
        self.assertEqual(ft.signed("P < 0.05"), ("<", (0.05,)))
        self.assertEqual(ft.signed("60-75"), ("", (60.0, 75.0)))


if __name__ == "__main__":
    unittest.main()
