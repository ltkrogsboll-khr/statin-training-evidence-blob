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
sys.path[:0] = [str(ROOT), str(ROOT / "pipeline" / "06_extract")]
import extract_full_text as run_ft  # noqa: E402
from pipeline.lib import extraction, llm  # noqa: E402
from pipeline.lib import full_text as ft  # noqa: E402

PILOT = ROOT / "config" / "pilot-06_extract-fulltext.yaml"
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
        gaps = ft.gaps_message(DEFS, ft.settings(PILOT)["extraction"], rows)
        gaps = gaps[gaps.index("What was taken, without"):]  # the definitions have numbers of their own
        for v in ("26.1", "28.7", "25.4", "25.8", "0.005"):
            self.assertNotIn(v, asked)
            self.assertNotIn(v, gaps)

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
        rows = numbered([row(value="18", spread="", field="n_completed"), row(value="19", spread="", field="n_completed")])
        t = ft.tally(ft.questions(rows, TAGS), [looked_up(rows)] * 6, 0.1)
        self.assertEqual((t["r-f001"]["same"], t["r-f002"]["unclear"], t["r-f002"]["other"]), (6, 6, 0))

    def test_gaps(self):
        rows = numbered()
        new = row("statin", "after", "95", "", "training_adherence", "sessions attended")
        answers = [{"rows": [new, ROWS[0]]}, {"rows": [new]}, {"rows": [row(value="7")]}, None]
        found = ft.find_gaps(rows, answers, 2)
        self.assertEqual([g["row"]["value"] for g in found], ["95"])


class Planting(unittest.TestCase):
    def test_errors_are_caught_by_checks_that_are_right(self):
        rows = numbered()
        wrong, planted = ft.plant(rows, TAGS, 6, "seed")
        self.assertEqual(rows, numbered())
        self.assertGreaterEqual(len({p["kind"] for p in planted}), 5)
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
        gaps = ft.find_gaps(wrong, [{"rows": rows}] * 6, 2)
        tallies = ft.tally(qs, answers, 0.1)
        for p in planted:
            self.assertTrue(ft.caught(p, tallies, gaps, 4), p["kind"])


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

    def test_quote_status(self):
        self.assertEqual(ft.quote_status(row(quote="rose from 26.1 (SD 4.0)"), PAPER), "quote found")
        self.assertEqual(ft.quote_status(row(quote="rose from 26.2"), PAPER), "quote not found")


class WholeRun(unittest.TestCase):
    """The pilot from start to end, with a stand-in for the models."""

    def test_run(self):
        sent = []

        def reply(job):
            m, rows = job["meta"], numbered()
            if m["step"] == "extract":
                return {"rows": ROWS if m["model_id"] == "opus-5-6" else ROWS[:-1]}
            if m["step"] == "look up":
                # all checks say 27.0 for the first row; the questions are the same with errors put in, but the rows may not be
                return looked_up(rows, {"r-f001": "27.0"})
            if m["step"] == "gaps":
                return {"rows": [row("statin", "after", "95", "", "training_adherence", "sessions attended")]}
            return {"rulings": [{"number": "1", "ruling": "change", "reason": "why", "location": "p. 3", "row": [row(value="27.0")]},
                                {"number": "2", "ruling": "add", "reason": "why", "location": "p. 3",
                                 "row": [row("statin", "after", "95", "", "training_adherence", "sessions attended")]}]}

        def send(jobs, cache, *_):
            for j in jobs:
                sent.append(j)
                cache.put({"key": j["key"], "created": "", "mode": "batch", "batch_id": None, "repeat": j["repeat"], "meta": j["meta"],
                           "params": j["params"], "served_model": "", "stop_reason": "end_turn", "parsed": reply(j),
                           "usage": {"input_tokens": 1000, "output_tokens": 100}})
            return 0

        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "r.pdf").write_bytes(b"%PDF made up")
            cfg = ft.settings(PILOT)
            cfg.update(only=["r"], files=str(d))
            cfg["extraction"].update(cache=str(d / "c.jsonl"), batch_state=str(d / "b.json"), out_dir=str(d / "out"),
                                     right_answers={"x": str(d / "none.csv")}, planted_errors={"in": "opus-5-6", "per_paper": 2})
            with (mock.patch.object(ft, "settings", return_value=cfg), mock.patch.object(ft, "pages", return_value=1),
                  mock.patch.object(ft, "pdf_text", return_value=PAPER), mock.patch.object(llm, "run_direct", send),
                  mock.patch.object(llm, "run_batch", send), redirect_stdout(StringIO()) as said):
                with mock.patch.object(sys, "argv", ["x", "--config", str(PILOT)]):
                    run_ft.main()
                self.assertEqual(sent, [])
                with mock.patch.object(sys, "argv", ["x", "--config", str(PILOT), "--yes"]):
                    run_ft.main()
                    first = len(sent)
                    run_ft.main()
            self.assertEqual(len(sent), first)  # the second time everything came from the cache
            self.assertIn("Done.", said.getvalue())
            values = (d / "out" / "opus-5-6" / "values.csv").read_text()
            self.assertIn("27.0", values)
            self.assertIn("training_adherence", values)
            self.assertFalse((d / "out" / "fable-5-2" / "values.csv").exists())
            self.assertIn("opus-5-6", (d / "out" / "summary.md").read_text())
            self.assertIn("design tag", (d / "out" / "differences.csv").read_text())

    def test_stops_at_max_cost(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "r.pdf").write_bytes(b"%PDF made up")
            cfg = ft.settings(PILOT)
            cfg.update(only=["r"], files=d, max_cost=0.01)
            cfg["extraction"]["cache"] = str(Path(d) / "c.jsonl")
            with (mock.patch.object(ft, "pages", return_value=10), mock.patch.object(ft, "pdf_text", return_value=PAPER),
                  mock.patch.object(llm, "run_batch", side_effect=AssertionError("sent")), redirect_stdout(StringIO())):
                with self.assertRaises(run_ft.Stop):
                    run_ft.Run(cfg, True).extract(cfg["extraction"]["compare"])


if __name__ == "__main__":
    unittest.main()
