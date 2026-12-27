"""Summarise the screening: where the studies ended up, and where the models and prompts differ. Calls no model and
changes no reference. Covers the references screened with the current settings and text. Writes to data/03_screen_tiab/:
  summary.md   how many studies are in each tier, how often the answers agree on each question, and what the models
               differ on
  papers.csv   one row per reference: where it is and why, what it studied, and what the models differ on
  out_of_scope.md  every study out of scope with the reason, those the models differ on first

Usage:
  python pipeline/03_screen_tiab/summarise.py
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline import references  # noqa: E402
from pipeline.lib import describe, directness  # noqa: E402
from pipeline.overview import HEADINGS  # noqa: E402
from pipeline.run_figure import link, name  # noqa: E402

QUESTIONS = {"exposed": "Has the exposure", "own_data": "Own data", **HEADINGS, "differ": "Differ in more than the exposure"}


def corrected(step: dict) -> list[str]:
    """Each corrected answer: the question, what the models said together and what it was corrected to."""
    return [f"{QUESTIONS[c['question']].lower()}: {c['correct']} (the models: {c['models_said']})" for c in step.get("corrected", [])]


def reason(step: dict) -> str:
    """The reason, with the elements called what the tables call them."""
    why = re.sub(r"\b(condition|comparison)(?=: )", lambda m: HEADINGS[m[1]].lower(), step["reason"])
    return why + "".join(f" Corrected, {c}." for c in corrected(step))


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:.0f}%" if b else "–"


def agreement(per_ref: dict) -> list[list[str]]:
    """For each question: how often the models agree (each by its own majority), and how often two prompts of the same
    model do. Both compare marks, so two categories with the same mark count as the same answer."""
    out = []
    for q, label in QUESTIONS.items():
        same = n = same_prompt = n_prompt = 0
        for models in per_ref.values():
            own = {directness.majority([r[q][0] for r in rs]) for rs in models.values()}
            if len(models) > 1:
                n, same = n + 1, same + (len(own) == 1)
            for rs in models.values():
                for x, y in combinations(rs, 2):
                    n_prompt, same_prompt = n_prompt + 1, same_prompt + (x[q][0] == y[q][0])
        out.append([label, pct(same, n), pct(same_prompt, n_prompt)])
    return out


def said(step: dict, q: str) -> str:
    """What each model answered to one question."""
    return "; ".join(f"{m}: " + ", ".join(f"{c} ({n})" for c, n in a[q].items()) for m, a in step["answers"].items())


def entry(ref: dict) -> str:
    title = " ".join(ref["title"].split()).rstrip(".")
    return f"- [{title}]({link(ref)})" + (" (title only)" if ref["abstract"] == "none" else "")


def paper(ref: dict) -> dict:
    """One reference as a row. The mark columns say whether what is beside them is the target or a substitute. Papers of one
    study have the same `study`; a paper not linked to another has its own id there, so that each value is one study."""
    s = ref["steps"]["screening"]
    row = {"reference": ref["id"], "study": ref.get("study") or ref["id"], "paper": name(ref),
           "title": " ".join(ref["title"].split()), "result": s["outcome"], "reason": reason(s)}
    for e, m in s["marks"].items():
        head = HEADINGS[e].lower().replace(" (", "_").rstrip(")")
        row |= {head: "; ".join(m["what"]) or "unclear", f"{head}_mark": m["mark"]}
    return {**row, "disease": s["tags"].get("disease", ""), "strength_training": s["tags"]["strength_training"],
            "corrected": "; ".join(corrected(s)),
            "models_differ_on": "; ".join(QUESTIONS[q].lower() for q in s["models_differ"]), "link": link(ref)}


def main():
    cfg = yaml.safe_load(describe.DEFAULT_CONFIG.read_text())
    claim = describe.load_claim()
    settings, asked = describe.settings_fingerprint(cfg, claim), describe.asked_fingerprint(cfg, claim)
    out_dir = ROOT / cfg["screening"]["out_dir"]
    refs = {i: r for i, r in references.load_all(references.REFS).items()
            if "answers" in r.get("steps", {}).get("screening", {}) and references.due(r, settings) != "screening"}
    if not refs:
        raise SystemExit("nothing is screened with the current settings")
    steps = {i: r["steps"]["screening"] for i, r in refs.items()}
    per_ref, missing, n_answers, unusable = defaultdict(lambda: defaultdict(list)), 0, 0, 0
    with (out_dir / "answers.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["asked"] != asked or r["record_id"] not in refs or r["text"] != steps[r["record_id"]]["text"]:
                continue
            n_answers += 1
            if not r["answer"]:
                unusable += 1
                continue
            per_ref[r["record_id"]][r["model_id"]].append(directness.reading(json.loads(r["answer"]), claim))
            missing += int(r["quotes_missing"]) > 0

    tiers = Counter(s["outcome"] for s in steps.values())
    s = ["# Screening summary", ""]
    runs = sorted((ROOT / "docs" / "runs").glob("*.svg"))
    if runs:
        name = f"../../docs/runs/{runs[-1].stem}"
        s += [f"[![What the latest run changed]({name}.svg)]({name}.md)", "",
              f"The latest run; [its page]({name}.md) links to every study in the figure. The rest covers all references "
              "screened with the current settings.", ""]
    s += [f"{len(refs)} references, {n_answers} answers ({unusable} unusable). In {missing} answers at least one quote is not "
          "in the text word for word.", "",
          "## Where the studies are", "", "Decided by code from the answers ([the rules](../../RULES.md)), after [corrections](#corrections).", "",
          "| Tier | References | The models differ on at least one question |", "|---|---|---|"]
    for t in directness.TIERS:
        differ = sum(1 for x in steps.values() if x["outcome"] == t and x["models_differ"])
        s.append(f"| {references.TIER_NAMES[t]} | {tiers[t]} | {differ} |")
    fixed = [i for i in sorted(refs) if steps[i].get("corrected")]
    s += ["", "## Corrections", "",
          f"{len(fixed)} references have an answer that someone corrected ([how to](../../pipeline/03_screen_tiab/README.md#corrections)). "
          "The models' own answers are not changed, and the agreement below is about those.", ""]
    for i in fixed:
        s.append(entry(refs[i]) + f": {references.TIER_NAMES[steps[i]['outcome']].lower()}")
        s += [f"  - {text[0].upper()}{text[1:]}. {c['reason']} ({c['location']}; {c['by']}, {c['date']})"
              for text, c in zip(corrected(steps[i]), steps[i]["corrected"])]
        s += [f"  - Each model on {QUESTIONS[c['question']].lower()}: {said(steps[i], c['question'])}" for c in steps[i]["corrected"]]
    s += ["", "## How often the answers agree", "",
          "Agreement, not accuracy: both models can be wrong in the same way.", "",
          "| Question | The two models agree | Two prompts of the same model agree |", "|---|---|---|"]
    s += ["| " + " | ".join(row) + " |" for row in agreement(per_ref)]
    split = sorted((i for i in refs if steps[i]["models_differ"]),
                   key=lambda i: (directness.TIERS.index(steps[i]["outcome"]), i))
    s += ["", f"## Where the models differ ({len(split)})", "",
          "The number of each model's answers is in brackets.", ""]
    for i in split:
        s.append(entry(refs[i]) + f": {references.TIER_NAMES[steps[i]['outcome']].lower()}")
        s += [f"  - {QUESTIONS[q]}: {said(steps[i], q)}" for q in steps[i]["models_differ"]]
    (out_dir / "summary.md").write_text("\n".join(s) + "\n", encoding="utf-8")

    papers = [paper(refs[i]) for i in sorted(refs, key=lambda i: (directness.TIERS.index(steps[i]["outcome"]),
                                                                  refs[i].get("year", ""), i))]
    with (out_dir / "papers.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(papers[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(papers)

    out = sorted((i for i in refs if steps[i]["outcome"] == "out_of_scope"), key=lambda i: (not steps[i]["models_differ"], i))
    lines = ["# Out of scope, by title and abstract", "",
             f"{len(out)} studies. They stay in the collection, but nothing is extracted from them. A study that is here by "
             "mistake does not show up anywhere later, so this list is where to look for one. Those the models differ on come "
             "first. What counts is set in [`config/claim.yaml`](../../config/claim.yaml), and anyone can change it.", ""]
    for i in out:
        lines.append(entry(refs[i]) + f"  \n  {reason(steps[i])}"
                     + (f" The models differ on: {', '.join(QUESTIONS[q].lower() for q in steps[i]['models_differ'])}."
                        if steps[i]["models_differ"] else ""))
    (out_dir / "out_of_scope.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote summary.md, papers.csv and out_of_scope.md to {out_dir}")


if __name__ == "__main__":
    main()
