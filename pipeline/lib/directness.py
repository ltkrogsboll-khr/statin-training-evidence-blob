"""The rules in RULES.md: from the screeners' descriptions to where a study belongs. Calls no model and knows nothing
about the claim, which is in config/claim.yaml. The numbers in the comments are the rules."""

from collections import Counter

ELEMENTS = ("population", "condition", "comparison", "outcome")
MARKS = ("target", "partly", "accepted", "off")  # from the highest to the lowest
TIERS = ("direct", "provisionally_direct", "indirect", "separate", "no_own_data", "unresolved", "out_of_scope")
UNCLEAR = "unclear"


def out_of_scope(marks: dict) -> list:
    return [e for e in ELEMENTS if marks[e] == "off"]


def tier(marks: dict, exposed: str = "yes", own_data: str = "yes", differ: str = "no", title_only: bool = False) -> str:
    """Where a study belongs. marks has one mark (or unclear) per element; differ is whether the groups differ in more
    than the exposure. These three are yes, no or unclear."""
    if exposed == "no":  # 1
        return "out_of_scope"
    if own_data == "no":  # 7
        return "no_own_data"
    off = out_of_scope(marks)
    if title_only:
        return "out_of_scope" if "population" in off else "unresolved"
    rest_is_target = all(marks[e] == "target" for e in ELEMENTS if e != "outcome")
    if off and not (off == ["outcome"] and rest_is_target and differ != "yes"):  # 2
        return "out_of_scope"
    if differ == "yes":  # 4
        return "separate"
    if any(m in ("partly", "accepted") for m in marks.values()):  # 3
        return "indirect"
    return "direct" if all(m == "target" for m in marks.values()) else "provisionally_direct"  # 2, 3, 5


# ------------------------------------------------------------------ one answer
def mark_of(claim: dict, element: str, category: str, tissue: str = "") -> str:
    """The mark the settings give a category. An outcome can be on the list in some tissues only."""
    if category == UNCLEAR:
        return UNCLEAR
    c = claim[element]["categories"][category]
    if tissue and "tissues" in c and tissue not in c["tissues"]:
        return UNCLEAR if tissue == UNCLEAR else "off"
    return c["mark"]


def best(marks) -> str:
    """The highest mark; unclear only beats out of scope. Unclear if there are none."""
    marks = set(marks)
    for m in (*MARKS[:-1], UNCLEAR, "off"):
        if m in marks:
            return m
    return UNCLEAR


def reading(answer: dict, claim: dict) -> dict:
    """One model answer as marks: for the comparison closest to the target (6), and the best of the outcomes.
    Returns {question: (mark or yes/no/unclear, category)}; for outcome the category is a list of (mark, category)."""
    outcomes = [(mark_of(claim, "outcome", o["outcome"], o["tissue"]),
                 o["outcome"] + (f" ({o['tissue']})" if "tissues" in claim["outcome"]["categories"].get(o["outcome"], {}) else ""))
                for o in answer["outcomes"]]
    out_mark = best(m for m, _ in outcomes)

    def described(c):
        marks = {e: mark_of(claim, e, c[e]) for e in ELEMENTS[:-1]}
        full = {**marks, "outcome": out_mark}
        order = (*MARKS[:-1], UNCLEAR, "off")
        far = [order.index(marks[e]) for e in ("condition", "comparison", "population")]
        return (TIERS.index(tier(full, differ=c["differ"])), sum(far), far), marks, c

    found = [described(c) for c in answer["comparisons"]]
    if found:
        _, marks, c = min(found, key=lambda f: f[0])
    else:
        marks, c = dict.fromkeys(ELEMENTS[:-1], UNCLEAR), dict.fromkeys((*ELEMENTS[:-1], "differ"), UNCLEAR)
    return {**{e: (marks[e], c[e]) for e in ELEMENTS[:-1]}, "outcome": (out_mark, outcomes),
            "differ": (c["differ"], c["differ"]), "exposed": (answer["exposed"], answer["exposed"]),
            "own_data": ({"own data": "yes", UNCLEAR: UNCLEAR}.get(answer["paper"], "no"), answer["paper"]),
            "strength_training": (c.get("strength_training", UNCLEAR),) * 2}


# ------------------------------------------------------------------ many answers
def majority(values: list) -> str:
    """What more than half of the values are, otherwise unclear."""
    (v, n), = Counter(values).most_common(1)
    return v if n > len(values) / 2 else UNCLEAR


def between(marks: list) -> str:
    """One mark from one per model (5): the highest stated one, but out of scope only if every model says so."""
    stated = [m for m in marks if m != UNCLEAR]
    if not stated or (set(stated) == {"off"} and len(stated) < len(marks)):
        return UNCLEAR
    return min(stated, key=MARKS.index)


def combine(readings: dict, title_only: bool = False) -> dict:
    """Sort one study from its readings, {model: [reading, ...]}. Returns the tier, the marks with the categories behind
    them, the yes/no questions, what the models differ on, and how often each model gave each category."""
    own = {m: {q: majority([r[q][0] for r in rs]) for q in rs[0]} for m, rs in readings.items()}
    marks = {}
    for e in ELEMENTS:
        mark = between([o[e] for o in own.values()])
        marks[e] = {"mark": mark, "what": _what(readings, own, e, mark)}
    # a no that sends a study away, or a yes that lists it separately, needs every model; otherwise what is stated counts
    asked = {}
    for q, needs_all in (("exposed", "no"), ("own_data", "no"), ("differ", "yes"), ("strength_training", None)):
        said = {o[q] for o in own.values()}
        if len(said) == 1:
            asked[q] = said.pop()
        elif q == "strength_training":
            asked[q] = "yes" if "yes" in said else "no"
        else:
            other = {"no": "yes", "yes": "no"}[needs_all]
            asked[q] = other if other in said else UNCLEAR
    result = tier({e: marks[e]["mark"] for e in ELEMENTS}, asked["exposed"], asked["own_data"], asked["differ"], title_only)
    return {"tier": result, "marks": marks, **asked,
            "models_differ": [q for q in (*ELEMENTS, "exposed", "own_data", "differ") if len({o[q] for o in own.values()}) > 1],
            "answers": {m: {q: _counts(rs, q) for q in rs[0]} for m, rs in readings.items()}}


def _named(r: dict, q: str) -> list:
    """The categories one reading gives for a question."""
    if q != "outcome":
        return [r[q][1]]
    return sorted({c for _, c in r[q][1]}) or [UNCLEAR]


def _counts(rs: list, q: str) -> dict:
    return dict(sorted(Counter(c for r in rs for c in _named(r, q)).items(), key=lambda x: (-x[1], x[0])))


def _what(readings: dict, own: dict, e: str, mark: str) -> list:
    """The categories behind a mark. For the outcome, all that more than half of a model's answers name with that mark;
    otherwise the commonest one among the models that gave the mark."""
    if mark == UNCLEAR:
        return []
    if e != "outcome":
        c = Counter(r[e][1] for m, rs in readings.items() if own[m][e] == mark for r in rs if r[e][0] == mark)
        return [min(c, key=lambda x: (-c[x], x))]
    out = set()
    for rs in readings.values():
        c = Counter(x for r in rs for x in {n for m, n in r[e][1] if m == mark})
        out |= {x for x, n in c.items() if n > len(rs) / 2}
    return sorted(out)


def reason(result: dict) -> str:
    """Why a study is where it is, in one line."""
    marks, t = result["marks"], result["tier"]

    def named(*which):
        return "; ".join(f"{e}: {', '.join(marks[e]['what']) or marks[e]['mark']}" for e in ELEMENTS if marks[e]["mark"] in which)

    if t == "out_of_scope":
        return "Does not have the exposure." if result["exposed"] == "no" else f"Out of scope ({named('off')})."
    if t == "no_own_data":
        return "Has no data of its own."
    if t == "unresolved":
        return "Only a title, which is too little to sort it."
    if t == "separate":
        return "The groups differ in more than the exposure."
    if t == "indirect":
        return f"Not the target ({named('partly', 'accepted')})."
    if t == "provisionally_direct":
        return f"Everything else is the target ({named('off', UNCLEAR)})."
    return "All four elements are the target."
