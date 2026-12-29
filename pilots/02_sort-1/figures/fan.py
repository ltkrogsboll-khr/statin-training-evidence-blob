"""Draw the pilot run as a fan-out / fan-in diagram (fan.svg), from the run's own files:
the settings, the prompt manifest, the combined results and the call traces.

Usage: python pilots/02_sort-1/figures/fan.py
"""

import csv
import json
import sys
from html import escape
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from pipeline.lib.llm import PRICES  # noqa: E402

cfg = yaml.safe_load((ROOT / "pilots/02_sort-1/config.yaml").read_text())
pc, sc, rules = cfg["prompts"], cfg["screening"], cfg["combine"]["rules"]
manifest = json.loads((ROOT / pc["out_dir"] / "manifest.json").read_text())
with (ROOT / sc["out_dir"] / "combined.csv").open() as f:
    combined = list(csv.DictReader(f))


def cost(trace: Path) -> float:
    total = 0.0
    with trace.open() as f:
        for r in csv.DictReader(f):
            pin, pout = PRICES[r["model"]]
            c = (int(r["input_tokens"]) * pin + int(r["output_tokens"]) * pout) / 1e6
            total += c * (0.5 if r["mode"] == "batch" else 1.0)
    return total


cost_prompts = cost(ROOT / pc["out_dir"] / "calls.csv")
cost_screen = cost(ROOT / sc["out_dir"] / "calls.csv")
gens = pc["generators"]
framings = list(pc["framings"])
reps = sc["repeats"]
n_rec = len(combined)
attempts = {p["id"]: p["attempts"] for p in manifest["prompts"]}
n_rejected = sum(a - 1 for a in attempts.values())
n_drafts = len(attempts) + n_rejected
n_prompts = len(manifest["prompts"])
per_record = n_prompts * reps * len(sc["models"])

# ------------------------------------------------------------------ layout
W, H = 1180, 680
INK, MUTED, LINE, ACCENT, REJECT = "#26323d", "#6b7783", "#b8c0c8", "#1f6f8b", "#b5523b"
FONT = "font-family='system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif'"
out = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' {FONT}>",
       f"<rect width='{W}' height='{H}' fill='#ffffff'/>"]


def text(x, y, s, size=12, color=INK, anchor="start", weight="normal", italic=False):
    st = " font-style='italic'" if italic else ""
    out.append(f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' text-anchor='{anchor}' "
               f"font-weight='{weight}'{st}>{escape(s)}</text>")


def box(x, y, w, h, fill="#ffffff", stroke=INK, rx=6, sw=1.2):
    out.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' stroke='{stroke}' "
               f"stroke-width='{sw}'/>")


def curve(x1, y1, x2, y2, color=LINE, width=1.2, opacity=1.0, dash=False):
    mx = (x1 + x2) / 2
    d = " stroke-dasharray='4 3'" if dash else ""
    out.append(f"<path d='M{x1},{y1} C{mx},{y1} {mx},{y2} {x2},{y2}' fill='none' stroke='{color}' "
               f"stroke-width='{width}' stroke-opacity='{opacity}'{d}/>")


text(40, 40, "One pilot run: fan out, then back in", 20, weight="600")
text(40, 62, f"Screening {n_rec} records on title and abstract. Every number is from the run.", 13, MUTED)

top, bottom = 110, 560
mid = (top + bottom) / 2

# column 1: protocol
x1, w1, h1 = 40, 150, 78
box(x1, mid - h1 / 2, w1, h1, fill="#f4f6f8")
text(x1 + w1 / 2, mid - 12, "Protocol", 14, anchor="middle", weight="600")
text(x1 + w1 / 2, mid + 6, "claim and", 12, MUTED, "middle")
text(x1 + w1 / 2, mid + 21, "inclusion rule", 12, MUTED, "middle")

# column 2: generators; column 3: framings
x2, w2, h2 = 250, 120, 44
x3, w3, h3, gap3 = 430, 118, 17, 5
group_h = len(framings) * (h3 + gap3) - gap3
span = (bottom - top - 30)
g_centres = [top + 15 + span * (i + 0.5) / len(gens) for i in range(len(gens))]
chip_rows = []  # (y centre, prompt id)
rejected_at = []
for g, gy in zip(gens, g_centres):
    curve(x1 + w1, mid, x2, gy, LINE, 1.6)
    box(x2, gy - h2 / 2, w2, h2)
    name = g["model"].replace("claude-", "").replace("-5-5", " 5.5").capitalize()
    text(x2 + w2 / 2, gy + 4, name, 13, anchor="middle", weight="600")
    y0 = gy - group_h / 2
    for k, fr in enumerate(framings):
        cy = y0 + k * (h3 + gap3) + h3 / 2
        pid = f"{g['id']}__{fr}"
        curve(x2 + w2, gy, x3, cy, LINE, 1)
        box(x3, cy - h3 / 2, w3, h3, rx=4, sw=1)
        text(x3 + 8, cy + 4, fr.replace("_", " "), 11)
        chip_rows.append((cy, pid))
        extra = attempts.get(pid, 1) - 1
        for e in range(extra):  # rejected drafts as marks inside the chip, right end
            ex = x3 + w3 - 8 - (extra - e) * 14
            out.append(f"<rect x='{ex}' y='{cy - 5}' width='10' height='10' rx='2' fill='#fbeae6' stroke='{REJECT}'/>")
        if extra:
            rejected_at.append((x3 + w3 - 8 - extra * 14, cy, extra))

for rx_, ry_, extra in rejected_at:  # label above the chip column, with a leader line
    ly = top - 6
    out.append(f"<line x1='{rx_ + 5}' y1='{ry_ - 6}' x2='{rx_ + 5}' y2='{ly + 4}' stroke='{REJECT}' stroke-width='1'/>")
    text(rx_ + 5, ly, f"{extra} drafts rejected (widened the rule), rewritten from scratch", 11, REJECT, "middle")

# column 4: checker gate
xg, wg = 625, 24
out.append(f"<rect x='{xg}' y='{top}' width='{wg}' height='{bottom - top}' rx='5' fill='{ACCENT}' fill-opacity='0.12' "
           f"stroke='{ACCENT}'/>")
out.append(f"<text transform='translate({xg + wg / 2 + 4},{mid}) rotate(-90)' font-size='12' fill='{ACCENT}' "
           f"text-anchor='middle' font-weight='600'>Opus 5.5 check: pass or fail, never rewrite</text>")
for cy, _ in chip_rows:
    out.append(f"<line x1='{x3 + w3}' y1='{cy}' x2='{xg}' y2='{cy}' stroke='{LINE}'/>")

# column 5: prompts x repeats as dots
xd, dd = 680, 15
for cy, _ in chip_rows:
    out.append(f"<line x1='{xg + wg}' y1='{cy}' x2='{xd}' y2='{cy}' stroke='{LINE}'/>")
    for r in range(reps):
        out.append(f"<circle cx='{xd + r * dd}' cy='{cy}' r='4.2' fill='{ACCENT}'/>")
xd_end = xd + (reps - 1) * dd + 5

# column 6: combining rules; column 7: decision
x6, w6, h6 = 860, 170, 50
r_centres = [mid + (i - (len(rules) - 1) / 2) * 78 for i in range(len(rules))]
for cy, _ in chip_rows:
    for ry in r_centres:
        curve(xd_end, cy, x6, ry, ACCENT, 0.8, 0.13)
x7, w7, h7 = 1070, 92, 78
for rule, ry in zip(rules, r_centres):
    fw = sum(1 for r in combined if r[rule["name"]] == "forward")
    box(x6, ry - h6 / 2, w6, h6)
    label = {"any": "any include or unsure", "majority": "most include or unsure",
             "include_majority": "most say include"}.get(rule["name"], rule["name"])
    text(x6 + 10, ry - 5, label, 12, weight="600")
    text(x6 + 10, ry + 13, f"{fw} forwarded, {n_rec - fw} excluded", 12, MUTED)
    curve(x6 + w6, ry, x7, mid, LINE, 1.6)
box(x7, mid - h7 / 2, w7, h7, fill="#f4f6f8")
text(x7 + w7 / 2, mid - 10, "One", 13, anchor="middle", weight="600")
text(x7 + w7 / 2, mid + 6, "decision", 13, anchor="middle", weight="600")
text(x7 + w7 / 2, mid + 22, "per record", 12, MUTED, "middle")

# captions
cap_y = bottom + 34
for x, line1, line2 in [
    (x1 + w1 / 2, "1 protocol", ""),
    (x2 + w2 / 2, f"{len(gens)} generator models", ""),
    (x3 + w3 / 2, f"{len(framings)} framings each", f"{n_drafts} drafts written"),
    (xd + dd + 20, f"{reps} repeats each", f"{per_record} answers per record"),
    (x6 + w6 / 2, f"{len(rules)} combining rules", ""),
    (x7 + w7 / 2, f"{n_rec} records", ""),
]:
    text(x, cap_y, line1, 12, INK, "middle", "600")
    if line2:
        text(x, cap_y + 16, line2, 12, MUTED, "middle")
text(xg + wg / 2, bottom + 16, f"{n_prompts} pass, {n_rejected} rejected", 12, ACCENT, "middle", "600")
text(40, H - 16, f"Screening model: Haiku 5.5 only. {per_record} answers × {n_rec} records = {per_record * n_rec:,} "
                 f"answers. Cost: prompts ${cost_prompts:.2f}, screening ${cost_screen:.2f} (batch).", 12, MUTED)

out.append("</svg>")
dest = Path(__file__).with_name("fan.svg")
dest.write_text("\n".join(out), encoding="utf-8")
print(f"wrote {dest}")
