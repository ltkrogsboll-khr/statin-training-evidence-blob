"""Corrections of what the models read at screening. A correction changes an answer, never where a study belongs: the rules
sort the study again from the corrected answer. The models' own answers stay. The format and how to make one are in
pipeline/03_screen_tiab/README.md. Calls no model."""

import csv
import datetime as dt
from pathlib import Path

from pipeline.lib import directness
from pipeline.lib.directness import ELEMENTS, UNCLEAR

COLUMNS = ["reference", "question", "models_said", "correct", "reason", "location", "by", "date"]
YES_NO = ("exposed", "own_data", "differ")


def _split(s: str) -> list:
    return [x.strip() for x in s.split(";") if x.strip()]


def _mark(claim: dict, question: str, category: str) -> str:
    """The mark the settings give a corrected answer. An outcome can end in its tissue, in brackets."""
    known = claim[question]["categories"]
    if category not in known and question == "outcome" and category.endswith(")"):
        name, _, tissue = category[:-1].rpartition(" (")
        if name in known and tissue in claim["outcome"]["tissues"]:
            return directness.mark_of(claim, question, name, tissue)
    if category not in known and category != UNCLEAR:
        raise ValueError(f"{category!r} is not an answer to {question!r}")
    if question == "outcome" and "tissues" in known.get(category, {}):
        raise ValueError(f"{category!r} needs a tissue in brackets")
    return directness.mark_of(claim, question, category)


def problem(row: dict, claim: dict) -> str:
    """What is wrong with a row, or an empty string."""
    if set(row) != set(COLUMNS):
        return "the columns must be " + ", ".join(COLUMNS)
    empty = [c for c in COLUMNS if not (row[c] or "").strip()]
    if empty:
        return f"{', '.join(empty)} must be filled in"
    try:
        if dt.date.fromisoformat(row["date"]).isoformat() != row["date"]:
            raise ValueError
    except ValueError:
        return "the date must look like 2026-12-27"
    q, correct = row["question"], _split(row["correct"])
    if q in YES_NO:
        return "" if row["correct"] in ("yes", "no", UNCLEAR) else f"{q} must be yes, no or unclear"
    if q not in ELEMENTS:
        return f"question must be one of {', '.join((*ELEMENTS, *YES_NO))}"
    if q != "outcome" and len(correct) != 1:
        return f"{q} takes one answer"
    try:
        for c in correct:
            _mark(claim, q, c)
    except ValueError as e:
        return str(e)
    return ""


def load(path: Path, claim: dict, known) -> dict:
    """The corrections, {reference: [row, ...]}. Stops at a row that can't be used. known: the references there are."""
    out, seen = {}, set()
    if not path.exists():
        return out
    with path.open(newline="", encoding="utf-8") as f:
        for n, row in enumerate(csv.DictReader(f), 2):
            bad = problem(row, claim)
            if not bad and row["reference"] not in known:
                bad = f"no such reference: {row['reference']}"
            if not bad and (row["reference"], row["question"]) in seen:
                bad = "this question is already corrected for this reference; change that row instead"
            if bad:
                raise SystemExit(f"{path.name}, line {n}: {bad}")
            seen.add((row["reference"], row["question"]))
            out.setdefault(row["reference"], []).append({c: row[c] for c in COLUMNS[1:]})
    return out


def said(result: dict, q: str) -> str:
    """The answer the models gave together, as it is written in models_said."""
    return "; ".join(result["marks"][q]["what"]) or UNCLEAR if q in ELEMENTS else result[q]


def apply(result: dict, rows: list, claim: dict, title_only: bool = False) -> dict:
    """The result of directness.combine with the corrected answers, sorted again by the rules. A row the models no longer
    answer as they did when it was written still counts, and gets their present answer as models_now."""
    if not rows:
        return result
    out, used = {**result, "marks": dict(result["marks"])}, []
    for row in rows:
        q, now = row["question"], said(result, row["question"])
        used.append({**row, **({"models_now": now} if now != "; ".join(_split(row["models_said"])) else {})})
        if q in YES_NO:
            out[q] = row["correct"]
            continue
        marks = {c: _mark(claim, q, c) for c in _split(row["correct"])}
        mark = directness.best(marks.values())
        out["marks"][q] = {"mark": mark, "what": [] if mark == UNCLEAR else sorted(c for c, m in marks.items() if m == mark)}
    out["tier"] = directness.tier({e: m["mark"] for e, m in out["marks"].items()}, out["exposed"], out["own_data"],
                                  out["differ"], title_only)
    return {**out, "corrected": used}


def current(step: dict, rows: list) -> bool:
    """Whether a stored screening step already rests on these corrections."""
    return [{k: v for k, v in r.items() if k != "models_now"} for r in step.get("corrected", [])] == rows
