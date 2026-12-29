"""What extraction from full texts needs apart from the model calls: the settings, the messages, comparing the checkers'
answers with the rows, putting in errors, and pairing two extractions. Calls no model.

How it works: pipeline/04_extract/methods.md. The calls: full_text_calls.py. Prompts: prompts/04_extract/full_text/."""

import random
import re
import subprocess
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import yaml

from pipeline.lib import describe
from pipeline.lib import extraction as x

ROOT = Path(__file__).resolve().parents[2]
EXTRA_FIELDS = ["measured_only", "n_left", "statin_adherence"]  # as in prompts/04_extract/full_text/reader.md
SOURCES = ["text", "table", "figure", "supplement"]
COLUMNS = [*x.COLUMNS, "source", "location"]
# Rows in words: the checkers are shown these and asked whether the paper supports them. All others are looked up.
IN_WORDS = {"population", "blinding", "primary_outcome", "registration", "data_collection_period", "statin", "co_intervention",
            "training", "measurement", "measured_only", "statin_adherence", "other"}
SAY_ABOUT = {"n", "n_left", "dose"}  # the question always says which stage, reason or drug is meant, if the row does
NO_VALUE = ("no_number", "not_in_text", "")
MIN_PAGE_TEXT = 500  # characters per page; with less, a PDF is taken for a scan
MAX_SHARED_WORDS = 12  # a published field with this many words in a row from the paper is a quote


# ---------------------------------------------------------------- settings and prompts

def merge(a: dict, b: dict) -> dict:
    return {**a, **{k: merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v for k, v in b.items()}}


def settings(path: Path | None = None) -> dict:
    """`full_text` in config/default.yaml, with what the given file changes."""
    base = yaml.safe_load((ROOT / "config" / "default.yaml").read_text(encoding="utf-8"))["full_text"]
    return merge(base, yaml.safe_load(Path(path).read_text(encoding="utf-8"))["full_text"]) if path else base


def in_scope(claim: dict) -> str:
    """The outcomes that count, without the marks."""
    return "\n".join(f"- **{name}:** {c['means']}" + (f" (measured in: {', '.join(c['tissues'])})" if c.get("tissues") else "")
                     for name, c in claim["outcome"]["categories"].items() if c["mark"] in ("target", "accepted"))


def prompt(path: str, ex: dict) -> str:
    text = re.sub(r"\A<!--.*?-->\s*", "", (ROOT / path).read_text(encoding="utf-8"), flags=re.S)
    return (text.replace("{in_scope}", in_scope(describe.load_claim()))
            .replace("{also_take}", "\n".join(f"- {line}" for line in ex["also_take"])).strip())


def fields(defs: dict) -> list[str]:
    return [*defs["fields"], *EXTRA_FIELDS, *defs["tags"]]


# ---------------------------------------------------------------- answer formats

def _obj(props: dict) -> dict:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def _list(item: dict) -> dict:
    return {"type": "array", "items": item}


def _one_of(values) -> dict:
    return {"type": "string", "enum": list(values)}


TEXT = {"type": "string"}


def row_schema(defs: dict) -> dict:
    return _obj({**{c: TEXT for c in COLUMNS}, "field": _one_of(fields(defs)), "spread_type": _one_of(x.SPREAD_TYPES),
                 "origin": _one_of(["own", "cited"]), "source": _one_of(SOURCES)})


def rows_schema(defs: dict) -> dict:
    return _obj({"rows": _list(row_schema(defs))})


LOOK_UP_SCHEMA = _obj({
    "values": _list(_obj({"number": TEXT, "answer": _one_of(["found", "not_in_paper", "unclear"]), "value": TEXT, "unit": TEXT,
                          "spread": TEXT, "spread_type": _one_of(x.SPREAD_TYPES), "n": TEXT, "location": TEXT, "note": TEXT})),
    "statements": _list(_obj({"number": TEXT, "answer": _one_of(["supported", "contradicted", "not_in_paper"]), "location": TEXT,
                              "note": TEXT}))})
RULINGS = ["keep", "change", "remove", "cannot_tell"]


def second_look_schema(defs: dict) -> dict:
    return _obj({"rulings": _list(_obj({"number": TEXT, "ruling": _one_of(RULINGS), "reason": TEXT, "location": TEXT,
                                        "row": _list(row_schema(defs))}))})


# ---------------------------------------------------------------- messages

def reader_message(defs: dict, abstract_read: bool = True) -> str:
    return (f"The definitions of the format:\n\n{defs['text']}\n\n"
            "For this task:\n"
            "- The source is the attached paper, and nothing else.\n"
            "- `id`, `reference` and `by` are filled in by code, and `outcome_shared` in a later step. Leave them out.\n"
            "- Use `not_in_text` only for a design tag the paper doesn't settle, and `no_number` for a result given only in words.\n"
            "- Leave a column that doesn't apply as an empty string; for `spread_type`, use `none`.\n"
            + ("" if abstract_read else NO_ABSTRACT) + "- Return only the rows.")


NO_ABSTRACT = ("- This paper's abstract has not been read separately. Where the instructions say to make no rows from the abstract, "
               "make rows for what only the abstract gives, with `Abstract` as the `location`.\n")


def _what(r: dict) -> str:
    """What a row is about, without its value."""
    parts = [f"group: {r['arm']}" if r["arm"] else "", f"outcome: {r['outcome']}" if r["outcome"] else "",
             f"time: {r['time']}" if r["time"] else "", f"kind of value: {r['field']}", f"unit: {r['unit']}" if r["unit"] else ""]
    return "; ".join(p for p in parts if p)


def looked_up(r: dict, tags: dict) -> bool:
    return r["field"] not in IN_WORDS and r["field"] not in tags and r["value"] not in NO_VALUE and bool(x.numbers(x.clean(r["value"])))


def _statement(r: dict, tags: dict) -> str:
    about = _what({**r, "unit": ""})
    if r["field"] in tags:
        return f"{about}; the tag is: {r['value']} (allowed: {', '.join(tags[r['field']])}, not_in_text)"
    if r["field"] == "measured_only":
        return f"this was measured in the study: {r['outcome']}"
    says = f"{r['value']} {r['unit']}".strip() if r["value"] not in NO_VALUE else "reported without a number"
    says += f", spread {r['spread']} ({r['spread_type']})" if r["spread"] else ""
    says += f", n = {r['n']}" if r["n"] else ""
    return f"{about}; the paper says: {says}" + (f" ({r['note']})" if r["note"] else "")


def _about(r: dict) -> str:
    """Which drug, reason or stage a row is about, from its note. Left out if it could give the value away."""
    return "" if re.search(r"\d", r["note"]) else r["note"].strip()


def questions(rows: list[dict], tags: dict) -> dict:
    """Number -> what to ask and the rows it is about. A value is asked for without being shown. Rows that ask the same are told apart
    by their notes; if that is not enough, they are shown as statements, since no answer could be held against them. Rows with a
    `conflict` share a question: the paper gives two values, and either answer fits."""
    same, out, shown = defaultdict(list), {}, []
    for r in rows:
        if looked_up(r, tags):
            same[_what(r), bool(r["conflict"])].append(r)

    def ask(text, about):
        out[f"v{len(out) + 1}"] = {"kind": "value", "text": text, "rows": about}

    for (what, conflict), group in same.items():
        if conflict or (len(group) == 1 and group[0]["field"] not in SAY_ABOUT):
            ask(what, group)
            continue
        notes = Counter(_about(r).lower() for r in group)
        for r in group:
            if len(group) == 1 or (_about(r) and notes[_about(r).lower()] == 1):
                ask(what + (f"; about: {_about(r)}" if _about(r) else ""), [r])
            else:
                shown.append(r["id"])
    for i, r in enumerate([r for r in rows if not looked_up(r, tags) or r["id"] in shown], 1):
        out[f"s{i}"] = {"kind": "statement", "text": _statement(r, tags), "rows": [r]}
    return out


def _groups(rows: list[dict]) -> str:
    on = {r["arm"]: r["value"] for r in rows if r["field"] == "statin" and r["arm"]}
    return "\n".join(f"- {arm} (statin: {drug})" for arm, drug in on.items()) or "- (none named)"


def look_up_message(defs: dict, rows: list[dict], qs: dict) -> str:
    part = lambda kind: "\n".join(f"{n}. {q['text']}" for n, q in qs.items() if q["kind"] == kind) or "(none)"  # noqa: E731
    return (f"The definitions of the terms:\n\n{defs['text']}\n\nThe groups:\n{_groups(rows)}\n\n"
            f"Values to look up. Put the number of the entry, such as v1, in `number`:\n{part('value')}\n\n"
            f"Statements to check, in the same way:\n{part('statement')}")


def _show(r: dict) -> str:
    return "; ".join(f"{c}: {r[c]}" for c in COLUMNS if c != "quote" and r.get(c) and not (c == "spread_type" and r[c] == "none"))


def second_look_message(defs: dict, ex: dict, disputes: list[dict], abstract_read: bool = True) -> str:
    out = ["\n".join([f"{d['number']}. The extracted row: {_show(d['row'])}", *(f"   Another answer: {a}" for a in d["others"])])
           for d in disputes]
    return (f"The definitions of the format:\n\n{defs['text']}\n\nThe instructions for the extraction:\n\n"
            f"{prompt(ex['prompt'], ex)}\n{'' if abstract_read else NO_ABSTRACT}\n---\n\nThe places to settle. Give one ruling for each, "
            "with its number. Put the whole row in `row` for `change`, and leave `row` empty otherwise:\n\n" + "\n\n".join(out))


# ---------------------------------------------------------------- comparing answers

def signed(value: str) -> tuple[str, tuple[float, ...]]:
    """The sign or < or > a value starts with, and its numbers."""
    v = re.sub(r"^\s*[pP]\s*(?=[<>=])", "", x.clean(value))
    v = re.sub(r"^\s*(?:[~≈]|(?:about|around|roughly|circa|ca\.?|approx\.?|approximately)\s)\s*", "", v, flags=re.I)
    m = re.match(r"\s*([<>]=?|-)", v)
    return (m.group(1) if m else ""), tuple(n for _, n in x.numbers(v))


def _close(a: tuple, b: tuple, tolerance: float) -> bool:
    return len(a) == len(b) and all(abs(i - j) <= tolerance * max(abs(i), abs(j)) + 1e-9 for i, j in zip(a, b))


def compare(row: dict, ans: dict, tolerance: float) -> tuple[str, str]:
    """A checker's answer against a row: ('same' | 'other' | 'unclear', what differs). Units are not compared, since the
    same unit is written in many ways."""
    if ans["answer"] == "not_in_paper":
        return "other", "not in the paper"
    if ans["answer"] == "unclear" or not x.numbers(x.clean(ans["value"])):
        return "unclear", ""
    tol = tolerance if row["source"] == "figure" else 0
    (sign_a, nums_a), (sign_b, nums_b) = signed(row["value"]), signed(ans["value"])
    if not _close(nums_a, nums_b, tol):
        return "other", "value"
    if sign_a != sign_b:
        return "other", "sign"
    if row["source"] == "figure":
        return "same", ""
    sa, sb = signed(row["spread"])[1], signed(ans["spread"])[1]
    if sa != sb:
        return "other", "spread"
    if sa and row["spread_type"] != ans["spread_type"]:
        return "other", "spread type"
    na, nb = signed(row["n"])[1], signed(ans["n"])[1]
    return ("other", "n") if na and nb and na != nb else ("same", "")


def tally(qs: dict, answers: list[dict], tolerance: float) -> dict:
    """Row id -> how the checks answered it. `answers` has one parsed answer per check, None if it gave none."""
    out = {}
    for number, q in qs.items():
        for r in q["rows"]:
            t = {"same": 0, "other": 0, "unclear": 0, "no_answer": 0, "differs_in": Counter(), "others": [], "each": []}
            for i, a in enumerate(answers, 1):
                part = (a or {}).get("values" if q["kind"] == "value" else "statements", [])
                ans = next((p for p in part if p["number"].strip().rstrip(".") == number), None)
                if ans is None:
                    t["no_answer"] += 1
                    t["each"].append({"reading": i, "asked_as": q["kind"], "result": "no_answer"})
                    continue
                if q["kind"] == "statement":
                    result, why = ("same", "") if ans["answer"] == "supported" else ("other", ans["answer"].replace("_", " "))
                    said = f"{ans['answer'].replace('_', ' ')}. {ans['note']}".strip()
                else:
                    result, why = compare(r, ans, tolerance)
                    if result == "other" and any(compare(s, ans, tolerance)[0] == "same" for s in q["rows"] if s is not r):
                        result = "unclear"  # it gave the other of two values the paper has
                    said = ("not in the paper" if ans["answer"] == "not_in_paper" else
                            f"{ans['value']} {ans['unit']}".strip() + (f", spread {ans['spread']} ({ans['spread_type']})" if ans["spread"] else "")
                            + (f", n = {ans['n']}" if ans["n"] else ""))
                    said += f". {ans['note']}" if ans["note"] else ""
                t[result] += 1
                t["each"].append({**ans, "reading": i, "asked_as": q["kind"], "result": result, "differs_in": why if result == "other" else ""})
                if result == "other":
                    t["differs_in"][why] += 1
                    said += f" [{ans['location']}]" if ans["location"] else ""
                    if said not in t["others"]:
                        t["others"].append(said)
            out[r["id"]] = t
    return out


def place(r: dict) -> str:
    """The table or figure a row is from, or its source."""
    m = re.search(r"\b(table|fig(?:ure)?)\.?\s*(\d+)", r.get("location", ""), re.I)
    return f"{'table' if m.group(1).lower() == 'table' else 'figure'} {m.group(2)}" if m else r.get("source", "")


# ---------------------------------------------------------------- planted errors

def plant(rows: list[dict], tags: dict, number: int, seed: str) -> tuple[list[dict], list[dict]]:
    """A copy of the rows with errors put in, and what they are. The kinds take turns; a row gets one error at most."""
    rng, rows = random.Random(seed), [dict(r) for r in rows]
    used, planted = set(), []

    def pair(differ: str):
        same = ["arm", "outcome", "time", "field", "unit"]
        same.remove(differ)
        groups = defaultdict(list)
        for r in free():
            if looked_up(r, tags):
                groups[tuple(r[c] for c in same)].append(r)
        pairs = [(a, b) for g in groups.values() for a in g for b in g
                 if a["id"] < b["id"] and a[differ] != b[differ] and signed(a["value"]) != signed(b["value"])]
        return rng.choice(pairs) if pairs else None

    def free():
        return [r for r in rows if r["id"] not in used]

    def swap(differ):
        two = pair(differ)
        if not two:
            return None
        a, b = two
        for c in ("value", "spread", "spread_type", "n"):
            a[c], b[c] = b[c], a[c]
        return [a, b]

    def pick(test, change):
        fit = [r for r in free() if test(r)]
        if not fit:
            return None
        r = rng.choice(fit)
        change(r)
        return [r]

    def wrong_number(r):
        digits = [m.start() for m in re.finditer(r"[1-9]", r["value"])]
        i = rng.choice(digits)
        r["value"] = r["value"][:i] + rng.choice([d for d in "123456789" if d != r["value"][i]]) + r["value"][i + 1:]

    kinds = {
        "wrong number": lambda: pick(lambda r: looked_up(r, tags) and r["source"] != "figure" and re.fullmatch(r"[-<>=\s]*\d[\d.,]*", r["value"]) and re.search(r"[1-9]", r["value"]), wrong_number),
        "groups swapped": lambda: swap("arm"),
        "times swapped": lambda: swap("time"),
        "wrong kind of spread": lambda: pick(lambda r: looked_up(r, tags) and r["source"] != "figure" and r["spread_type"] in ("SD", "SE"),
                                             lambda r: r.update(spread_type="SE" if r["spread_type"] == "SD" else "SD")),
        "wrong sign": lambda: pick(lambda r: looked_up(r, tags) and (r["time"] == "change" or r["field"].startswith(("difference", "change")))
                                   and not r["field"].startswith("p_") and r["value"][:1] not in "<>",
                                   lambda r: r.update(value=x.clean(r["value"])[1:] if x.clean(r["value"]).startswith("-") else "-" + r["value"])),
        "wrong tag": lambda: pick(lambda r: r["field"] in tags and r["value"] in tags[r["field"]],
                                  lambda r: r.update(value=rng.choice([v for v in tags[r["field"]] if v != r["value"]]))),
    }
    misses = 0
    names = list(kinds)
    i = 0
    while len(planted) < number and misses < len(names):
        kind = names[i % len(names)]
        i += 1
        before = {r["id"]: dict(r) for r in rows}
        hit = kinds[kind]()
        if not hit:
            misses += 1
            continue
        misses = 0
        used |= {r["id"] for r in hit}
        planted.append({"kind": kind, "rows": [r["id"] for r in hit], "was": [before[r["id"]] for r in hit], "now": [dict(r) for r in hit]})
    return rows, planted


def caught(planted: dict, tallies: dict, object_at: int) -> bool:
    return any(tallies[i]["other"] >= object_at for i in planted["rows"])


def corrected(planted: dict, after: dict) -> bool:
    """Whether every row the error is in says what it said before the error. `after` is row id -> row, after the second look."""
    def says(r):
        return signed(r["value"]), signed(r["spread"])[1], r["spread_type"], "" if x.numbers(r["value"]) else r["value"].strip().lower()
    return all(r["id"] in after and says(after[r["id"]]) == says(r) for r in planted["was"])


# ---------------------------------------------------------------- pairing two extractions

def _words(s: str) -> set:
    return set(re.findall(r"[a-z0-9]+", x.clean(s).lower()))


def pair_up(a: list[dict], b: list[dict], tags: dict) -> list[dict]:
    """The places where two extractions of a paper differ. Rows with numbers are paired by the numbers, first from the same place
    and then from any; groups are matched by how often they go together, since the names differ. Tags are compared on
    their values for matched groups. Other rows in words are not compared here."""
    va, vb = ([r for r in rows if looked_up(r, tags)] for rows in (a, b))
    arms: Counter = Counter()

    def score(r, s):
        return (3 * (r["field"] == s["field"]) + 2 * (r["time"] == s["time"]) + len(_words(r["outcome"]) & _words(s["outcome"]))
                + 2 * (arms_ab.get(r["arm"]) == s["arm"]) + (r["arm"] == s["arm"]))

    def match(same_place: bool, left, right):
        cand = sorted(((score(r, s), i, j) for i, r in enumerate(va) if i in left for j, s in enumerate(vb) if j in right
                       if signed(r["value"])[1] == signed(s["value"])[1] and (not same_place or place(r) == place(s))), reverse=True)
        got = []
        for _, i, j in cand:
            if i in left and j in right:
                left.discard(i)
                right.discard(j)
                got.append((i, j))
        return got

    arms_ab: dict = {}
    for _ in range(2):  # the first round finds which groups go together, the second uses it
        left, right = set(range(len(va))), set(range(len(vb)))
        pairs = match(True, left, right) + match(False, left, right)
        arms = Counter((va[i]["arm"], vb[j]["arm"]) for i, j in pairs)
        arms_ab, taken = {}, set()
        for (r, s), _n in arms.most_common():
            if r not in arms_ab and s not in taken:
                arms_ab[r] = s
                taken.add(s)
    out = []
    for i, j in pairs:
        r, s = va[i], vb[j]
        differs = [c for c in ("field", "time") if r[c] != s[c]]
        differs += ["sign"] if signed(r["value"])[0] != signed(s["value"])[0] else []
        differs += ["arm"] if arms_ab.get(r["arm"]) != s["arm"] else []
        differs += ["spread"] if signed(r["spread"])[1] != signed(s["spread"])[1] else (
            ["spread_type"] if signed(r["spread"])[1] and r["spread_type"] != s["spread_type"] else [])
        if differs:
            out.append({"differs_in": ", ".join(differs), "a": r, "b": s})
    out += [{"differs_in": "only one has it", "a": va[i], "b": None} for i in sorted(left)]
    out += [{"differs_in": "only one has it", "a": None, "b": vb[j]} for j in sorted(right)]
    tb = {(s["arm"], s["field"]): s for s in b if s["field"] in tags}
    met = set()
    for r in (r for r in a if r["field"] in tags):
        key = (arms_ab.get(r["arm"], r["arm"]), r["field"])
        s = tb.get(key)
        met.add(key)
        if s is None or s["value"] != r["value"]:
            out.append({"differs_in": "design tag", "a": r, "b": s})
    return out + [{"differs_in": "design tag", "a": None, "b": s} for k, s in tb.items() if k not in met]


# ---------------------------------------------------------------- the paper's text

def pdf_text(path: Path) -> str:
    """The text of a PDF by pdftotext (poppler), for looking quotes up. Words split over two lines are joined."""
    text = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True, check=True).stdout
    return re.sub(r"(\w)-\n(\w)", r"\1\2", text)


def pages(path: Path) -> int:
    out = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True, check=True).stdout
    return int(re.search(r"^Pages:\s+(\d+)", out, re.M).group(1))


def no_text(text: str, n_pages: int) -> bool:
    """Whether the PDF has too little text to be anything but a scan. Code could then neither find quotes nor keep them out."""
    return len(text.strip()) < MIN_PAGE_TEXT * n_pages


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9<>=.%]+", " ", x.clean(s).lower())).strip()


def quote_status(row: dict, text: str) -> str:
    if row["source"] == "figure":
        return "figure, not checked"
    if not row["quote"].strip():
        return "no quote"
    if _flat(row["quote"]) in _flat(text):
        return "quote found"
    return "table, not found" if row["source"] == "table" else "quote not found"


@lru_cache(maxsize=64)
def _flat_paper(text: str) -> str:
    return f" {_flat(text)} "


def _copied(s: str, paper: str) -> bool:
    w = _flat(s).split()
    return any(f" {' '.join(w[i:i + MAX_SHARED_WORDS])} " in paper for i in range(len(w) - MAX_SHARED_WORDS + 1))


def without_quotes(row, text: str):
    """What can be published of a row or an answer: no field for quotes, and none with a long stretch of the paper's words."""
    paper = _flat_paper(text)

    def strip(v):
        if isinstance(v, dict):
            return {k: strip(w) for k, w in v.items() if not k.endswith("quote")}
        if isinstance(v, list):
            return [strip(w) for w in v]
        return "[removed: words from the paper]" if _copied(str(v), paper) else v

    return strip(row)
