"""Draw what one run added: the early part of the PRISMA flow, with what is new or changed in colour and the rest in grey.

Compares the reference files in two versions of the repository. Calls no model and changes no reference. Writes:
  docs/runs/<name>.svg  the figure
  docs/runs/<name>.md   the figure, and every new or changed reference with a link (links in an image don't work on GitHub)

  python pipeline/run_figure.py                        # from the last commit to the files as they are now
  python pipeline/run_figure.py --from A --to B        # between two commits or tags
  python pipeline/run_figure.py --name 2026-12-25-b    # a second run on the same day (the default name is the date)

New: not in the earlier version. Changed: in it, but with another outcome, or now included on the full text.
If nothing in the earlier version had been through any step, it is the first run and every reference is new.
Bars are to scale for new and changed references only, so a small run is visible in a large collection.
Outcomes are as recorded at the time; later changes to the screening settings don't alter an old figure.
"""

import argparse
import io
import re
import subprocess
import sys
import tarfile
import textwrap
from collections import Counter
from html import escape
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import references  # noqa: E402
from pipeline.lib.screening import DECISIONS  # noqa: E402

OUT = ROOT / "docs" / "runs"
GROUPS = {"included": "Included", "separate": "Listed separately", "unresolved": "Unresolved", "out_of_scope": "Out of scope",
          "review": "No own data, used for finding missed studies", "waiting": "Waiting"}
NEW, OLD, INK, MUTED = "#257de0", "#878787", "#26323d", "#6b7783"
WIDTH, BAR_L, BAR_R, TEXT = 1000, 220, 330, 352  # the two columns of bars, and where the text starts
COLUMNS, MAX_NAMES, MAX_ROWS, MAX_SOURCES = 4, 60, 15, 4
STRIP = 8  # height of the grey strips


# ------------------------------------------------------------------ the two versions
def git(*args) -> bytes:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    if r.returncode:
        raise SystemExit(r.stderr.decode().strip())
    return r.stdout


def load(rev) -> dict:
    """The references in one version of the repository; None is the files as they are now."""
    if rev is None:
        return references.load_all(references.REFS)
    with tarfile.open(fileobj=io.BytesIO(git("archive", rev, "references"))) as tar:
        refs = [yaml.safe_load(tar.extractfile(m)) for m in tar if m.name.endswith(".yaml")]
    return {r["id"]: r for r in refs}


def place(ref: dict) -> tuple:
    """(group, basis) as recorded: the reference's own settings are taken as the current ones."""
    return references.standing(ref, ref.get("steps", {}).get("screening", {}).get("settings"))


def compare(before: dict, after: dict) -> list:
    """One entry per reference in the later version: where it is, and whether that is new, changed or old."""
    if not any(r.get("steps") for r in before.values()):
        before = {}
    out = []
    for rid, ref in after.items():
        group, basis = place(ref)
        e = {"ref": ref, "group": group, "basis": basis, "state": "old", "was": None}
        if rid not in before:
            e["state"] = "new"
        else:
            was, was_basis = place(before[rid])
            if was != group:
                e.update(state="changed", was=f"was {GROUPS[was].split(',')[0].lower()}")
            elif group == "included" and was_basis != basis:
                e.update(state="changed", was=f"was included on the {was_basis}")
        out.append(e)
    return sorted(out, key=lambda e: (e["ref"].get("year", ""), name(e["ref"])))


def found_again(before: dict, after: dict) -> int:
    """How many times this run found a reference that was already known."""
    return sum(max(len(r["found_by"]) - (len(before[i]["found_by"]) if i in before else 1), 0) for i, r in after.items())


# ------------------------------------------------------------------ words
def short(s: str, n: int) -> str:
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def name(ref: dict) -> str:
    authors = ref.get("authors")
    who = re.sub(r"\s+[A-Z][A-Z-]{0,4}$", "", authors[0]) if authors else "No author"
    return f"{short(who, 19)} {ref.get('year', '')}".strip()


def link(ref: dict) -> str:
    if ref.get("pmid"):
        return f"https://pubmed.ncbi.nlm.nih.gov/{ref['pmid']}/"
    return f"https://doi.org/{ref['doi']}" if ref.get("doi") else ref.get("url", "")


def why(e: dict) -> str:
    """Why a reference is unresolved or waiting, from what its file records."""
    ref = e["ref"]
    if e["group"] == "waiting":
        return "no abstract found yet" if "abstract" not in ref else "not screened yet"
    if e["group"] != "unresolved":
        return ""
    s = ref["steps"]["screening"]
    if s["outcome"] == "skipped":
        return "screening skipped"
    if ref.get("abstract") == "none":
        return "has no abstract, so only the title was read"
    return ", ".join(f"{m} " + " / ".join(str(c.get(d, 0)) for d in DECISIONS) for m, c in s.get("counts", {}).items())


def tiers(es: list) -> str:
    """How the included ones divide into tiers; empty if they were screened before there were tiers."""
    c = Counter(e["ref"]["steps"]["screening"]["outcome"] for e in es if "eligibility" not in e["ref"]["steps"])
    return ", ".join(f"{c[t]:,} {references.TIER_NAMES[t].lower()}" for t in references.INCLUDED if t in references.TIER_NAMES and c[t])


def heading(group: str, es: list, first: bool, was: int) -> str:
    h = f"{GROUPS[group]}: {len(es):,}" if first else f"{GROUPS[group]}: {was:,} → {len(es):,}"
    if group == "included" and es:
        c = Counter(e["basis"] for e in es)
        h += f", on the {next(iter(c))}" if len(c) == 1 else \
            f" ({c['abstract']} on the abstract, {c['full text']} on the full text)"
        h += f": {tiers(es)}" * bool(tiers(es))
    if any(" / " in why(e) for e in es if e["state"] != "old"):
        h += f" (answers are {' / '.join(DECISIONS)})"
    return h


# ------------------------------------------------------------------ the figure
def rows_of(group: str, es: list) -> list:
    """The lines of text under a group's heading; each line is a list of cells. Only new and changed ones are named."""
    new = [e for e in es if e["state"] == "new"]
    changed = [e for e in es if e["state"] == "changed"]
    rows = [[f"{name(e['ref'])}: {e['was']}"] for e in changed[:MAX_ROWS]]
    if len(changed) > MAX_ROWS:
        rows.append([f"and {len(changed) - MAX_ROWS} more changed"])
    if group == "out_of_scope":
        rows += [[f"{len(new):,} new: listed with reasons on this run's page"]] * bool(new)
    elif group in ("unresolved", "waiting"):
        rows += [[f"{name(e['ref'])}: {why(e)}"] for e in new[:MAX_ROWS]]
        if len(new) > MAX_ROWS:
            rows.append([f"and {len(new) - MAX_ROWS} more new"])
    elif len(new) > MAX_NAMES:
        rows.append([f"{len(new):,} new: listed on this run's page"])
    elif new:
        n = -(-len(new) // COLUMNS)  # read down each column
        rows += [[name(e["ref"]) for e in new[i::n]] for i in range(n)]
    return rows


def draw(title: str, entries: list, was: Counter, first: bool, again: int) -> str:
    parts = []

    def text(x, y, s, size=12.5, color=INK, weight="normal"):
        parts.append(f"<text x='{x}' y='{y:.1f}' font-size='{size}' fill='{color}' font-weight='{weight}'>"
                     f"{escape(s)}</text>")

    n_new = sum(e["state"] == "new" for e in entries)
    n_changed = sum(e["state"] == "changed" for e in entries)
    unit = min(6, 420 / (n_new + n_changed))

    def height(key):
        return max(flows[key] * unit, 2) if key[2] else STRIP

    text(20, 34, title, 20, weight="600")
    text(20, 56, f"{n_new:,} new references" + (f", {n_changed:,} earlier ones changed" if n_changed else "")
         + ". The first run, so everything is new." * first, 13, MUTED)
    legend = [(20, NEW, "new or changed in this run"), (220, OLD, "as before (not to scale)")]
    for x, color, label in legend[:1 if first else 2]:
        parts.append(f"<rect x='{x}' y='74' width='12' height='12' rx='2' fill='{color}'/>")
        text(x + 18, 84, label)

    # Left: what was already there, then the new ones by how they were found.
    routes = Counter(e["ref"]["found_by"][0]["how"] for e in entries if e["state"] == "new")
    named = [h for h, _ in routes.most_common(MAX_SOURCES if len(routes) <= MAX_SOURCES else MAX_SOURCES - 1)]

    def source(e):
        if e["state"] != "new":
            return None
        how = e["ref"]["found_by"][0]["how"]
        return how if how in named else "other routes"

    sources = [None] + named + ["other routes"] * (len(routes) > len(named))
    # A flow is the references with the same source, group and colour.
    flows = Counter((source(e), e["group"], e["state"] != "old") for e in entries)
    left, right, top = {}, {}, 110
    y = top
    for s in sources:
        keys = [(s, g, c) for g in GROUPS for c in (False, True) if flows[(s, g, c)]]
        if not keys:
            continue
        n = sum(flows[k] for k in keys)
        text(20, y + 12, f"{n:,} already in" if s is None else f"{n:,} new", 14, weight="600")
        lines = textwrap.wrap(short(s, 75), 27) if s else []
        for i, t in enumerate(lines):
            text(20, y + 29 + 15 * i, t, 12, MUTED)
        y0 = y
        for k in keys:
            left[k] = y
            y += height(k)
        y = max(y, y0 + 19 + 15 * len(lines)) + 12
    if again:
        text(20, y + 12, f"{again} found again", 12, MUTED)
        y += 24
    bottom = y

    # Right: the outcomes.
    y = top
    for g in GROUPS:
        es = [e for e in entries if e["group"] == g]
        if not es and not was[g] and g in ("separate", "review", "waiting"):
            continue
        text(TEXT, y + 12, heading(g, es, first, was[g]), 14, weight="600")
        y0, line = y, y + 13
        for k in [(s, g, c) for c in (False, True) for s in sources]:
            if flows[k]:
                right[k] = y
                y += height(k)
        for cells in rows_of(g, es):
            line += 17
            for i, cell in enumerate(cells):
                text(TEXT + 158 * i, line, short(cell, 100) if len(cells) == 1 else cell)
        y = max(y, line + 6, y0 + 20) + 14
    bottom = max(bottom, y)

    for k, y1 in left.items():
        y2, h, color, mid = right[k], height(k), NEW if k[2] else OLD, (BAR_L + BAR_R) / 2
        parts.append(f"<path fill='{color}' fill-opacity='.25' d='M{BAR_L} {y1:.1f}C{mid} {y1:.1f} {mid} {y2:.1f} {BAR_R} "
                     f"{y2:.1f}v{h:.1f}C{mid} {y2 + h:.1f} {mid} {y1 + h:.1f} {BAR_L} {y1 + h:.1f}z'/>")
        for x, yy in ((BAR_L - 8, y1), (BAR_R, y2)):
            parts.append(f"<rect x='{x}' y='{yy:.1f}' width='8' height='{h:.1f}' fill='{color}'/>")
    text(20, bottom + 8, "Included means that a study is direct or indirect evidence on the claim. It says nothing about what the study found.",
         12, MUTED)
    h = bottom + 26
    return "\n".join([f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {WIDTH} {h:.0f}' "
                      "font-family='system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif'>",
                      f"<rect width='{WIDTH}' height='{h:.0f}' fill='#ffffff'/>", *parts, "</svg>\n"])


# ------------------------------------------------------------------ the page
def page(title: str, svg: str, entries: list, was: Counter, first: bool, again: int, gone: list, versions: str) -> str:
    def md(s):
        return re.sub(r"([\[\]*_<>|`])", r"\\\1", s)

    out = [f"# {title}", "", f"Drawn by `python pipeline/run_figure.py` from the reference files, {versions}. "
           "Don't edit by hand.", "", f"![What this run added]({svg})", ""]
    for how, n in Counter(e["ref"]["found_by"][0]["how"] for e in entries if e["state"] == "new").most_common():
        out.append(f"- {n:,} new: {md(how)}")
    if again:
        out.append(f"- {again:,} found again among those already known")
    if gone:
        out.append(f"- No longer in the collection: {', '.join(gone)}")
    for g in GROUPS:
        es = [e for e in entries if e["group"] == g]
        shown = [e for e in es if e["state"] != "old"]
        if not shown:
            continue
        out += ["", f"## {heading(g, es, first, was[g])}", ""]
        for e in sorted(shown, key=lambda e: e["state"]):  # changed before new
            ref, steps = e["ref"], e["ref"].get("steps", {})
            note = [e["was"]] * bool(e["was"]) + [why(e)] * bool(why(e))
            if g == "out_of_scope":
                note.append(steps.get("eligibility", steps["screening"])["reason"])
            out.append(f"- {md(name(ref))}: [{md(ref['title'].rstrip('.'))}]({link(ref)})"
                       + (f" ({md('; '.join(note).rstrip('.'))})" if note else ""))
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="start", default="HEAD", help="the version before the run")
    ap.add_argument("--to", help="the version after it (default: the files as they are now)")
    ap.add_argument("--name", help="name of the files (default: the date)")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    before, after = load(a.start), load(a.to)
    if not after:
        raise SystemExit("no references in the later version")
    entries = compare(before, after)
    if all(e["state"] == "old" for e in entries):
        raise SystemExit("nothing is new or changed between the two versions")
    first = not any(r.get("steps") for r in before.values())
    was = Counter() if first else Counter(place(r)[0] for r in before.values())
    again = found_again(before, after)
    label = a.name or (git("log", "-1", "--format=%cs", a.to).decode().strip() if a.to else references.today())

    def commit(rev):
        return git("rev-parse", "--short", f"{rev}^{{commit}}").decode().strip()

    versions = f"from commit {commit(a.start)} to " + (commit(a.to) if a.to else "the version committed with this page")
    title = f"What the run of {label} added"
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / f"{label}.svg").write_text(draw(title, entries, was, first, again), encoding="utf-8")
    (a.out / f"{label}.md").write_text(page(title, f"{label}.svg", entries, was, first, again,
                                            sorted(set(before) - set(after)), versions), encoding="utf-8")
    print(f"wrote {label}.svg and {label}.md to {a.out}")


if __name__ == "__main__":
    main()
