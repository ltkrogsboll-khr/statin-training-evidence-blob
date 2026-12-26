"""The short extraction: the form the models fill in, the rows it becomes, and where each result belongs by RULES.md. The
form is prompts/06_extract/short/form.md, with the categories from config/claim.yaml put in. Calls no model."""

import re
from pathlib import Path

from pipeline.lib import extraction as x
from pipeline.lib.directness import ELEMENTS, UNCLEAR, mark_of, tier

ROOT = Path(__file__).resolve().parents[2]
FORM = ROOT / "prompts" / "06_extract" / "short" / "form.md"
DESIGNS = ["randomised parallel", "randomised cross-over", "non-randomised trial", "cohort", "case-control", "cross-sectional",
           "single group before–after", "case report", "experiment, randomisation not stated", "laboratory experiment", UNCLEAR]
ASSIGNMENTS = ["randomised", "assigned without randomisation", "assigned, method not stated", "already on it or not", UNCLEAR]
KINDS = ["none", "absolute", "percent", "ratio"]
BETWEEN, IN_WITH, IN_WITHOUT = APPLIES_TO = ["between the groups", "change in with_group", "change in without_group"]
BEFORE_AFTER = "before and after"


def in_scope(claim: dict, element: str) -> list:
    return [n for n, c in claim[element]["categories"].items() if c["mark"] != "off"]


def form(claim: dict) -> str:
    """The form with the claim's categories put in. The models see no marks. For comparisons and outcomes they see only
    the categories that are in scope, since nothing else is to be recorded."""
    def listed(element, names):
        e = claim[element]
        lines = [f"{e['question']} {e.get('means', '')}".strip()]
        for n in names:
            c = e["categories"][n]
            only = f". Only in {', '.join(c['tissues'])}" if "tissues" in c else ""
            lines.append(f"  - {n}: {c['means']}{only}")
        return "\n".join(lines)

    text = FORM.read_text(encoding="utf-8")
    for name, value in {
        "exposure": claim["exposure"]["name"], "exposure_means": claim["exposure"]["means"],
        "condition_name": claim["condition"]["name"],
        "population": listed("population", claim["population"]["categories"]),
        "condition": listed("condition", claim["condition"]["categories"]),
        "comparison": listed("comparison", in_scope(claim, "comparison")),
        "outcome": listed("outcome", in_scope(claim, "outcome")),
    }.items():
        text = text.replace("{" + name + "}", value)
    return text.strip()


def user_message(rec: dict) -> str:
    return f"Title: {rec['title'].strip()}\nAbstract:\n{rec['abstract']['text'].strip()}"


def schema(claim: dict) -> dict:
    s = {"type": "string"}

    def one_of(values):
        return {"type": "string", "enum": list(values)}

    def entries(**props):
        return {"type": "array", "items": {"type": "object", "properties": props, "required": list(props),
                                           "additionalProperties": False}}

    population = one_of([*claim["population"]["categories"], UNCLEAR])
    props = {
        "subjects": entries(population=population, description=s, quote=s),
        "groups": entries(name=s, exposure=s, dose=s, duration=s, n=s, programme=s, quote=s),
        "comparisons": entries(with_group=s, without_group=s, population=population,
                               condition=one_of([*claim["condition"]["categories"], UNCLEAR]),
                               comparison=one_of([*in_scope(claim, "comparison"), UNCLEAR]),
                               design=one_of(DESIGNS), assignment=one_of(ASSIGNMENTS), quote=s),
        "results": entries(comparison_number={"type": "integer"}, outcome=s, category=one_of(in_scope(claim, "outcome")),
                           tissue=one_of([*claim["outcome"]["tissues"], UNCLEAR]), time=s, value_with=s, value_without=s,
                           unit=s, spread_with=s, spread_without=s, spread_type=one_of(x.SPREAD_TYPES), difference=s,
                           difference_kind=one_of(KINDS), p=s, applies_to=one_of(APPLIES_TO), in_words=s, quote=s),
    }
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def comparison_of(answer: dict, result: dict) -> dict | None:
    i = result["comparison_number"]
    return answer["comparisons"][i - 1] if 1 <= i <= len(answer["comparisons"]) else None


def arm(c: dict) -> str:
    same = c["comparison"] == BEFORE_AFTER or c["with_group"] == c["without_group"]
    return c["with_group"] if same else f"{c['with_group']} vs {c['without_group']}"


def rows(answer: dict, exposure: str) -> list[dict]:
    """The form as rows with the columns of values.csv. Empty answers give no row."""
    out = []

    def add(quote, field, value, **more):
        if value.strip():
            out.append({"quote": quote, "field": field, "value": value, "origin": "own", "spread_type": "none", **more})

    for s in answer["subjects"]:
        add(s["quote"], "population", s["description"], arm="all", note=s["population"])
    for g in answer["groups"]:
        for field, key in ((exposure, "exposure"), ("dose", "dose"), (f"{exposure}_duration", "duration"), ("n", "n"),
                           ("training", "programme")):
            add(g["quote"], field, g[key], arm=g["name"])
    for c in answer["comparisons"]:
        for field, key in (("tag_population", "population"), ("tag_condition", "condition"), ("tag_comparison", "comparison"),
                           ("tag_design", "design"), (f"tag_{exposure}_assignment", "assignment")):
            add(c["quote"], field, c[key], arm=arm(c))
    for r in answer["results"]:
        c = comparison_of(answer, r)
        if not c:
            continue
        q, same = r["quote"], arm(c) == c["with_group"]
        what = {"outcome": r["outcome"], "time": r["time"]}
        spread = lambda v: {"spread": v, "spread_type": r["spread_type"] if v.strip() else "none"}  # noqa: E731
        add(q, "tag_outcome", r["category"], arm=arm(c), **what)
        add(q, "tissue", r["tissue"], arm=arm(c), **what)
        for side in ("with", "without"):
            when = {"time": {"with": "after", "without": "before"}[side]} if same else {}
            add(q, "mean", r[f"value_{side}"], arm=c[f"{side}_group"], unit=r["unit"], **{**what, **when},
                **spread(r[f"spread_{side}"]))
        name = {"percent": "difference_pct", "ratio": "ratio"}.get(r["difference_kind"], "difference")
        # a change in one group must not look like a difference between two
        within = same or r["applies_to"] != BETWEEN
        who = (c["without_group"] if r["applies_to"] == IN_WITHOUT else c["with_group"]) if within else arm(c)
        if within:
            name, what = {"percent": "change_pct", "ratio": "ratio"}.get(r["difference_kind"], "mean"), {**what, "time": "change"}
        unit = {"percent": "%", "ratio": ""}.get(r["difference_kind"], r["unit"])
        # a result without a number still gets a row, with what the paper said
        add(q, name, r["difference"] or "no_number", arm=who, unit=unit if r["difference"] else "", note=r["in_words"], **what)
        add(q, "p_within" if within else "p_between", r["p"], arm=who, **what)
    return out


def problems(answer: dict, text: str) -> list[tuple[str, str]]:
    """(what the code can't confirm, where in the form)."""
    whole, out = x.clean(text).lower(), []
    numeric = {"groups": ("dose", "duration", "n"),
               "results": ("value_with", "value_without", "spread_with", "spread_without", "difference", "p")}
    for part in ("subjects", "groups", "comparisons", "results"):
        for i, e in enumerate(answer[part], 1):
            where, q = f"{part} {i}", x.clean(e["quote"])
            if part == "results" and not comparison_of(answer, e):
                out.append(("points at no comparison", where))
            if not q:
                out.append(("no quote", where))
            elif not all(p.strip() in whole for p in re.split(r"\.\.\.|…", q.lower())):  # pieces may be joined by ...
                out.append(("quote is not in the abstract", where))
            else:
                # a dose is often given elsewhere than the group's name, so numbers in groups may be anywhere in the text
                have = {n for _, n in x.numbers(q if part == "results" else x.clean(text))}
                missing = [k for k in numeric.get(part, ()) if any(n not in have for _, n in x.numbers(x.clean(e[k])))]
                if missing:
                    out.append((f"number is not in the {'quote' if part == 'results' else 'abstract'}: {', '.join(missing)}", where))
    return out


def places(answer: dict, claim: dict) -> set[tuple]:
    """Where the results belong: (population, condition, comparison, outcome, tissue). The tissue is empty unless the
    settings limit the outcome to some tissues."""
    out = set()
    for r in answer["results"]:
        c = comparison_of(answer, r)
        if c:
            limited = "tissues" in claim["outcome"]["categories"][r["category"]]
            out.add((c["population"], c["condition"], c["comparison"], r["category"], r["tissue"] if limited else ""))
    return out


def tier_of(place: tuple, claim: dict) -> str:
    """The tier of one place, by the same rules as at screening. The form only asks for groups that differ in the exposure
    alone, so nothing here is listed separately."""
    return tier({e: mark_of(claim, e, c, place[4] if e == "outcome" else "") for e, c in zip(ELEMENTS, place)})


def combine(answers: dict, claim: dict) -> list[dict]:
    """All places in one reference, from {model: [answer, ...]}. A model has a place if at least half of its answers do. A
    place every model has is agreed; the rest are uncertain. Nothing is left out."""
    has = {}
    for m, given in answers.items():
        found = [places(a, claim) for a in given]
        for p in set().union(*found):
            if sum(p in f for f in found) * 2 >= len(found):
                has.setdefault(p, []).append(m)
    return [{**dict(zip((*ELEMENTS, "tissue"), p)), "tier": tier_of(p, claim), "found_by": "; ".join(sorted(ms)),
             "status": "agreed" if len(ms) == len(answers) else "uncertain"} for p, ms in sorted(has.items())]
