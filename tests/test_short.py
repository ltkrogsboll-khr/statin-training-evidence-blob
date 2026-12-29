"""Tests of the short extraction with made-up answers. They call no model and change no file in the repository.

    python -m unittest discover tests
"""

import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "pipeline" / "04_extract")]
import check_short  # noqa: E402
import extract_abstracts  # noqa: E402
import extract_short  # noqa: E402
from pipeline import references  # noqa: E402
from pipeline.lib import describe, directness, extraction, llm, short  # noqa: E402

CLAIM = describe.load_claim()
TEXT = "Rats got drug (10 mg/kg, n = 8) or nothing. Respiration was 39% lower with drug (P < 0.05)."
PILOT = ROOT / "pilots" / "04_extract-short" / "config.yaml"


def comparison(population="animals", condition="none", comparison="no statin", a="D", b="C"):
    return {"with_group": a, "without_group": b, "population": population, "condition": condition, "comparison": comparison,
            "design": "experiment, randomisation not stated", "assignment": "assigned, method not stated", "quote": "Rats got drug"}


def result(n=1, category="energy metabolism", tissue="skeletal muscle", **more):
    return {"comparison_number": n, "outcome": "respiration", "category": category, "tissue": tissue, "time": "single",
            **dict.fromkeys(("value_with", "value_without", "unit", "spread_with", "spread_without"), ""), "spread_type": "none",
            "difference": "-39", "difference_kind": "percent", "p": "< 0.05", "applies_to": "between the groups", "in_words": "lower",
            "quote": "Respiration was 39% lower with drug (P < 0.05)", **more}


def answer(comparisons=None, results=None):
    group = {"dose": "10 mg/kg", "duration": "", "n": "8", "programme": "none", "quote": "Rats got drug (10 mg/kg, n = 8)"}
    return {"subjects": [{"population": "animals", "description": "rats", "quote": "Rats"}],
            "groups": [{"name": "D", "exposure": "drug", **group}],
            "comparisons": [comparison()] if comparisons is None else comparisons,
            "results": [result()] if results is None else results}


class Form(unittest.TestCase):
    def test_everything_is_filled_in_and_no_marks_or_claim(self):
        text = short.form(CLAIM)
        self.assertFalse(re.findall(r"\{\w+\}", text))
        self.assertNotIn(CLAIM["claim"], text)
        for word in ("accepted", "target", "blunt"):
            self.assertNotIn(word, text.lower())
        for e in directness.ELEMENTS:
            for name in short.in_scope(CLAIM, e):
                self.assertIn(f"  - {name}: ", text)
        self.assertNotIn("  - blood lipids", text)

    def test_the_form_itself_is_general(self):
        for word in ("statin", "training", "fitness"):
            self.assertNotIn(word, short.FORM.read_text(encoding="utf-8").lower())

    def test_schema_and_example_agree(self):
        props = short.schema(CLAIM)["properties"]
        for part, entries in answer().items():
            for e in entries:
                self.assertEqual(set(e), set(props[part]["items"]["properties"]))


class Rows(unittest.TestCase):
    def test_fields_are_known(self):
        known = {*extraction.definitions()["fields"], *extraction.definitions()["tags"], "tag_population", "tag_condition",
                 "tag_comparison", "tag_outcome", "tissue"}
        before_after = comparison(comparison="before and after", b="D")
        for a in (answer(), answer([before_after]), answer(results=[result(difference="", difference_kind="none")])):
            self.assertLessEqual({r["field"] for r in short.rows(a, "statin")}, known)

    def test_two_groups(self):
        rows = {(r["arm"], r["field"]): r for r in short.rows(answer(results=[result(value_with="3", spread_with="1",
                                                                                     spread_type="SD")]), "statin")}
        self.assertEqual(rows["D vs C", "difference_pct"]["value"], "-39")
        self.assertEqual(rows["D vs C", "p_between"]["value"], "< 0.05")
        self.assertEqual((rows["D", "mean"]["value"], rows["D", "mean"]["spread_type"]), ("3", "SD"))
        self.assertNotIn(("C", "mean"), rows)

    def test_change_in_one_group_is_not_a_difference_between_two(self):
        for applies_to, arm in (("change in with_group", "D"), ("change in without_group", "C")):
            rows = {(r["arm"], r["field"]) for r in short.rows(answer(results=[result(applies_to=applies_to)]), "statin")}
            self.assertLessEqual({(arm, "change_pct"), (arm, "p_within")}, rows)
            self.assertFalse({"difference_pct", "p_between"} & {f for _, f in rows})

    def test_before_and_after(self):
        a = answer([comparison(comparison="before and after", b="D")], [result(value_with="2", value_without="3")])
        rows = {(r["field"], r.get("time")): r["value"] for r in short.rows(a, "statin")}
        self.assertEqual((rows["mean", "after"], rows["mean", "before"], rows["change_pct", "change"]), ("2", "3", "-39"))
        self.assertIn(("p_within", "change"), rows)

    def test_words_only(self):
        r, = (r for r in short.rows(answer(results=[result(difference="", difference_kind="none")]), "statin")
              if r["field"] == "difference")
        self.assertEqual((r["value"], r["note"]), ("no_number", "lower"))

    def test_problems(self):
        self.assertEqual(short.problems(answer(), TEXT), [])
        self.assertEqual(short.problems(answer(results=[result(quote="Respiration was ... 39% lower with drug (P < 0.05)")]), TEXT), [])
        for bad, why in ((result(quote="Respiration was halved"), "quote is not in the abstract"), (result(quote=""), "no quote"),
                         (result(difference="-40"), "number is not in the quote: difference"), (result(n=2), "points at no comparison")):
            self.assertEqual([p for p, _ in short.problems(answer(results=[bad]), TEXT)], [why])


class Places(unittest.TestCase):
    def test_tiers(self):
        for want, c, r in (("indirect", comparison(), result()), ("indirect", comparison("people"), result()),
                           ("direct", comparison("people", "all"), result(category="cardiorespiratory fitness")),
                           ("out_of_scope", comparison(), result(tissue="liver")),
                           ("out_of_scope", comparison("other cells"), result())):
            place, = short.places(answer([c], [r]), CLAIM)
            self.assertEqual(short.tier_of(place, CLAIM), want)

    def test_agreement(self):
        two = answer([comparison(), comparison(condition="all")], [result(), result(2)])
        got = short.combine({"a": [answer()], "b": [two]}, CLAIM)
        self.assertEqual({p["condition"]: (p["status"], p["found_by"]) for p in got},
                         {"none": ("agreed", "a; b"), "all": ("uncertain", "b")})
        self.assertEqual(short.combine({"a": [answer([], [])], "b": [answer([], [])]}, CLAIM), [])


class Settings(unittest.TestCase):
    def test_long_and_short_never_take_the_same(self):
        cfg = yaml.safe_load(describe.DEFAULT_CONFIG.read_text())["short_extraction"]
        refs = references.load_all(references.REFS)
        with redirect_stdout(StringIO()):
            taken = {r["id"] for r in extract_short.chosen(cfg)}
            long = {r["id"] for r in extract_abstracts.ready(refs)}
        self.assertTrue(taken)
        self.assertFalse(taken & long)

    def test_pilot_and_right_answers(self):
        cfg, refs = yaml.safe_load(PILOT.read_text())["short_extraction"], references.load_all(references.REFS)
        right = extract_abstracts.read(ROOT / cfg["right_answers"])
        self.assertEqual({r["reference"] for r in right}, set(cfg["only"]))
        self.assertFalse({r["id"] for r in map(refs.get, cfg["only"]) if extraction.selected(r, extraction.selection())})
        for r in right:
            have = check_short.numbers(refs[r["reference"]]["title"] + "\n" + refs[r["reference"]]["abstract"]["text"])
            self.assertLessEqual(check_short.numbers(r["number"]), have, r)
            for e in directness.ELEMENTS if r["row"] != "none" else ():
                for name in r[e].split(" / "):
                    self.assertIn(name, describe.categories(CLAIM, e))
            self.assertIn(r["assignment"], ["", *short.ASSIGNMENTS])

    def test_check(self):
        right = [{"row": "expected", "population": "animals", "condition": "none", "comparison": "no statin",
                  "outcome": "energy metabolism", "tissue": "heart / skeletal muscle", "assignment": "assigned, method not stated",
                  "number": "39%", "why": ""}]
        self.assertEqual(check_short.check(answer(), right, CLAIM), {"expected": 1, "found": 1, "wrong": {}})
        wrong = check_short.check(answer(results=[result(tissue="liver", difference="")]), right, CLAIM)["wrong"]
        self.assertEqual(set(wrong), {"missed", "too many"})


class Run(unittest.TestCase):
    def test_from_answers_to_files(self):
        """The whole script with a made-up cache: writes, replays, and does a reference again when the form changes."""
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as said:
            tmp = Path(tmp)
            cfg = {**yaml.safe_load(PILOT.read_text())["short_extraction"], "only": ["pmid-21852406"], "out_dir": str(tmp / "out"),
                   "cache": str(tmp / "c.jsonl")}
            (tmp / "cfg.yaml").write_text(yaml.safe_dump({"short_extraction": cfg}))
            ref, cache = references.load_all(references.REFS)["pmid-21852406"], llm.Cache(tmp / "c.jsonl")
            run = lambda: extract_short.main(["--config", str(tmp / "cfg.yaml")])  # noqa: E731
            run()
            self.assertIn("4 to send", said.getvalue())
            self.assertFalse((tmp / "out").exists())

            def fill():
                for j in extract_short.jobs_for(ref, cfg, CLAIM):
                    cache.put({**j, "created": "", "mode": "", "batch_id": None, "served_model": "", "stop_reason": "",
                               "usage": {}, "parsed": answer()})
            fill()
            run()
            places = extract_abstracts.read(tmp / "out" / "places.csv")
            self.assertEqual([(p["status"], p["tier"]) for p in places], [("agreed", "indirect")])
            values = (tmp / "out" / "values_short.csv").read_text()
            run()
            self.assertIn("1 done, 0 to do", said.getvalue())
            with mock.patch.object(short, "form", return_value="another form"):
                fill()
                run()
            self.assertEqual((tmp / "out" / "values_short.csv").read_text(), values)
            self.assertEqual(len(extract_abstracts.read(tmp / "out" / "calls_short.csv")), 4)
            self.assertTrue(json.loads(extract_abstracts.read(tmp / "out" / "calls_short.csv")[0]["meta"])["record_id"])


if __name__ == "__main__":
    unittest.main()
