"""Check the pilot of the short extraction against the list of right answers. Calls no model.

    python pipeline/04_extract/check_short.py --config pilots/04_extract-short/config.yaml

The list has one row for each place where a study has a result (expected), or could have (optional), and rows for numbers
that should not be taken (none). `a / b` means that either is right. Writes right_answers.md next to the values:
places missed and places too many, by reading, and the mistakes that every model made.
"""

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from extract_abstracts import read  # noqa: E402
from extract_short import jobs_for  # noqa: E402
from pipeline import references  # noqa: E402
from pipeline.lib import describe, llm, short  # noqa: E402
from pipeline.lib import extraction as x  # noqa: E402

PLACE = ("population", "condition", "comparison", "outcome", "tissue")


def fits(place: tuple, right: dict) -> bool:
    return all(p in right[k].split(" / ") for p, k in zip(place, PLACE))


def numbers(s: str) -> set:
    return {n for _, n in x.numbers(x.clean(s))}


def check(answer: dict, right: list[dict], claim: dict) -> dict:
    """{kind of mistake: [what]} for one reading of one reference, and how many places were expected and found."""
    found, wrong = short.places(answer, claim), defaultdict(list)
    listed = [r for r in right if r["row"] != "none"]
    expected = [r for r in listed if r["row"] == "expected"]
    for r in expected:
        at = [p for p in found if fits(p, r)]
        name = ", ".join(r[k] for k in PLACE if r[k])
        if not at:
            wrong["missed"].append(name)
            continue
        here = [(q, c) for q in answer["results"] if (c := short.comparison_of(answer, q))
                and any((c["population"], c["condition"], c["comparison"], q["category"]) == p[:4] for p in at)]
        got = set().union(*(numbers(q[k]) for q, _ in here for k in ("value_with", "value_without", "difference", "p")))
        if not numbers(r["number"]) <= got:
            wrong["number missed"].append(f"{r['number']} ({name})")
        if not any(c["assignment"] == r["assignment"] for _, c in here):
            wrong["assignment"].append(f"{' / '.join(sorted({c['assignment'] for _, c in here}))}, not {r['assignment']}")
    wrong["too many"] = [", ".join(filter(None, p)) for p in sorted(found) if not any(fits(p, r) for r in listed)]
    for r in right:
        if r["row"] == "none" and r["number"]:
            for q in answer["results"]:
                if any(numbers(r["number"]) & numbers(q[k]) for k in ("value_with", "value_without", "difference")):
                    wrong["should not be taken"].append(f"{r['number']}: {r['why']}")
                    break
    return {"expected": len(expected), "found": len(expected) - len(wrong["missed"]), "wrong": {k: v for k, v in wrong.items() if v}}


def report(checked: dict, titles: dict) -> str:
    """checked: {(reference, model, reading): result of check()}."""
    models = sorted({m for _, m, _ in checked})
    kinds = ["missed", "too many", "number missed", "assignment", "should not be taken"]
    out = ["# Right answers: the short extraction", "", "Made by `check_short.py`. The list was written by Claude Opus 5.6 before the "
           "run, on abstracts chosen to be difficult, so the figures don't say how accurate the models are in general.", "",
           "| Model | Places found | " + " | ".join(k.capitalize() for k in kinds) + " |", "|---|---" + "|---" * len(kinds) + "|"]
    for m in models:
        cs = [c for (_, mm, _), c in checked.items() if mm == m]
        out.append(f"| {m} | {sum(c['found'] for c in cs)} of {sum(c['expected'] for c in cs)} | "
                   + " | ".join(str(sum(len(c["wrong"].get(k, [])) for c in cs)) for k in kinds) + " |")
    who = defaultdict(lambda: defaultdict(set))
    for (ref, m, n), c in checked.items():
        for k, items in c["wrong"].items():
            for i in items:
                who[ref][k, i].add((m, n))
    total = {ref: len({(m, n) for r, m, n in checked if r == ref}) for ref, _, _ in checked}
    out += ["", "## Mistakes both models made", "", "These don't show up as disagreement, so they matter most.", ""]
    shared = [f"- {titles[ref]} ({ref}): {k}: {i}" for ref in sorted(who) for (k, i), ms in sorted(who[ref].items())
              if len({m for m, _ in ms}) == len(models)]
    out += shared or ["None."]
    out += ["", "## All mistakes", ""]
    for ref in sorted(who):
        out += [f"**{titles[ref]}** ({ref})", ""]
        out += [f"- {k}: {i} ({len(ms)} of {total[ref]} readings: {', '.join(f'{m} {n}' for m, n in sorted(ms))})"
                for (k, i), ms in sorted(who[ref].items())] + [""]
    return "\n".join(out).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    cfg = yaml.safe_load(ap.parse_args().config.read_text(encoding="utf-8"))["short_extraction"]
    claim, cache = describe.load_claim(), llm.Cache(ROOT / cfg["cache"])
    refs, right = references.load_all(references.REFS), read(ROOT / cfg["right_answers"])
    checked = {}
    for i in cfg["only"]:
        for j in jobs_for(refs[i], cfg, claim):
            if answer := (cache.get(j["key"]) or {}).get("parsed"):
                checked[i, j["meta"]["model_id"], j["meta"]["reading"]] = check(answer, [r for r in right if r["reference"] == i], claim)
    if not checked:
        raise SystemExit("No answers yet. Run extract_short.py first.")
    path = ROOT / cfg["out_dir"] / "right_answers.md"
    path.write_text(report(checked, {i: refs[i]["title"] for i in cfg["only"]}), encoding="utf-8")
    print(f"{len(checked)} readings checked: {path}")


if __name__ == "__main__":
    main()
