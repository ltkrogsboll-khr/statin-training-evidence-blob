"""Sort the described references by the rules in RULES.md and the marks in config/claim.yaml.

Reads the models' answers from data/03_screen_tiab/answers.csv and the corrections of them from corrections.csv, so it calls no model, costs nothing and needs only what is
in the repository. After a change of a mark or a rule, every reference is sorted again; after a
correction, the one it is about. Writes where each study belongs,
and why, to its reference's file.

    python pipeline/03_screen_tiab/sort.py

update.py runs it too, and then redraws the tables and figures.
"""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline import references  # noqa: E402
from pipeline.lib import corrections, describe, directness  # noqa: E402


def read_answers(cfg: dict, claim: dict) -> dict:
    """The answers to the present questions, {(reference, fingerprint of its text): {(model, prompt, repeat): answer}}.
    An answer that could not be used is None."""
    path, asked = ROOT / cfg["screening"]["out_dir"] / "answers.csv", describe.asked_fingerprint(cfg, claim)
    out = defaultdict(dict)
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["asked"] == asked:
                    out[r["record_id"], r["text"]][r["model_id"], r["prompt_id"], int(r["repeat"])] = \
                        json.loads(r["answer"]) if r["answer"] else None
    return out


def expected(cfg: dict) -> list:
    """The answers a reference must have before it is sorted, in the order of the settings."""
    sc, prompts = cfg["screening"], describe.load_prompts(ROOT / cfg["prompts"]["out_dir"])
    return [(m["id"], p["id"], n) for m in sc["models"] for p in prompts for n in range(1, sc["repeats"] + 1)]


def disease(answers: list) -> str:
    """The commonest wording; the shortest if several are equally common."""
    named = Counter(a["disease"].strip() for a in answers if a["disease"].strip())
    return min(named, key=lambda d: (-named[d], len(d), d)) if named else ""


def sort_study(ref: dict, per_model: dict, claim: dict, corrected: list = ()) -> dict:
    """The screening step of one reference, from {model: [answer, ...]} and the corrections of it."""
    title_only = not isinstance(ref["abstract"], dict)
    result = directness.combine({m: [directness.reading(a, claim) for a in answers] for m, answers in per_model.items()},
                                title_only)
    result = corrections.apply(result, corrected, claim, title_only)
    why = directness.reason(result)
    if result["tier"] == "unresolved" and set(ref.get("publication_types", [])) & references.NO_DATA_TYPES:
        # a comment often has the title of the study it is about, so the title alone can't show it
        result["tier"], why = "no_own_data", "Has no abstract, and PubMed lists it as a comment or editorial."
    tags = {"strength_training": result["strength_training"]}
    ill = disease([a for answers in per_model.values() for a in answers])
    return {"outcome": result["tier"], "date": references.today(), "by": "screener", "reason": why,
            "marks": result["marks"], "tags": {**tags, **({"disease": ill} if ill else {})},
            **({"corrected": result["corrected"]} if "corrected" in result else {}),
            "models_differ": result["models_differ"], "answers": result["answers"]}


def main() -> int:
    """Sort what is waiting and has all its answers. A reference without a usable answer from each model keeps waiting."""
    cfg, claim = yaml.safe_load(describe.DEFAULT_CONFIG.read_text()), describe.load_claim()
    settings, answers, needed = describe.settings_fingerprint(cfg, claim), read_answers(cfg, claim), expected(cfg)
    done, moved, waiting = Counter(), Counter(), 0
    refs = references.load_all(references.REFS)
    corrected = corrections.load(ROOT / cfg["screening"]["out_dir"] / "corrections.csv", claim, refs)
    for ref in refs.values():
        rows, step = corrected.get(ref["id"], []), ref.get("steps", {}).get("screening", {})
        changed = bool(step) and not corrections.current(step, rows)
        if "abstract" not in ref or not (references.due(ref, settings) == "screening" or changed):
            continue
        text = references.fingerprint(ref)
        mine, per_model = answers.get((ref["id"], text), {}), defaultdict(list)
        for m, p, n in needed:
            if mine.get((m, p, n)):
                per_model[m].append(mine[m, p, n])
        if set(needed) - set(mine) or len(per_model) < len({m for m, _, _ in needed}):
            waiting += 1
            continue
        before = ref.get("steps", {}).get("screening", {}).get("outcome")
        step = {**sort_study(ref, per_model, claim, rows), "text": text, "settings": settings}
        ref["steps"] = {**ref.get("steps", {}), "screening": step}
        ref["steps"] = {k: ref["steps"][k] for k in references.STEPS if k in ref["steps"]}
        references.save(ref, references.REFS)
        done[step["outcome"]] += 1
        if before and before != step["outcome"]:
            moved[f"{before} to {step['outcome']}"] += 1
    if done:
        print(f"sorted {sum(done.values())} references: " + ", ".join(f"{n} {t}" for t, n in done.most_common()))
        print("moved: " + (", ".join(f"{n} from {m}" for m, n in moved.most_common()) or "none"))
    if waiting:
        print(f"{waiting} not sorted: the models' answers are missing or can't be used")
    return sum(done.values())


if __name__ == "__main__":
    main()
