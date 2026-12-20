"""Read the fixed parts of the protocol (the claim and the inclusion rule) straight from protocol/protocol.md,
so the text the models see is always the text of the protocol, never a copy."""

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "protocol" / "protocol.md"


def _section(text: str, start: str, end: str) -> str:
    m = re.search(re.escape(start) + r"(.*?)(?=" + re.escape(end) + ")", text, flags=re.S)
    if not m:
        raise ValueError(f"protocol section not found: {start!r}")
    return m.group(1).strip()


def _unwrap(s: str) -> str:
    """Join hard-wrapped lines into paragraphs."""
    paras = [" ".join(line.strip() for line in p.splitlines()) for p in re.split(r"\n\s*\n", s.strip())]
    return "\n\n".join(paras)


def load(path: Path = PROTOCOL) -> dict:
    text = path.read_text(encoding="utf-8")
    claim_sec = _section(text, "## 1. The claim", "### 1.1")
    m = re.search(r"^> \*\*(.+?)\*\*", claim_sec, flags=re.M)
    claim = m.group(1).strip()
    s11 = _section(text, "### 1.1 What evidence counts, and how it is weighed", "### 1.2")
    m = re.search(r"\*\*Inclusion rule \(bearing\)\.\*\*(.*?)(?=\n\s*\n|\Z)", s11, flags=re.S)
    rule = _unwrap(m.group(1))
    out = {
        "claim": claim,
        "inclusion_rule": rule,
        "section_1_1": _unwrap(re.sub(r"\*\*(.+?)\*\*", r"\1", s11)),
    }
    out["hash"] = hashlib.sha256("\n".join(out[k] for k in ("claim", "inclusion_rule", "section_1_1")).encode()).hexdigest()[:12]
    return out


if __name__ == "__main__":
    p = load()
    for k, v in p.items():
        print(f"--- {k}\n{v}\n")
