"""Tests of the list of papers, made from the files in the repository. They call no model and write nothing.

    python -m unittest discover tests
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import overview, paper_list, references, status  # noqa: E402


class PaperList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = overview.Data()
        cls.page = paper_list.page(cls.d)
        cls.parts = {p.split("\n")[0]: p for p in re.split(r"^## ", cls.page, flags=re.M)[1:]}

    def test_every_paper_is_once_under_its_category_with_its_title(self):
        for i, r in self.d.refs.items():
            if self.d.status[i] in ("included", "separate", "unresolved"):
                tier = "unresolved" if self.d.status[i] == "unresolved" else r["steps"]["screening"]["outcome"]
                start = f"**[{overview.md(self.d.label(i))}]({self.d.home(i)})"
                rows = [x for part in self.parts.values() for x in part.splitlines() if start in x]
                self.assertEqual(len(rows), 1, i)
                self.assertIn(rows[0], self.parts[references.TIER_NAMES[tier]])
                self.assertIn(overview.md(r["title"].rstrip(".")), rows[0])

    def test_the_front_page_links_to_every_category(self):
        for t in status.MEANING:
            self.assertIn(f"## {references.TIER_NAMES[t]}\n", self.page)
            self.assertEqual(status.anchor(t), references.TIER_NAMES[t].lower().replace(" ", "-"))
            self.assertIn(f"({paper_list.FILE}#{status.anchor(t)})", status.block())

    def test_links_to_files_lead_somewhere(self):
        for target in re.findall(r"\]\((?!https?:|#)([^)#]+)", self.page):
            self.assertTrue((ROOT / "docs" / "overview" / target).exists(), target)


if __name__ == "__main__":
    unittest.main()
