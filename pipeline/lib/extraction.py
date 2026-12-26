"""What the extraction scripts share: the definitions, read from the stage's README so that the text the models see is
never a copy, the answer format, and finding a value's place in the text. Calls no model."""

import re
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "pipeline" / "06_extract" / "README.md"
CLAIM_CONFIG = ROOT / "config" / "default.yaml"  # holds the tags only this claim needs
SPREAD_TYPES = ["none", "SD", "SE", "CI95", "IQR", "range", "not stated"]
# The work can be split in two steps that both see the whole text. These are the parts of the field table each step
# fills in; design tags belong to the first.
STEPS = {"study": ["The study", "Statin", "Training", "Numbers of people", "Anything else"],
         "results": ["An outcome or characteristic in one group", "Two groups compared", "p-values", "Anything else"]}
COLUMNS = ["quote", "arm", "outcome", "time", "field", "value", "unit", "spread", "spread_type", "n", "origin",
           "conflict", "note"]


def selection() -> list[dict]:
    """The setting that says which references to extract from."""
    return yaml.safe_load(CLAIM_CONFIG.read_text(encoding="utf-8"))["extraction"]["select"]


def selected(ref: dict, select: list[dict]) -> bool:
    """Whether a reference is to be extracted from: it fits one line of the setting, with a tier from the list and, for
    each element the line names, one of the categories given. Eligibility can still take it out."""
    steps = ref.get("steps", {})
    s = steps.get("screening", {})
    if steps.get("eligibility", {}).get("outcome") in ("out_of_scope", "review"):
        return False
    return any(s.get("outcome") in line["tiers"] and all(set(s.get("marks", {}).get(e, {}).get("what", [])) & set(wanted)
                                                         for e, wanted in line.items() if e != "tiers")
               for line in select)


def _section(text: str, heading: str) -> str:
    m = re.search(r"^## " + re.escape(heading) + r"$(.*?)(?=^## )", text, flags=re.S | re.M)
    if not m:
        raise ValueError(f"section not found in {README}: {heading!r}")
    return f"## {heading}\n{m.group(1).strip()}"


def definitions() -> dict:
    """The definitions sent to the models, the names allowed in `field`, and the values allowed for each tag."""
    text = README.read_text(encoding="utf-8")
    values, names, tags = (_section(text, h) for h in
                           ("One row per value: `values.csv`", "Names for `field`", "Design tags"))
    cells = lambda s: [[c.strip() for c in line.strip("|").split("|")]  # noqa: E731
                       for line in s.splitlines() if line.startswith("|")][2:]
    about = {row[0]: [f for f in re.findall(r"`(\w+)`", re.sub(r"\([^)]*\)", "", row[1]))
                      if f not in ("note", "time", "change")] for row in cells(names)}
    fields = [f for part in about.values() for f in part]
    steps = {step: [f for part in parts for f in about[part]] for step, parts in STEPS.items()}
    tag_values = {row[0].strip("`"): [v.strip() for v in re.sub(r"\([^)]*\)", "", row[1]).split(",")]
                  for row in cells(tags)}
    own = yaml.safe_load(CLAIM_CONFIG.read_text(encoding="utf-8"))["quality_guide"]
    own, meaning = own["tags"], own["tag_meaning"]
    tag_values.update(own)
    tags = tags[:tags.index("Tags only this claim needs")].strip()
    tags += "\n" + "\n".join(f"| `{k}` | {', '.join(v)} |" for k, v in own.items())
    tags += "\n\n" + "\n".join(f"- `{k}`: {v.strip()}" for k, v in meaning.items())
    return {"text": "\n\n".join([values, names, tags]), "fields": fields, "steps": steps, "tags": tag_values}


def allowed(defs: dict, step: str = "whole") -> list[str]:
    """The names allowed in `field`: all of them, or those of one step."""
    if step == "whole":
        return defs["fields"] + list(defs["tags"])
    return defs["steps"][step] + (list(defs["tags"]) if step == "study" else [])


def schema(defs: dict, step: str = "whole") -> dict:
    props = {c: {"type": "string"} for c in COLUMNS}
    props["field"] = {"type": "string", "enum": allowed(defs, step)}
    props["spread_type"] = {"type": "string", "enum": SPREAD_TYPES}
    props["origin"] = {"type": "string", "enum": ["own", "cited"]}
    return {"type": "object", "required": ["rows"], "additionalProperties": False,
            "properties": {"rows": {"type": "array", "items": {
                "type": "object", "properties": props, "required": COLUMNS, "additionalProperties": False}}}}


def step_rules(defs: dict, step: str, groups: str) -> str:
    if step == "whole":
        return ""
    names = ", ".join(f"`{f}`" for f in allowed(defs, step))
    if step == "study":
        return ("- This is the first of two steps. Write only the rows about the study itself: who took part, what was done, "
                "how many people there were, and the design tags. Leave the results, and characteristics such as age and "
                f"sex, to the second step. The names allowed in `field` here are {names}.\n")
    return ("- This is the second of two steps. The first step has recorded who took part, what was done and the design "
            "tags; do not write rows for those. Write the rows for the results, and for characteristics such as age and "
            f"sex. The names allowed in `field` here are {names}.\n"
            "- These groups were found in the first step. Use these names in `arm`, also in comparisons. If the text gives a "
            f"result for a group that is not listed, such as a subgroup, name it as the paper does.\n{groups}\n")


def user_message(defs: dict, rec: dict, step: str = "whole", groups: str = "") -> str:
    return (f"The definitions of the format:\n\n{defs['text']}\n\n"
            "For this task:\n"
            "- The source is the title and abstract below, and nothing else. Do not use what you may know about the study.\n"
            "- `id`, `reference`, `source`, `location` and `by` are filled in by code, and `outcome_shared` in a later step. "
            "Leave them out.\n"
            "- Add `quote`: the words the row rests on, copied exactly from the title or abstract. For a number, copy "
            "enough words around it that the quote contains the number and occurs only once.\n"
            "- Write a row only for what the text says. Use `not_in_text` only for a design tag the text doesn't settle.\n"
            "- Leave a column that doesn't apply as an empty string; for `spread_type`, use `none`.\n"
            f"{step_rules(defs, step, groups)}\n"
            f"Title: {rec['title'].strip()}\nAbstract:\n{rec['abstract'].strip()}")


def blank_message(defs: dict, step: str = "whole") -> str:
    """What the extractor will receive, without a paper in it."""
    return user_message(defs, {"title": "[the title]", "abstract": "[the abstract]"}, step, "[the groups]")


# ---------------------------------------------------------------- finding a value in the text

UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
WORDS = {**UNITS, **TENS, **{f"{t}-{u}": TENS[t] + UNITS[u] for t in TENS for u in list(UNITS)[1:10]}}
NUMBER = re.compile(r"(?<![A-Za-z\d.,])(?:\d{1,3}(?:,\d{3})+|\d{1,3} 000|\d+)?(?:\.\d+)?(?![\d])|\b(?:"
                    + "|".join(sorted(WORDS, key=len, reverse=True)) + r")\b", re.I)


@lru_cache(maxsize=None)
def clean(s: str) -> str:
    """One spelling of spaces, dashes and quotation marks, and no LaTeX, so that a faithful quote is recognised."""
    s = re.sub(r"\$\{.*?\}\$", "", s)
    for a, b in {"\u2212": "-", "\u2013": "-", "\u2014": "-", "\u2010": "-", "\u2011": "-", "\u2019": "'", "\u2018": "'",
                 "\u201c": '"', "\u201d": '"', "\u00b7": ".", "\u2265": ">=", "\u2264": "<="}.items():
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=None)
def numbers(s: str) -> list[tuple[int, float]]:
    """(place, number) for every number in a cleaned text, without signs."""
    out = []
    for m in NUMBER.finditer(s):
        t = m.group().lower()
        if t:
            out.append((m.start(), float(WORDS[t]) if t in WORDS else float(re.sub("[, ]", "", t))))
    return out


def locate(text: str, quote: str, value: str) -> tuple[str, list[int]]:
    """Where the first number of a value sits in the text (both cleaned here). Returns a status and the possible places:
    'placed' (one place), 'ambiguous' (several), 'not_in_quote', 'no_number' (the value has none), 'bad_quote'."""
    low, q = clean(text).lower(), clean(quote).lower()
    starts = [m.start() for m in re.finditer(re.escape(q), low)] if q else []
    if not starts:
        return "bad_quote", []
    wanted = numbers(clean(value))
    if not wanted:
        return "no_number", []
    hits = sorted({p for p, x in numbers(low) if x == wanted[0][1] and any(s <= p < s + len(q) for s in starts)})
    return ("placed" if len(hits) == 1 else "ambiguous" if hits else "not_in_quote"), hits
