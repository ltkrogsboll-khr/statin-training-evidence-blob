"""Combine the screening answers for each record under each combining rule, and describe the spread.

Reads decisions.csv (from screen.py); calls no model and changes no reference. For the references it covers those
screened with the current settings and text. Writes:
  combined.csv  one row per record: title, answer counts (in all and per model), the decision under each rule, outcome
  excluded.md   records excluded under the deciding rule, with title, link and the reasons given
  summary.md    the figure of the latest run, counts per rule, and how far the answers spread by framing, generator,
                prompt and repeat

Usage:
  python pipeline/03_screen_tiab/combine.py [--config config/default.yaml]
"""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline import references  # noqa: E402
from pipeline.lib.screening import (  # noqa: E402
    DECISIONS, DEFAULT_CONFIG, contested, decide, deciding_rule, outcome, settings_fingerprint)


def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "–"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=DEFAULT_CONFIG, type=Path)
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    sc = cfg["screening"]
    rules = cfg["combine"]["rules"]
    out_dir = ROOT / sc["out_dir"]

    with (out_dir / "decisions.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if "records" in sc:
        with (ROOT / sc["records"]).open(encoding="utf-8") as f:
            recs = {r["record_id"]: r for r in csv.DictReader(f)}
    else:
        recs = references.load_all(references.REFS)
        settings = settings_fingerprint(cfg)
        rows = [r for r in rows if r["settings"] == settings and r["record_id"] in recs
                and r["text"] == references.fingerprint(recs[r["record_id"]])]
    if not rows:
        raise SystemExit("no answers to combine")
    models = list(dict.fromkeys(r["model_id"] for r in rows))

    per_record = defaultdict(Counter)
    per_model = defaultdict(lambda: {m: Counter() for m in models})
    reasons = defaultdict(list)
    for r in rows:
        per_record[r["record_id"]][r["decision"]] += 1
        per_model[r["record_id"]][r["model_id"]][r["decision"]] += 1
        if r["decision"] == "exclude":
            reasons[r["record_id"]].append(r["reason"])

    # combined.csv
    combined = []
    for rid, c in per_record.items():
        ab = recs[rid].get("abstract")
        has_abstract = bool(ab) and ab != "none"
        row = {"record_id": rid, "title": recs[rid]["title"], "title_only": "no" if has_abstract else "yes",
               "pilot_group": recs.get(rid, {}).get("pilot_group", ""),
               "n": sum(c.values()), "include": c["include"], "unsure": c["unsure"], "exclude": c["exclude"],
               "no_answer": c["no-answer"]}
        for rule in rules:
            row[rule["name"]] = decide(per_model[rid], rule)
        if "clear_include" in cfg["combine"]:
            row["outcome"] = outcome(per_model[rid], cfg, has_abstract)
        for m in models:
            for d in DECISIONS:
                row[f"{m}_{d}"] = per_model[rid][m][d]
        combined.append(row)
    with (out_dir / "combined.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(combined[0].keys()))
        w.writeheader()
        w.writerows(combined)

    # excluded.md
    listed = [deciding_rule(cfg)] if "decides" in cfg["combine"] else rules
    lines = ["# Excluded at title/abstract screening", "",
             "A wrongly excluded study does not show up anywhere later, so this list is where to look for one. The most "
             "contested come first. Answers are include / unsure / exclude, followed by up to three of the reasons given "
             "for excluding.", ""]
    for rule in listed:
        ex = [r for r in combined if r[rule["name"]] == "exclude"]
        ex.sort(key=lambda r: (-contested([r[d] for d in DECISIONS]), r["title"]))
        split = [r for r in ex if r["include"] or r["unsure"]]
        same = [r for r in ex if not (r["include"] or r["unsure"])]
        lines += [f"## Rule: {rule['name']} ({len(ex)} excluded)", "", rule["description"], ""]

        def entry(r):
            rec = recs[r["record_id"]]
            link = f"https://pubmed.ncbi.nlm.nih.gov/{rec['pmid']}/" if rec.get("pmid") else rec.get("url", "")
            return f"- **{r['title']}** {link}" + (" (title only)" if r["title_only"] == "yes" else "")

        if split:
            lines += [f"### Some answers differ ({len(split)})", ""]
            for r in split:
                counts = "; ".join(f"{m} " + " / ".join(str(r[f"{m}_{d}"]) for d in DECISIONS) for m in models)
                lines += [entry(r) + "  ", f"  {counts}"]
                lines += [f"  - {reason}" for reason in list(dict.fromkeys(reasons[r["record_id"]]))[:3]]
            lines.append("")
        if same:
            lines += [f"### Every answer is exclude ({len(same)})", ""]
            for r in same:
                lines += [entry(r) + "  ", f"  {reasons[r['record_id']][0]}"]
            lines.append("")
    (out_dir / "excluded.md").write_text("\n".join(lines), encoding="utf-8")

    # summary.md
    n_rec = len(combined)
    s = ["# Screening summary", ""]
    runs = [] if "records" in sc else sorted((ROOT / "docs" / "runs").glob("*.svg"))
    if runs:  # what the latest run added (from run_figure.py); not for pilots
        name = f"../../docs/runs/{runs[-1].stem}"
        s += [f"[![What the latest run added]({name}.svg)]({name}.md)", "",
              "The latest run; [its page](" + name + ".md) links to every study in the figure. The rest of this summary "
              "covers all references screened so far.", ""]
    s += [f"{n_rec} records, {len(rows)} answers.", "",
         "## Decisions under each combining rule", "", "| Rule | Forwarded | Excluded |", "|---|---|---|"]
    for rule in rules:
        fw = sum(1 for r in combined if r[rule["name"]] == "forward")
        s.append(f"| {rule['name']} | {fw} | {n_rec - fw} |")
    changes = [r for r in combined if len({r[rule['name']] for rule in rules}) > 1]
    s += ["", f"Records whose decision depends on the rule: {len(changes)}.", ""]

    if "clear_include" in cfg["combine"]:
        n_out = Counter(r["outcome"] for r in combined)
        s += ["## Outcome", "", f"Sent on by the rule `{cfg['combine']['decides']}`, and included if clear: "
              + cfg["combine"]["clear_include"]["description"], "",
              "| Outcome | Records |", "|---|---|"]
        s += [f"| {o} | {n_out[o]} |" for o in ("include", "unresolved", "exclude")] + [""]
        open_ = sorted((r for r in combined if r["outcome"] == "unresolved"), key=lambda r: (r["include"], r["record_id"]))
        if open_:
            s += ["### Unresolved", "", "Answers are include / unsure / exclude.", "",
                  "| Record | " + " | ".join(models) + " |", "|---|" + "---|" * len(models)]
            for r in open_:
                title = recs[r["record_id"]]["title"].replace("|", "\\|")
                s.append(f"| {title} ({r['record_id']}) | " + " | ".join(
                    " / ".join(str(per_model[r["record_id"]][m][d]) for d in DECISIONS) for m in models) + " |")
            s.append("")

    unanimous = sum(1 for c in per_record.values() if len([d for d in ("include", "unsure", "exclude") if c[d]]) == 1)
    s += ["## Spread of answers", "",
          f"Records where every answer was the same: {unanimous} of {n_rec} ({pct(unanimous, n_rec)}).", ""]

    def share_table(key, title):
        t = defaultdict(Counter)
        for r in rows:
            t[r[key]][r["decision"]] += 1
        out = [f"### By {title}", "", f"| {title} | include | unsure | exclude | no answer |", "|---|---|---|---|---|"]
        for k in sorted(t):
            c = t[k]
            n = sum(c.values())
            out.append(f"| {k} | {pct(c['include'], n)} | {pct(c['unsure'], n)} | {pct(c['exclude'], n)} | {c['no-answer']} |")
        return out + [""]

    if len(models) > 1:
        own = {"forward_when": ["include", "unsure"], "threshold": "majority"}
        pattern = Counter()
        for rid in per_record:
            pattern[tuple(decide({m: per_model[rid][m]}, own) for m in models)] += 1
        s += ["### Where the models agree", "",
              "Each model's own majority (include or unsure = forward).", "",
              "| " + " | ".join(models) + " | Records |", "|" + "---|" * (len(models) + 1)]
        s += ["| " + " | ".join(k) + f" | {n} |" for k, n in pattern.most_common()] + [""]
        s += share_table("model_id", "model")
    s += share_table("framing", "framing") + share_table("generator", "generator") + share_table("prompt_id", "prompt")

    reps = defaultdict(set)
    for r in rows:
        reps[(r["record_id"], r["model_id"], r["prompt_id"])].add(r["decision"])
    same = sum(1 for v in reps.values() if len(v) == 1)
    if sc["repeats"] > 1:
        s += ["### Repeats", "", f"Same record, model and prompt: all repeats gave the same answer in {same} of "
          f"{len(reps)} cases ({pct(same, len(reps))}).", ""]

    # Variation by dimension: compare answers that differ in one thing only.
    dims = ["repeat", "framing", "generator", "model_id"]
    labels = {"repeat": "Repeat (same prompt and model)", "framing": "Framing (same generator)",
              "generator": "Generator (same framing)", "model_id": "Screening model"}
    var_rows = []
    for dim in dims:
        levels = sorted({r[dim] for r in rows})
        if len(levels) < 2:
            var_rows.append({"dimension": dim, "label": labels[dim], "levels": len(levels), "pairs": 0,
                             "pairs_answer_differs": "", "pairs_forward_differs": "", "records_affected": ""})
            continue
        groups_ = defaultdict(list)
        for r in rows:
            groups_[tuple(r[d] for d in ["record_id"] + dims if d != dim)].append(r["decision"])
        pairs = diff3 = diff2 = 0
        affected = set()
        for key, ds in groups_.items():
            for i in range(len(ds)):
                for j in range(i + 1, len(ds)):
                    pairs += 1
                    if ds[i] != ds[j]:
                        diff3 += 1
                        affected.add(key[0])
                    if (ds[i] == "exclude") != (ds[j] == "exclude"):
                        diff2 += 1
        var_rows.append({"dimension": dim, "label": labels[dim], "levels": len(levels), "pairs": pairs,
                         "pairs_answer_differs": round(diff3 / pairs, 4), "pairs_forward_differs": round(diff2 / pairs, 4),
                         "records_affected": len(affected)})
    var_rows.append({"dimension": "combining_rule", "label": "Combining rule", "levels": len(rules), "pairs": "",
                     "pairs_answer_differs": "", "pairs_forward_differs": "", "records_affected": len(changes)})
    with (out_dir / "variation.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(var_rows[0].keys()))
        w.writeheader()
        w.writerows(var_rows)
    s += ["## Where the variation comes from", "",
          "Answers compared in pairs that differ in one thing only. Repeats are the noise floor: what one prompt and "
          "model do when asked again. \"Forward vs exclude\" counts only disagreements that would change whether a "
          "record goes on (include and unsure both go on).", "",
          f"| What changes | Levels | Answer differs (include / unsure / exclude) | Forward vs exclude differs | "
          f"Records affected (of {n_rec}) |", "|---|---|---|---|---|"]
    for v in var_rows:
        if v["dimension"] == "combining_rule":
            s.append(f"| {v['label']} | {v['levels']} | – | – | {v['records_affected']} change decision |")
        elif v["pairs"] == 0:
            s.append(f"| {v['label']} | {v['levels']} (fixed) | – | – | – |")
        else:
            s.append(f"| {v['label']} | {v['levels']} | {100 * v['pairs_answer_differs']:.1f}% of {v['pairs']} pairs | "
                     f"{100 * v['pairs_forward_differs']:.1f}% | {v['records_affected']} |")
    s.append("")

    groups = sorted({r["pilot_group"] for r in combined if r["pilot_group"]})
    if groups:
        s += ["## By pilot group", "", "| Group | Records | " + " | ".join(f"forwarded ({r['name']})" for r in rules) + " |",
              "|---|---|" + "---|" * len(rules)]
        for g in groups:
            gr = [r for r in combined if r["pilot_group"] == g]
            s.append(f"| {g} | {len(gr)} | " + " | ".join(
                str(sum(1 for r in gr if r[rule['name']] == "forward")) for rule in rules) + " |")
        s.append("")
    (out_dir / "summary.md").write_text("\n".join(s), encoding="utf-8")
    print(f"wrote combined.csv, excluded.md and summary.md to {out_dir}")


if __name__ == "__main__":
    main()
