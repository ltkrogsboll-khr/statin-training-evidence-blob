"""No file may hold characters that people can't see but agents can read, since they can hide instructions. Calls no model.

    python -m unittest discover tests
"""

import subprocess
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Looked at and harmless: the words around the character, as they stand in the source. Add new ones here.
KNOWN = ["18 \u200bkDa"]  # in the title of pmid-41271519
# blank or invisible, but not in the Unicode categories for control and format characters
OTHERS = {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0, *range(0x180B, 0x1810), *range(0xFE00, 0xFE10), *range(0xE0000, 0xE0200)}


def invisible(text: str) -> list[str]:
    """Each invisible character, with its line and the words around it."""
    for known in KNOWN:
        text = text.replace(known, "")
    return [f"line {text.count(chr(10), 0, n) + 1}: U+{ord(c):04X} in {text[max(0, n - 20):n + 20]!r}" for n, c in enumerate(text)
            if not c.isascii() and (unicodedata.category(c) in ("Cf", "Cc", "Co", "Cn") or ord(c) in OTHERS)
            or c.isascii() and not c.isprintable() and c not in "\n\r\t"]


class Invisible(unittest.TestCase):
    def test_it_finds_them(self):
        for c in ("\u200b", "\u202e", "\u00ad", "\ufe0f", "\U000e0041", "\x1b"):
            self.assertEqual(len(invisible(f"plain{c} text")), 1, hex(ord(c)))
        self.assertEqual(invisible("Krogsbøll, Traustadóttir: 5 ± 2 ≥ 3 ● “quote” ×\n\tml·kg⁻¹"), [])

    def test_no_file_has_any(self):
        listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True,
                                check=True).stdout.decode().split("\0")
        found = []
        for name in sorted(set(filter(None, listed))):
            if (ROOT / name).is_file():
                found += [f"{name}, {x}" for x in invisible((ROOT / name).read_text(encoding="utf-8"))]
        self.assertEqual(found, [], "\n" + "\n".join(found[:20]))


if __name__ == "__main__":
    unittest.main()
