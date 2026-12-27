"""Tests of the corrections of extracted values, with made-up rows. They call no model and change no file in the repository.

    python -m unittest discover tests
"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import overview, website  # noqa: E402
from pipeline.lib import corrected_values as cv, describe  # noqa: E402

CLAIM = describe.load_claim()
REFS = {"pmid-1": {"title": "A trial", "abstract": {"text": "Ten people got 20 mg/day and ran for 8 weeks."}}}


def row(i="a001", field="n", value="10", **kw):
    return {**dict.fromkeys(cv.VALUES, ""), "id": f"pmid-1-{i}", "reference": "pmid-1", "arm": "A", "field": field, "value": value,
            "spread_type": "none", "origin": "own", "source": "abstract", "location": "Ten people", "by": "model", **kw}


def fix(i="a001", value="12", replaces="10", **kw):
    return {**row(i, value=value), "replaces": replaces, "reason": "r", "date": "2026-12-27", "by": "someone", **kw}


class CorrectedValues(unittest.TestCase):
    def problem(self, c):
        return cv.problem(c, REFS, *cv._allowed(CLAIM))

    def test_change_remove_and_add(self):
        rows = [row(), row("a002", "dose", "20", unit="mg")]
        got, used, notes = cv.apply(rows, [fix(), fix("a002", "", "20", field="dose"), fix("c001", "8", "", field="duration")])
        self.assertEqual([(r["id"][-4:], r["value"], r["by"]) for r in got], [("a001", "12", "model"), ("c001", "8", "someone")])
        self.assertEqual((got[0]["corrected"]["was"]["value"], len(used), notes), ("10", 3, []))
        self.assertEqual(rows[0]["value"], "10")  # what the model said is not touched

    def test_a_correction_is_not_used_on_another_row_than_it_was_made_for(self):
        for changed in (row(value="11"), row(arm="B"), row(field="n_completed"), row("a009")):
            got, used, notes = cv.apply([changed], [fix()])
            self.assertEqual((got, used, len(notes)), ([changed], [], 1))

    def test_an_added_row_is_not_added_twice(self):
        for there in (row("a005", "duration", "8"), row("c001", "duration", "9")):
            got, _, notes = cv.apply([there], [fix("c001", "8", "", field="duration")])
            self.assertEqual((got, len(notes)), ([there], 1))

    def test_a_row_that_cannot_be_used_stops(self):
        self.assertEqual(self.problem(fix()), "")
        self.assertEqual(self.problem(fix(value="", location="")), "")
        for bad in (fix(reason=""), fix(field="weight"), fix(date="27/12"), fix(value="", replaces=""), fix(reference="pmid-2"),
                    fix(location="Eleven people"), fix(location=""), fix(field="tag_design", value="a good one"), {"id": "x"}):
            self.assertTrue(self.problem(bad), bad)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "corrections.csv"
            self.assertEqual(cv.load(path, REFS, CLAIM), [])
            with path.open("w", newline="") as f:
                w = csv.DictWriter(f, cv.COLUMNS)
                w.writeheader()
                w.writerows([fix(), fix()])
            with self.assertRaises(SystemExit):
                cv.load(path, REFS, CLAIM)

    def test_the_website_shows_what_the_model_said(self):
        got, _, _ = cv.apply([row()], [fix(), fix("c001", "8", "", field="duration")])
        self.assertEqual([website.value(r) for r in got], ["12 (corrected; the model said 10)", "8 (added as a correction)"])

    def test_the_files_in_the_repository_are_up_to_date(self):
        d = overview.Data()
        self.assertEqual(d.stale, [])
        for path, rows in d.values.items():
            stored = overview.read(path.with_name(f"{path.stem}_corrected.csv"))
            self.assertEqual([[r[c] for c in cv.VALUES] for r in stored], [[r[c] for c in cv.VALUES] for r in rows], "run pipeline/update.py")
            self.assertEqual([bool(r["corrected"]) for r in stored], ["corrected" in r for r in rows])


if __name__ == "__main__":
    unittest.main()
