"""Draw the pilot's answers per record (strip.svg): one bar per record, split into include / unsure / exclude,
sorted from unanimous include to most contested. Reads combined.csv and records.csv.

Usage: python pilots/02_sort-1/figures/strip.py
"""

import csv
from html import escape
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
cfg = yaml.safe_load((ROOT / "pilots/02_sort-1/config.yaml").read_text())
sc = cfg["screening"]
with (ROOT / sc["out_dir"] / "combined.csv").open() as f:
    rows = list(csv.DictReader(f))
with (ROOT / sc["records"]).open() as f:
    titles = {r["record_id"]: r["title"] for r in csv.DictReader(f)}

for r in rows:
    for k in ("include", "unsure", "exclude", "n"):
        r[k] = int(r[k])
rows.sort(key=lambda r: (-r["include"], r["exclude"], titles[r["record_id"]]))
N = rows[0]["n"]

# diverging: include (blue pole) / unsure (neutral gray) / exclude (red pole); poles validated for CVD and contrast
C_INC, C_UNS, C_EXC = "#257de0", "#c4c4c4", "#ec4647"
INK, MUTED, GRID = "#26323d", "#6b7783", "#e3e7eb"
FONT = "font-family='system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif'"

label_w, bar_x, bar_w = 430, 450, 520
row_h, gap = 11, 3
top = 118
H = top + len(rows) * (row_h + gap) + 70
W = bar_x + bar_w + 80
out = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' {FONT}>",
       f"<rect width='{W}' height='{H}' fill='#ffffff'/>"]


def text(x, y, s, size=12, color=INK, anchor="start", weight="normal"):
    out.append(f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' text-anchor='{anchor}' "
               f"font-weight='{weight}'>{escape(s)}</text>")


text(20, 34, "Where the answers agree, and where they split", 20, weight="600")
text(20, 56, f"One bar per record: {N} answers each (18 prompts × 3 repeats, Haiku 5.5), "
             "sorted from unanimous to most contested.", 13, MUTED)

# legend
lx = 20
for col, name in ((C_INC, "include"), (C_UNS, "unsure"), (C_EXC, "exclude")):
    out.append(f"<rect x='{lx}' y='72' width='12' height='12' rx='2' fill='{col}'/>")
    text(lx + 18, 82, name, 12)
    lx += 90
text(lx + 6, 82, "○ excluded at scoping (narrower VO2max scope)", 12, MUTED)

# axis: answers 0..N, gridlines, and the 50% line used by the "most say include" rule
for t in (0, N // 3, 2 * N // 3, N):
    x = bar_x + bar_w * t / N
    out.append(f"<line x1='{x}' y1='{top - 6}' x2='{x}' y2='{H - 58}' stroke='{GRID}'/>")
    text(x, top - 10, str(t), 11, MUTED, "middle")
text(bar_x + bar_w + 8, top - 10, "answers", 11, MUTED)
half = bar_x + bar_w * 0.5

y = top
for r in rows:
    title = titles[r["record_id"]]
    short = title if len(title) <= 66 else title[:63].rstrip() + "…"
    mark = "○ " if r["pilot_group"] == "scoping-excluded" else ""
    text(bar_x - 10, y + row_h - 2, mark + short, 10.5, INK, "end")
    x = bar_x
    segs = [(r["include"], C_INC), (r["unsure"], C_UNS), (r["exclude"], C_EXC)]
    segs = [(n, c) for n, c in segs if n]
    for i, (n, col) in enumerate(segs):
        w = bar_w * n / N - (2 if i < len(segs) - 1 else 0)  # 2px surface gap between segments
        out.append(f"<rect x='{x:.1f}' y='{y}' width='{max(w, 1):.1f}' height='{row_h}' fill='{col}' rx='1.5'>"
                   f"<title>{escape(title)}: {r['include']} include, {r['unsure']} unsure, {r['exclude']} exclude</title></rect>")
        x += bar_w * n / N
    y += row_h + gap

out.append(f"<line x1='{half}' y1='{top - 6}' x2='{half}' y2='{y}' stroke='{INK}' stroke-dasharray='3 3' stroke-width='1'/>")
n_below = sum(1 for r in rows if r["include"] * 2 <= N)
text(half, y + 18, f"Half the answers. Under the rule \"most say include\", the {n_below} records whose blue stops", 11.5,
     MUTED, "middle")
text(half, y + 34, "short of this line are excluded; under the two looser rules every record goes on.", 11.5, MUTED,
     "middle")

out.append("</svg>")
dest = Path(__file__).with_name("strip.svg")
dest.write_text("\n".join(out), encoding="utf-8")
print(f"wrote {dest}")
