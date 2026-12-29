"""How deeply each paper has been read: a figure with one square per paper, and the table behind it. Calls no model.

    python pipeline/reading_depth.py        (or pipeline/update.py, which also redraws the rest)

Writes reading-depth.svg and reading-depth.md to docs/overview/. Before that it notes PDFs that are new in the author's folder in
data/04_retrieve/fulltext.csv, since the PDFs are not in the repository; on a computer without them, that file stays as it is.

It shows how far the reading has come, not how good the papers are or what they found.
"""

import csv
import hashlib
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import overview, references  # noqa: E402
from pipeline.run_figure import INK, MUTED, NEW, link, name  # noqa: E402

PDFS = ROOT / "data" / "raw" / "04_fulltext"
RETRIEVED = ROOT / "data" / "04_retrieve" / "fulltext.csv"
RETRIEVED_COLUMNS = ["reference", "outcome", "source", "version", "sha256", "supplement", "date"]
FULL_TEXT = ROOT / "data" / "06_extract" / "papers_fulltext.csv"
PILOTS = "06_extract_fulltext*/papers.csv"  # in data/pilot/

GROUPS = {"direct": "", "provisionally_direct": "", "unresolved": "too little to sort them", "separate": "differ in more than the statin",
          "indirect": ""}  # the order of the rows, with a word on those whose name doesn't say it
# from the deepest: how the square is filled, and what it means
LEVELS = {"full": ("#0b2e59", "Extracted from the full text"),
          "pilot": ("#0b2e59", "The same, but only in a pilot"),
          "detail": (NEW, "Extracted from the abstract, in detail"),
          "short": ("#b9d6f7", "Extracted from the abstract, in short form"),
          "none": ("#ffffff", "Nothing extracted")}


def read(path: Path) -> list[dict]:
    return overview.read(path) if path.exists() else []


def note_pdfs(refs: dict, folder: Path = PDFS, path: Path = RETRIEVED) -> list[str]:
    """Add PDFs that are new or have changed to the list of full texts. Returns their ids. A PDF that is not here is not removed from
    the list, since only the author has them."""
    rows, new = {r["reference"]: r for r in read(path)}, []
    for pdf in sorted(folder.glob("*.pdf")):
        i, digest = pdf.stem, hashlib.sha256(pdf.read_bytes()).hexdigest()
        if i in refs and rows.get(i, {}).get("sha256") != digest:
            blank = {"reference": i, "source": "", "version": "", "supplement": "unknown"}
            rows[i] = {**blank, **rows.get(i, {}), "outcome": "retrieved", "sha256": digest, "date": references.today()}
            new.append(i)
    if new:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, RETRIEVED_COLUMNS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows[i] for i in sorted(rows))
    return new


def papers(d: overview.Data) -> dict[str, list[dict]]:
    """Group -> its papers, the most deeply read first: what we have of each, and what was extracted."""
    pdfs = {r["reference"] for r in read(RETRIEVED) if r["outcome"] == "retrieved"}
    full = {r["reference"] for r in read(FULL_TEXT)}
    pilot = {r["reference"] for p in sorted((ROOT / "data" / "pilot").glob(PILOTS)) for r in read(p)}
    out = {g: [] for g in GROUPS}
    for i, r in d.refs.items():
        group = d.status[i] if d.status[i] != "included" else r["steps"]["screening"]["outcome"]
        if group in out:
            out[group].append({
                "id": i, "abstract": isinstance(r.get("abstract"), dict), "pdf": i in pdfs,
                "level": next(k for k, hit in (("full", i in full), ("pilot", i in pilot), ("detail", i in d.rows),
                                               ("short", i in d.short), ("none", True)) if hit),
                "from_abstract": "in detail" if i in d.rows else "short form" if i in d.short else "no",
                "from_full_text": "yes" if i in full else "in a pilot" if i in pilot else "no"})
    for rows in out.values():
        rows.sort(key=lambda p: (list(LEVELS).index(p["level"]), not p["pdf"], d.refs[p["id"]].get("year", ""), p["id"]))
    return out


def full_text_count(rows: list[dict]) -> str:
    """The papers extracted from in full text, with those in a pilot apart."""
    n, pilot = (sum(p["level"] == k for p in rows) for k in ("full", "pilot"))
    return f"{n} (+{pilot} in a pilot)" if pilot else str(n)


def summary(d: overview.Data, groups: dict) -> str:
    shown, waiting = sum(map(len, groups.values())), sum(s == "waiting" for s in d.status.values())
    return (f"{shown} papers. Not shown: {len(d.refs) - shown - waiting} references that are out of scope or have no data of their own"
            + f", and {waiting} waiting for screening" * bool(waiting) + ".")


def figure(d: overview.Data, groups: dict) -> str:
    x0, size, step, per_row, width = 210, 16, 20, 25, 1070
    xs = {"abstract": 770, "pdf": 850, "full": 910}
    parts, y = [], 128

    def text(x, y, s, size=13, color=INK, weight="normal"):
        parts.append(f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' font-weight='{weight}'>{escape(s)}</text>")

    def square(x, y, level, pdf, title=""):
        fill = LEVELS[level][0]
        dash = " stroke='#878787' stroke-dasharray='3 2'" if level == "none" else ""
        inset = 0.5 if level == "none" else 0
        parts.append(f"<rect x='{x + inset}' y='{y + inset}' width='{size - 2 * inset}' height='{size - 2 * inset}' rx='3' fill='{fill}'{dash}>"
                     + f"<title>{escape(title)}</title>" * bool(title) + "</rect>")
        if level == "pilot":
            parts.append(f"<rect x='{x + 5}' y='{y + 5}' width='6' height='6' rx='1' fill='#ffffff'/>")
        elif pdf and level != "full":
            parts.append(f"<circle cx='{x + size / 2}' cy='{y + size / 2}' r='3.5' fill='#f47230'/>")

    text(20, 28, "How deeply each paper has been read", 17, weight="600")
    x = 20
    for n, (k, (_, words)) in enumerate(LEVELS.items()):
        if n == 3:
            x = 20
        square(x, 44 + 24 * (n // 3), k, False)
        text(x + 23, 57 + 24 * (n // 3), words, 12, MUTED)
        x += 330
    square(x, 68, "none", True)
    text(x + 23, 81, "Dot: we have the PDF, but it isn't extracted from", 12, MUTED)
    text(x0, 114, "One square per paper", 12, weight="600")
    text(xs["abstract"], 114, "Abstract", 12, weight="600")
    text(xs["pdf"], 114, "PDF", 12, weight="600")
    text(xs["full"], 114, "Full text extracted", 12, weight="600")
    for g, rows in groups.items():
        if not rows:
            continue
        parts.append(f"<path d='M20 {y - 4} H{width - 20}' stroke='#c9d0d6'/>")
        text(20, y + 19, f"{references.TIER_NAMES[g]}: {len(rows)}", weight="600")
        if GROUPS[g]:
            text(20, y + 35, GROUPS[g], 12, MUTED)
        for n, p in enumerate(rows):
            square(x0 + step * (n % per_row), y + 6 + step * (n // per_row), p["level"], p["pdf"],
                   f"{name(d.refs[p['id']])}: {LEVELS[p['level']][1].lower()}")
        for key, got in (("abstract", sum(p["abstract"] for p in rows)), ("pdf", sum(p["pdf"] for p in rows)),
                         ("full", full_text_count(rows))):
            text(xs[key], y + 19, str(got), color=MUTED if str(got) == "0" else INK)
        y += max(step * -(-len(rows) // per_row) + 14, 46 if GROUPS[g] else 34)
    parts.append(f"<path d='M20 {y - 4} H{width - 20}' stroke='#c9d0d6'/>")
    text(20, y + 18, summary(d, groups), 12, MUTED)
    text(20, y + 36, "How far the reading has come, not how good the papers are or what they found.", 12, MUTED)
    return overview.svg(width, y + 52, parts)


def page(d: overview.Data, groups: dict) -> str:
    searches = len(read(ROOT / "data" / "01_search" / "searches.csv"))
    yes = lambda v: "yes" if v else "**no**"  # noqa: E731
    out = ["# How deeply each paper has been read", "", overview.HEAD, "", "![One square per paper, by how deeply it has been read](reading-depth.svg)",
           "", summary(d, groups) + f" The papers come from {searches} database search{'es' * (searches != 1)} and other sources, so there can "
           "be more that have not been found.", "",
           "- **Abstract:** no means that only the title was found.",
           "- **PDF:** the author has it. The files are not in the repository; [`fulltext.csv`](../../data/04_retrieve/fulltext.csv) lists them.",
           "- **From the abstract:** what was extracted from it, [in detail or in short form](../../pipeline/06_extract/methods.md).",
           "- **From the full text:** in a pilot means that the values are in [`data/pilot/`](../../data/pilot/), and not yet among the blob's "
           "own. [How precise that extraction is](../full-text-precision.md).", ""]
    for g, rows in groups.items():
        if rows:
            out += [f"## {references.TIER_NAMES[g]}: {len(rows)}", "",
                    *overview.table(["Paper", "Abstract", "PDF", "From the abstract", "From the full text"],
                                    [[f"[{overview.md(name(d.refs[p['id']]))}]({link(d.refs[p['id']])})", yes(p["abstract"]), "yes" if p["pdf"] else "no",
                                      p["from_abstract"], p["from_full_text"]] for p in rows]), ""]
    return "\n".join(out)


def main():
    d = overview.Data()
    new = note_pdfs(d.refs)
    if new:
        print(f"noted {len(new)} new or changed PDFs in {RETRIEVED.relative_to(ROOT)}: {', '.join(new)}")
    groups = papers(d)
    overview.OUT.mkdir(parents=True, exist_ok=True)
    (overview.OUT / "reading-depth.svg").write_text(figure(d, groups), encoding="utf-8")
    (overview.OUT / "reading-depth.md").write_text(page(d, groups), encoding="utf-8")
    print("wrote reading-depth.svg and reading-depth.md")


if __name__ == "__main__":
    main()
