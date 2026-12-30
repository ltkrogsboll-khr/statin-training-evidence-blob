"""Tests of the website, built from the files in the repository into a temporary folder. They call no model.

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
            for file in re.findall(rf"(?:{website.GITHUB}/blob/main|{website.RAW})/([^\"'#\s]+)", html):
                self.assertTrue((ROOT / file).exists(), f"{p}: {file}")
            for path in re.findall(rf"{website.SITE}([^\"'#\s<]*)", html):
                self.assertTrue((self.out / path).exists(), f"{p}: {website.SITE}{path}")

    def test_the_categories_lead_to_the_lists_on_the_front_page(self):
        html = self.pages[self.out / "index.html"]
        for t in website.status.MEANING:
            self.assertIn(f'href="#{website.status.anchor(t)}"', html)
        for target in re.findall(r"""href=["']#([^"']+)["']""", html):
            self.assertRegex(html, f"id=['\"]{target}['\"]")

    def test_papers_of_one_study_link_to_each_other(self):
        d = overview.Data()
        for i, r in d.refs.items():
            for o, other in d.refs.items():
                if i != o and r.get("study") and r["study"] == other.get("study") and {d.status[i], d.status[o]} == {"included"}:
                    self.assertIn(f"href='../{o}/'", self.pages[self.out / "studies" / i / "index.html"])

    def test_the_description_says_there_is_no_answer(self):
        description = re.search(r'name="description" content="([^"]+)"', self.pages[self.out / "index.html"])[1]
        self.assertIn(website.status.answer(), description)

    def test_the_front_page_describes_the_dataset(self):
        found = re.search(r'<script type="application/ld\+json">(.+?)</script>', self.pages[self.out / "index.html"])
        data = json.loads(found[1])
        self.assertEqual(data["@type"], "Dataset")
        self.assertEqual(len(data["distribution"]), 3)

    def test_an_analysis_is_listed_only_if_complete(self):
        good = "title: A <b>\nby: Someone\nmodels: []\ndate: 2026-12-29\ndata: abc\nchoices: {studies: all}\n"
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(website, "ROOT", Path(tmp)):
            folder = Path(tmp) / "analyses" / "one"
            folder.mkdir(parents=True)
            (folder / "README.md").write_text("")
            (folder / "analysis.yaml").write_text(good)
            self.assertIn("A &lt;b&gt;", website.analysis_list())
            (folder / "analysis.yaml").write_text(good.replace("by: Someone\n", ""))
            with self.assertRaisesRegex(SystemExit, "missing by"):
                website.analysis_list()

    def test_every_value_is_on_its_page(self):
        d = overview.Data()
        for i, rows in d.rows.items():
            page = self.out / "studies" / i / "index.html"
            for r in rows if page in self.pages else []:
                if r["field"] != "tag_document_type":
                    self.assertIn(website.value(r), self.pages[page], r["id"])

    def test_the_text_pages_have_every_paper_and_value(self):
        d = overview.Data()
        papers = (self.out / "papers.md").read_text(encoding="utf-8")
        full = {}
        for r in overview.read(overview.FULL):
            full.setdefault(r["reference"], []).append(r)
        for i in (i for i, s in d.status.items() if s == "included"):
            folder = self.out / "studies" / i
            self.assertIn(f"{website.SITE}studies/{i}/index.md", papers)
            rows = d.rows.get(i) or [r for r in d.values[overview.SHORT] if r["reference"] == i]
            for file, rs in (("index.md", rows), ("fulltext.md", full.get(i, []))):
                text = (folder / file).read_text(encoding="utf-8") if rs else ""
                for r in rs:
                    if r["field"] not in ("tag_document_type", "tag_outcome", "tissue"):
                        self.assertIn(website.one_line(website.reported(r)), text, r["id"])
            self.assertEqual((folder / "fulltext.md").exists(), i in full)

    def test_every_page_says_it_is_provided_as_is(self):
        self.assertIn(website.AS_IS, (ROOT / "README.md").read_text(encoding="utf-8"))
        for html in self.pages.values():
            self.assertEqual(html.count("Provided as is, without warranty"), 1)
        for p in (self.out / "studies").rglob("*.md"):
            self.assertIn(website.AS_IS, p.read_text(encoding="utf-8"))

    def test_the_front_page_gives_the_titles(self):
        d, html = overview.Data(), self.pages[self.out / "index.html"]
        for i, r in d.refs.items():
            if d.status[i] in ("included", "separate"):
                self.assertIn(website.escape(r["title"].rstrip(".")), html, i)

    def test_the_text_list_for_agents_gives_no_titles(self):
        papers = (self.out / "papers.md").read_text(encoding="utf-8")
        for r in overview.Data().refs.values():
            self.assertNotIn(r["title"].rstrip("."), papers)

    def test_links_in_the_text_pages_lead_somewhere(self):
        for p in self.out.rglob("*.md"):
            for url in re.findall(r"https://[^\s)]+", p.read_text(encoding="utf-8")):
                if url.startswith(website.SITE):
                    self.assertTrue((self.out / url[len(website.SITE):]).exists(), f"{p}: {url}")
                elif url.startswith(website.RAW):
                    self.assertTrue((ROOT / url[len(website.RAW) + 1:]).exists(), f"{p}: {url}")


if __name__ == "__main__":
    unittest.main()
