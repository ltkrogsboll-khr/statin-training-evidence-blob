"""How deeply each paper has been read. Uses made-up files; calls no model."""

import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import reading_depth as rd  # noqa: E402


def paper(outcome, abstract=True):
    return {"steps": {"screening": {"outcome": outcome}}, "title": "T", "year": "2020", **({"abstract": {"text": "a"}} if abstract else {})}


class Depth(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.refs = {"a": paper("direct"), "b": paper("direct"), "c": paper("direct"), "d": paper("indirect"), "e": paper("unresolved", False),
                     "f": paper("out_of_scope"), "g": paper("no_own_data"), "h": {"title": "T"}}
        status = dict(zip("abcdefgh", ["included"] * 4 + ["unresolved", "out_of_scope", "review", "waiting"]))
        self.d = types.SimpleNamespace(refs=self.refs, status=status, rows={"a": [], "b": [], "c": []}, short={"d"})
        pilot = self.dir / "pilots" / "04_extract-fulltext-2" / "results"
        pilot.mkdir(parents=True)
        (pilot / "papers.csv").write_text("reference\na\nb\n")
        (self.dir / "full.csv").write_text("reference\na\n")
        for target, value in (("ROOT", self.dir), ("FULL_TEXT", self.dir / "full.csv"), ("RETRIEVED", self.dir / "fulltext.csv")):
            p = mock.patch.object(rd, target, value)
            p.start()
            self.addCleanup(p.stop)

    def test_each_paper_has_its_deepest_level_and_nothing_disappears(self):
        (self.dir / "fulltext.csv").write_text("reference,outcome\na,retrieved\nc,not_retrieved\n")
        groups = rd.papers(self.d)
        self.assertEqual([(p["id"], p["level"], p["pdf"]) for p in groups["direct"]],
                         [("a", "full", True), ("b", "pilot", False), ("c", "detail", False)])
        self.assertEqual([(p["level"], p["abstract"]) for p in groups["unresolved"]], [("none", False)])
        self.assertEqual(rd.full_text_count(groups["direct"]), "1 (+1 in a pilot)")
        self.assertTrue(rd.summary(self.d, groups).startswith("5 papers. Not shown: 2 references"))
        self.assertIn("and 1 waiting", rd.summary(self.d, groups))
        self.assertIn("Direct: 3<", rd.figure(self.d, groups))

    def test_new_pdfs_are_noted_and_missing_ones_stay(self):
        folder, path = self.dir / "pdfs", self.dir / "fulltext.csv"
        folder.mkdir()
        (folder / "a.pdf").write_bytes(b"1")
        (folder / "other.pdf").write_bytes(b"1")
        self.assertEqual(rd.note_pdfs(self.refs, folder, path), ["a"])
        path.write_text(path.read_text().replace("a,retrieved,,", "a,retrieved,library access,"))
        self.assertEqual(rd.note_pdfs(self.refs, folder, path), [])
        (folder / "a.pdf").write_bytes(b"2")
        self.assertEqual(rd.note_pdfs(self.refs, folder, path), ["a"])  # another version
        self.assertEqual(rd.note_pdfs(self.refs, self.dir / "none", path), [])
        self.assertEqual([(r["reference"], r["source"]) for r in rd.read(path)], [("a", "library access")])


if __name__ == "__main__":
    unittest.main()
