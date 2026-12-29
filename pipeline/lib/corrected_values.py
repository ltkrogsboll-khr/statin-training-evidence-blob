"""Corrections of extracted values: rows in data/04_extract/corrections.csv that change, remove or add a row. What the
models extracted is never changed; the corrections are put in when the values are read. The format is in
pipeline/04_extract/corrections.md. Calls no model."""

import csv
import datetime as dt
from pathlib import Path

from pipeline.lib import extraction, short
from pipeline.lib.directness import UNCLEAR

VALUES = ["id", "reference", "arm", "outcome", "outcome_shared", "time", "field", "value", "unit", "spread", "spread_type", "n",
          "origin", "source", "location", "conflict", "note", "by"]
COLUMNS = [*VALUES, "replaces", "reason", "date"]  # by is who corrected it
SAME = ("reference", "arm", "outcome", "field")  # what a row is about; to change one of these, remove the row and add another


def is_short(row_id: str) -> bool:
    """Whether an id belongs to the short extraction. Its ids have -s- after the reference."""
    return "-s-" in row_id


def kind(row: dict) -> str:
    return "added" if not row["replaces"] else "removed" if not row["value"] else "changed"


def _allowed(claim: dict) -> tuple[set, dict]:
    """The names of fields, and the values each tag can have in either extraction."""
    defs, name = extraction.definitions(), claim["exposure"]["name"]
    tags = {t: set(v) | {"not_in_text"} for t, v in defs["tags"].items()}
    tags["tag_design"] |= set(short.DESIGNS)
    tags[f"tag_{name}_assignment"] |= set(short.ASSIGNMENTS)
    tags |= {f"tag_{e}": {*claim[e]["categories"], UNCLEAR} for e in ("population", "condition", "comparison", "outcome")}
    return {*defs["fields"], *tags, "tissue"}, tags


def problem(row: dict, refs: dict, fields: set, tags: dict) -> str:
    """What is wrong with a row, or an empty string."""
    if set(row) != set(COLUMNS) or None in row.values():
        return "the columns must be " + ", ".join(COLUMNS)
    empty = [c for c in ("id", "reference", "arm", "field", "origin", "source", "by", "reason", "date") if not row[c].strip()]
    if empty:
        return f"{', '.join(empty)} must be filled in"
    if row["reference"] not in refs:
        return f"no such reference: {row['reference']}"
    if not row["id"].startswith(row["reference"] + "-"):
        return "the id must start with the reference"
    if not row["value"] and not row["replaces"]:
        return "give a value, or in replaces the value to remove"
    try:
        if dt.date.fromisoformat(row["date"]).isoformat() != row["date"]:
            raise ValueError
    except ValueError:
        return "the date must look like 2026-12-27"
    if row["field"] not in fields:
        return f"no such field: {row['field']}"
    if row["value"] and row["value"] not in tags.get(row["field"], {row["value"]}):
        return f"{row['value']!r} is not a value of {row['field']}"
    if row["origin"] not in ("own", "cited") or row["spread_type"] not in extraction.SPREAD_TYPES:
        return "origin or spread_type has a value that isn't allowed"
    if row["value"] and row["value"] != "not_in_text":
        if not row["location"].strip():
            return "location must say where in the paper it is found"
        ref = refs[row["reference"]]
        text = ref["title"] + " " + (ref["abstract"]["text"] if isinstance(ref.get("abstract"), dict) else "")
        if row["source"] == "abstract" and extraction.clean(row["location"]).lower() not in extraction.clean(text).lower():
            return "location must be words copied from the title or abstract"
    return ""


def load(path: Path, refs: dict, claim: dict) -> list[dict]:
    """The corrections. Stops at a row that can't be used."""
    if not path.exists():
        return []
    fields, tags = _allowed(claim)
    with path.open(newline="", encoding="utf-8") as f:
        rows, seen = list(csv.DictReader(f)), set()
    for n, row in enumerate(rows, 2):
        bad = problem(row, refs, fields, tags) or ("this id is already corrected; change that row instead" if row["id"] in seen else "")
        if bad:
            raise SystemExit(f"{path.name}, line {n}: {bad}")
        seen.add(row["id"])
    return rows


def apply(rows: list[dict], corrections: list[dict]) -> tuple[list[dict], list[dict], list[str]]:
    """The rows with the corrections put in, the corrections that were used, and what needs another look. A changed or added
    row gets `corrected`, the correction it comes from; a changed one keeps the model in `by`. A correction is left out if
    the model's row is no longer the one it was made for, since a new run can give the id to another row."""
    out, used, notes = {r["id"]: r for r in rows}, [], []
    if len(out) != len(rows):
        raise SystemExit("two extracted rows have the same id")
    for c in corrections:
        old, what = out.get(c["id"]), kind(c)
        if what == "added":
            if old:
                notes.append(f"{c['id']}: not added, since an extracted row now has this id. Give the correction another id")
                continue
            if any(all(r[k] == c[k] for k in (*SAME, "time", "value")) for r in rows if r["reference"] == c["reference"]):
                notes.append(f"{c['id']}: not added, since the extraction now has the same value. Remove the correction")
                continue
            out[c["id"]] = {**{k: c[k] for k in VALUES}, "corrected": c}
        elif not old or old["value"] != c["replaces"] or any(old[k] != c[k] for k in SAME):
            notes.append(f"{c['id']}: not used, since the extracted row is no longer the one that was corrected. Look at it again")
            continue
        elif what == "removed":
            del out[c["id"]]
        else:
            out[c["id"]] = {**old, **{k: c[k] for k in VALUES if k != "by"}, "corrected": {**c, "was": old}}
        used.append(c)
    return list(out.values()), used, notes
