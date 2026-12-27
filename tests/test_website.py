"""Tests of the website, built from the files in the repository into a temporary folder. They call no model.

    python -m unittest discover tests
"""

import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import overview, website  # noqa: E402


class Website(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.out = Path(cls.tmp.name).resolve() / "_site"
        with mock.patch.object(website, "OUT", cls.out), mock.patch.object(website, "ROOT", ROOT), redirect_stdout(StringIO()):
            website.main()
        cls.pages = {p: p.read_text(encoding="utf-8") for p in cls.out.rglob("*.html")}

    def test_every_included_paper_has_a_page(self):
        included = {i for i, s in overview.Data().status.items() if s == "included"}
        self.assertEqual({p.name for p in (self.out / "studies").iterdir()}, included)

    def test_links_lead_somewhere(self):
        for p, html in self.pages.items():
            for target in re.findall(r"""(?:href|src)=["'](?!https?:|#)([^"']+)["']""", html):
                self.assertTrue((p.parent / target).exists(), f"{p}: {target}")
            for file in re.findall(rf"(?:{website.GITHUB}/blob/main|{website.RAW})/([^\"'#]+)", html):
                self.assertTrue((ROOT / file).exists(), f"{p}: {file}")

    def test_papers_of_one_study_link_to_each_other(self):
        d = overview.Data()
        for i, r in d.refs.items():
            for o, other in d.refs.items():
                if i != o and r.get("study") and r["study"] == other.get("study") and {d.status[i], d.status[o]} == {"included"}:
                    self.assertIn(f"href='../{o}/'", self.pages[self.out / "studies" / i / "index.html"])

    def test_the_description_says_there_is_no_answer(self):
        description = re.search(r'name="description" content="([^"]+)"', self.pages[self.out / "index.html"])[1]
        self.assertIn(website.status.answer(), description)

    def test_every_value_is_on_its_page(self):
        d = overview.Data()
        for i, rows in d.rows.items():
            page = self.out / "studies" / i / "index.html"
            for r in rows if page in self.pages else []:
                if r["field"] != "tag_document_type":
                    self.assertIn(website.value(r), self.pages[page], r["id"])


if __name__ == "__main__":
    unittest.main()
