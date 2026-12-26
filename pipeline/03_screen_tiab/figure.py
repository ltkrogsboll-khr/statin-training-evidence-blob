"""For the pilots: draw the screening results from combined.csv (written by combine.py). Calls no model. Writes next to it:
  screening.svg          every record as a thin line, one panel per model: the shape of the screening.
                         A bracket marks the part shown in the close-up
  screening_closeup.svg  the unresolved records with titles, and the included and excluded ones nearest to them

Records have the same order everywhere: by outcome, then from most include to most exclude answers.

Usage:
  python pipeline/03_screen_tiab/figure.py --config config/pilot-two-models.yaml [--border 10]
  python pipeline/03_screen_tiab/figure.py --config ... --outcome exclude   # with titles, all records with one outcome, in
                                                               # exclude.svg; unanimous excludes are only counted
"""

import argparse
import csv
import math
import sys
from html import escape
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib.screening import DECISIONS  # noqa: E402

COLOR = {"include": "#257de0", "unsure": "#c4c4c4", "exclude": "#ec4647"}
INK, MUTED = "#26323d", "#6b7783"
LABEL = {"include": "Included", "unresolved": "Unresolved", "exclude": "Excluded", "no-answer": "No answer"}
WIDTH, LEFT, GAP = 1000, 20, 24


class Svg:
    def __init__(self):
        self.parts = []

    def text(self, x, y, s, size=12, color=INK, weight="normal"):
        self.parts.append(f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' fill='{color}' "
                          f"font-weight='{weight}'>{escape(s)}</text>")

    def legend(self, y):
        for i, d in enumerate(DECISIONS):
            x = LEFT + 84 * i
            self.parts.append(f"<rect x='{x}' y='{y - 10}' width='12' height='12' rx='2' fill='{COLOR[d]}'/>")
            self.text(x + 18, y, d)

    def write(self, dest, height):
        dest.write_text("\n".join([
            f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {WIDTH} {height:.0f}' "
            "font-family='system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif'>",
            f"<rect width='{WIDTH}' height='{height:.0f}' fill='#ffffff'/>", *self.parts, "</svg>"]), encoding="utf-8")
        print(f"wrote {dest}")


def panels(models, label_w, right=0):
    """The left edge of each model's panel, and their width. right is space kept free on the right."""
    w = (WIDTH - LEFT - right - label_w - GAP * len(models)) / len(models)
    return {m: label_w + GAP + i * (w + GAP) for i, m in enumerate(models)}, w


def overview(groups, closeup, models, most, dest):
    """Every record at the same height, scaled to fit. Records too thin to draw are averaged with their neighbours.
    A bracket marks the records in the close-up."""
    n_rec = sum(len(rs) for _, rs in groups)
    plot_h = 560
    per_line = math.ceil(n_rec / plot_h)
    left, w = panels(models, 150, 80)
    svg = Svg()
    svg.text(LEFT, 34, f"Shape of the screening: {n_rec:,} records", 20, weight="600")
    svg.text(LEFT, 56, "What the models answered on whether each record bears on the claim. The colours say nothing about "
             "what the studies found.", 13, MUTED)
    svg.legend(84)
    for m in models:
        svg.text(left[m], 108, f"{m}, {most[m]} answers per record", 12, MUTED)
    y, label_y = 118, 0
    marked = []  # top and bottom of the close-up's records in each outcome
    paths = {d: [] for d in DECISIONS}
    for o, rs in groups:
        label_y = max(y + 12, label_y + 36)
        inside = [i for i, r in enumerate(rs) if r["record_id"] in closeup]
        if inside:
            marked += [y + plot_h * inside[0] / n_rec, y + plot_h * (inside[-1] + 1) / n_rec]
        svg.text(LEFT, label_y, LABEL[o], 13, weight="600")
        share = 100 * len(rs) / n_rec
        svg.text(LEFT, label_y + 15, f"{len(rs):,} ({'<1' if 0 < share < 1 else f'{share:.0f}'}%)", 12, MUTED)
        for i in range(0, len(rs), per_line):
            line = rs[i:i + per_line]
            h = plot_h * len(line) / n_rec
            for m in models:
                x = left[m]
                for k, d in enumerate(DECISIONS):
                    seg = w * sum(r["answers"][m][k] for r in line) / (most[m] * len(line))
                    if seg:
                        paths[d].append(f"M{x:.1f} {y:.2f}h{seg:.1f}v{h:.2f}h-{seg:.1f}z")
                    x += seg
            y += h
        y += 4  # between outcomes
    for d, p in paths.items():
        svg.parts.append(f"<path fill='{COLOR[d]}' shape-rendering='crispEdges' d='{''.join(p)}'/>")
    if marked:
        x, top, bottom = WIDTH - LEFT - 72, min(marked), max(marked)
        svg.parts.append(f"<path d='M{x} {top:.1f}h8V{bottom:.1f}h-8' fill='none' stroke='{INK}' stroke-width='1.5'/>")
        svg.text(x + 14, (top + bottom) / 2 + 4, "Close-up", 12, weight="600")
    y = max(y, label_y + 15) + 22
    lines = "Each line is one record" if per_line == 1 else f"Each line is the average of up to {per_line} records"
    svg.text(LEFT, y, f"{lines}, in the same place in every panel. Within each outcome they run from most include to most "
             "exclude.", 12, MUTED)
    svg.text(LEFT, y + 17, "Answers that agree are not proof that the decision is right.", 12, MUTED)
    svg.write(dest, y + 34)


def titled(title, groups, models, most, dest):
    """One row with a title per record. groups: (heading, records)."""
    left, w = panels(models, 440)
    svg = Svg()
    svg.text(LEFT, 34, title, 20, weight="600")
    svg.legend(64)
    for m in models:
        svg.text(left[m], 64, f"{m}, {most[m]} answers", 12, MUTED)
    y = 68
    for head, rs in groups:
        y += 32
        svg.text(LEFT, y, head, 15, weight="600")
        y += 10
        for r in rs:
            name = r["title"].rstrip(".")
            limit = 54 if r["title_only"] == "yes" else 68
            name = name if len(name) <= limit else name[:limit - 1].rstrip() + "…"
            svg.text(LEFT, y + 11, name + (" (title only)" if r["title_only"] == "yes" else ""), 11.5)
            for m in models:
                x = left[m]
                tip = f"{r['title']} {m}: " + ", ".join(f"{n} {d}" for n, d in zip(r["answers"][m], DECISIONS))
                for n, d in zip(r["answers"][m], DECISIONS):
                    if n:
                        seg = w * n / most[m]  # with a 2px gap between answers
                        svg.parts.append(f"<rect x='{x:.1f}' y='{y}' width='{max(seg - 2, 1):.1f}' height='13' rx='1.5' "
                                         f"fill='{COLOR[d]}'><title>{escape(tip)}</title></rect>")
                        x += seg
            y += 20
    svg.text(LEFT, y + 20, "In each group from most include to most exclude. Answers that agree are not proof that the "
             "decision is right.", 12, MUTED)
    svg.write(dest, y + 40)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--outcome", choices=["exclude", "unresolved", "include"])
    ap.add_argument("--border", type=int, default=10, help="included and excluded records to show in the close-up")
    a = ap.parse_args()
    if a.border < 0:
        ap.error("--border cannot be negative")
    out_dir = ROOT / yaml.safe_load(a.config.read_text())["screening"]["out_dir"]
    with (out_dir / "combined.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if "outcome" not in rows[0]:
        raise SystemExit("combined.csv has no outcome column: this run's settings have no clear_include rule")
    models = [c.removesuffix("_include") for c in rows[0] if c.endswith("_include")]
    for r in rows:
        r["answers"] = {m: [int(r[f"{m}_{d}"]) for d in DECISIONS] for m in models}
    most = {m: max(sum(r["answers"][m]) for r in rows) for m in models}
    rows.sort(key=lambda r: (int(r["exclude"]) - int(r["include"]), r["title"]))
    by = {o: [r for r in rows if r["outcome"] == o] for o in LABEL}

    if a.outcome:
        rs = by[a.outcome]
        shown = [r for r in rs if a.outcome != "exclude" or int(r["include"]) or int(r["unsure"])]
        head = f"{LABEL[a.outcome]}: {len(rs):,}"
        if len(shown) < len(rs):
            head += f", of which {len(shown):,} with answers that differ are shown"
        titled("Screening on title and abstract", [(head, shown)], models, most, out_dir / f"{a.outcome}.svg")
        return

    def nearest(o, rs):
        n = len(by[o])
        return (f"{LABEL[o]}: {n:,}" if len(rs) == n else f"{LABEL[o]}: the {len(rs)} nearest, of {n:,}", rs)

    near_in = by["include"][max(len(by["include"]) - a.border, 0):]
    near_ex = by["exclude"][:a.border]
    closeup = {r["record_id"] for r in near_in + by["unresolved"] + near_ex}
    overview([(o, rs) for o, rs in by.items() if rs or o != "no-answer"], closeup, models, most,
             out_dir / "screening.svg")
    titled("Close-up: the unresolved records and their nearest neighbours",
           [nearest("include", near_in), (f"Unresolved: {len(by['unresolved']):,}", by["unresolved"]),
            nearest("exclude", near_ex)], models, most, out_dir / "screening_closeup.svg")


if __name__ == "__main__":
    main()
