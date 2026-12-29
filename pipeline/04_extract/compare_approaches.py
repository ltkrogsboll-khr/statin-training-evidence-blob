"""Describe approaches to extraction in the same terms, and list where they differ. Calls no model.

    python pipeline/04_extract/compare_approaches.py --config pilots/04_extract-abstracts-3-approaches/config.yaml

For each approach, every number in an abstract gets the most common answer among the approach's readings (value, field,
group, time, spread type, origin) and the share of all readings that gave it. No approach is the right answer: the places
where they differ go to disagreements.csv, to be read against the abstract. Only answers with one clear winner are
compared; a tie is reported as a tie.

An approach without a folder of its own is read from the run's values.csv, by its models. That is how the first two
iterations of the pilot are looked at again.

Writes consensus.csv (one row per approach, number and aspect), disagreements.csv and approaches.md.
"""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from compare import match_groups, norm, pct, said, signed  # noqa: E402
from pipeline.lib import extraction as x  # noqa: E402
from pipeline.lib import llm  # noqa: E402

ASPECTS = ["value", "field", "group", "time", "spread type", "origin"]
BANDS = [("all", 1.0), ("at least 3/4", 0.75), ("at least half", 0.5), ("fewer", 0.0)]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def what(rows: list[dict], aspect: str) -> tuple:
    how = {"value": lambda r: signed(r["value"]), "field": lambda r: r["field"], "time": lambda r: norm(r["time"]),
           "spread type": lambda r: r["spread_type"], "origin": lambda r: r.get("origin", "own")}
    return tuple(sorted(said(rows, "group") if aspect == "group" else {how[aspect](r) for r in rows}))


def rename(found: dict, onto: dict) -> dict:
    """Give the groups in one answer the names used in another, matched by the numbers they share. A group with no match
    keeps its own name."""
    match = match_groups(found, onto)
    # an unmatched name that means another group in `onto` is marked, so that the two are not mixed up
    others = {g for rows in onto.values() for g in said(rows, "group")}
    for rows in found.values():
        for g in said(rows, "group"):
            match.setdefault(g, f"{g} (other)" if g in others else g)
    return {p: [{**r, "arm": match.get(next(iter(said([r], "group"))), r["arm"])} for r in rows]
            for p, rows in found.items()}


def consensus(readings: list[dict]) -> dict:
    """place -> aspect -> (most common answer or None for a tie, share of all readings that gave it). `found` holds the
    share of readings that picked the number up."""
    out = {}
    for p in sorted({p for r in readings for p in r}):
        have = [r[p] for r in readings if p in r]
        out[p] = {"found": len(have) / len(readings)}
        for a in ASPECTS:
            top = Counter(what(rows, a) for rows in have).most_common(2)
            tie = len(top) > 1 and top[0][1] == top[1][1]
            out[p][a] = (None if tie else top[0][0], top[0][1] / len(readings))
    return out


def load(folder: Path, text: dict, models: list[str]) -> tuple[dict, dict]:
    """reference -> list of readings (place -> rows), and reference -> list of sets of design tags."""
    found, tags = defaultdict(lambda: defaultdict(lambda: defaultdict(list))), defaultdict(lambda: defaultdict(set))
    # In the split task, reading 1 is the first answer to each step, and so on, so each step is counted out of its own.
    name = lambda r: str(r.get("reading") or (r["model_id"], r["prompt_id"], r["repeat"]))  # noqa: E731
    for c in read(folder / "calls.csv"):  # a reading counts also if it gave no rows
        m = {k: str(v) for k, v in json.loads(c["meta"]).items()}
        if m["record_id"] in text and m["model_id"] in models:
            found[m["record_id"]][name(m)], tags[m["record_id"]][name(m)]
    for r in read(folder / "values.csv"):
        if r["reference"] not in text or r["model_id"] not in models:
            continue
        k = name(r)
        if r["field"].startswith("tag_"):
            tags[r["reference"]][k].add((r["field"], norm(r["value"])))
            continue
        status, places = x.locate(text[r["reference"]], r["quote"], r["value"])
        if status == "placed":
            found[r["reference"]][k][places[0]].append(r)
    return ({ref: [dict(v) for v in by.values()] for ref, by in found.items()},
            {ref: list(by.values()) for ref, by in tags.items()})


def describe(readings: dict, frame: dict) -> dict:
    """reference -> consensus, with every reading's group names matched to those of `frame`."""
    return {ref: consensus([rename(r, frame[ref]) for r in rs]) for ref, rs in readings.items()}


def band(share: float) -> str:
    return next(name for name, low in BANDS if share >= low - 1e-9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    cfg = yaml.safe_load(ap.parse_args().config.read_text())
    ex = cfg["extraction"]
    out, ids = ROOT / ex["out_dir"], [p["id"] for p in ex["approaches"]]
    recs = {r["record_id"]: r for r in read(ROOT / ex["records"])}
    text = {ref: x.clean(recs[ref]["title"] + "\n" + recs[ref]["abstract"]) for ref in ex["only"]}
    models = {p["id"]: p["models"] for p in ex["approaches"]}
    folder = {i: out / i if (out / i).is_dir() else out for i in ids}
    loaded = {i: load(folder[i], text, models[i]) for i in ids}
    # group names: every reading is matched to the reading, of any approach, that placed the most numbers
    frame = {ref: max((r for i in ids for r in loaded[i][0].get(ref, [])), key=len, default={}) for ref in text}
    agreed = {i: describe(loaded[i][0], frame) for i in ids}

    with (out / "consensus.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reference", "place", "context", "approach", "found", "aspect", "answer", "share"])
        for i in ids:
            for ref, places in agreed[i].items():
                for p, c in places.items():
                    for a in ASPECTS:
                        ans, share = c[a]
                        w.writerow([ref, p, text[ref][max(0, p - 40):p + 25], i, f"{c['found']:.2f}", a,
                                    "(tie)" if ans is None else " / ".join(ans), f"{share:.2f}"])

    diffs, pair_stats, bands = [], {}, defaultdict(Counter)
    for i, j in combinations(ids, 2):
        s = pair_stats[i, j] = Counter()
        for ref in text:
            A, B = agreed[i].get(ref, {}), agreed[j].get(ref, {})
            for p in sorted(A.keys() | B.keys()):
                fa, fb = A.get(p, {}).get("found", 0), B.get(p, {}).get("found", 0)
                if max(fa, fb) < 0.5:
                    continue
                context = text[ref][max(0, p - 60):p + 40]
                s["numbers"] += 1
                if min(fa, fb) < 0.5:
                    s["one only"] += 1
                    diffs.append([ref, p, context, i, j, "found", f"{fa:.2f}", f"{fb:.2f}", "", ""])
                    continue
                s["both"] += 1
                for a in ASPECTS:
                    (va, sa), (vb, sb) = A[p][a], B[p][a]
                    same = va == vb and va is not None
                    s[a] += same
                    bands[i, j, i, band(sa)][same] += 1
                    bands[i, j, j, band(sb)][same] += 1
                    if not same:
                        show = lambda v: "(tie)" if v is None else " / ".join(v)  # noqa: E731
                        diffs.append([ref, p, context, i, j, a, show(va), show(vb), f"{sa:.2f}", f"{sb:.2f}"])
        for ref in text:
            count = lambda k: Counter(t for tags in loaded[k][1].get(ref, []) for t in tags)  # noqa: E731,B023
            na, nb = (len(loaded[k][1].get(ref, [])) or 1 for k in (i, j))
            ca, cb = count(i), count(j)
            for t in sorted(ca.keys() | cb.keys()):
                a_has, b_has = ca[t] / na > 0.5, cb[t] / nb > 0.5
                if a_has or b_has:
                    s["tags"] += 1
                    s["tags same"] += a_has == b_has
                    if a_has != b_has:
                        diffs.append([ref, "", "", i, j, f"{t[0]}: {t[1]}", f"{ca[t] / na:.2f}", f"{cb[t] / nb:.2f}", "", ""])
    with (out / "disagreements.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [["reference", "place", "context", "approach_1", "approach_2", "about", "said_1", "said_2", "share_1", "share_2"], *diffs])

    md = ["# Approaches to extraction, side by side", "", "Written by `compare_approaches.py`, which explains the counting. "
          "Agreement is not accuracy.", "", "## Each approach", "",
          "| Approach | Readings per abstract | Cost per abstract | Numbers found by at least half of the readings | Items "
          "all readings agree on |", "|---|---|---|---|---|"]
    for i in ids:
        cost = 0
        for c in read(folder[i] / "calls.csv"):
            if json.loads(c["meta"])["model_id"] not in models[i]:
                continue
            pin, pout = llm.PRICES[c["model"]]
            cost += (int(c["input_tokens"]) * pin + int(c["output_tokens"]) * pout) / 1e6 * (0.5 if c["mode"] == "batch" else 1)
        places = [c for ref in text for c in agreed[i].get(ref, {}).values() if c["found"] >= 0.5]
        full = sum(c[a][1] > 1 - 1e-9 for c in places for a in ASPECTS)
        per = Counter(len(v) for v in loaded[i][0].values()).most_common(1)[0][0]
        md.append(f"| {i} | {per} | ${cost / len(text):.3f} | {len(places)} | {pct(full, len(places) * len(ASPECTS))} |")
    md += ["", "## Where two approaches say the same", "", "Numbers found by at least half of the readings in either. The "
           "other columns are for numbers both found.", "",
           "| Approaches | Numbers | Found by both | " + " | ".join(f"Same {a}" for a in ASPECTS) + " | Same design tags |",
           "|" + "---|" * (len(ASPECTS) + 4)]
    for (i, j), s in pair_stats.items():
        md.append(f"| {i}, {j} | {s['numbers']} | {pct(s['both'], s['numbers'])} | "
                  + " | ".join(pct(s[a], s["both"]) for a in ASPECTS) + f" | {pct(s['tags same'], s['tags'])} |")
    md += ["", "## Does agreement within an approach say anything?", "", "How often an item is the same in the other approach, "
           "by the share of the approach's own readings that agreed on it.", "",
           "| Approach | Next to | " + " | ".join(name for name, _ in BANDS) + " |", "|" + "---|" * (len(BANDS) + 2)]
    for i, j in combinations(ids, 2):
        for me, other in ((i, j), (j, i)):
            cells = [bands[i, j, me, name] for name, _ in BANDS]
            md.append(f"| {me} | {other} | " + " | ".join(
                f"{c[True]} of {sum(c.values())}" + (f" ({pct(c[True], sum(c.values()))})" if c else "") for c in cells) + " |")
    (out / "approaches.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[4:]))
    print(f"\n{len(diffs)} differences to read in {out / 'disagreements.csv'}")


if __name__ == "__main__":
    main()
