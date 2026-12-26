"""The first screening question (include, exclude or unsure), used by the pilots and the run of 2026-12-26. Kept so that
they replay from the cache; the present question is in describe.py and the rules in directness.py. Calls no model."""

from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
QUESTION = ROOT / "prompts" / "03_screen_tiab" / "pilot" / "question.yaml"
DECISIONS = ("include", "unsure", "exclude")

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "decision": {"type": "string", "enum": ["include", "exclude", "unsure"]},
        "reason": {"type": "string"},
        "quote": {"type": "string"},
    },
    "required": ["decision", "reason", "quote"],
    "additionalProperties": False,
}


def frozen() -> dict:
    """The claim, the inclusion rule and section 1.1 of METHODS.md as the models saw them."""
    return yaml.safe_load(QUESTION.read_text(encoding="utf-8"))


def user_message(proto: dict, rec: dict) -> str:
    abstract = rec["abstract"].strip() or "[No abstract available. Decide on the title alone.]"
    return (f"Claim:\n{proto['claim']}\n\n"
            f"Inclusion rule:\n{proto['inclusion_rule']}\n\n"
            f"Record:\nTitle: {rec['title'].strip()}\nAbstract:\n{abstract}\n\n"
            "Answer with:\n"
            "- decision: include, exclude or unsure\n"
            "- reason: one or two sentences\n"
            "- quote: the words from the title or abstract your decision rests on, copied exactly")


def deciding_rule(cfg: dict) -> dict:
    return next(r for r in cfg["combine"]["rules"] if r["name"] == cfg["combine"]["decides"])


def outcome(per_model: dict, cfg: dict, has_abstract: bool) -> str:
    """The result of screening: include, unresolved, exclude or no-answer. The deciding rule sends a record on; it is
    included if the clear_include rule holds too. A title alone is not enough to include."""
    sent_on = decide(per_model, deciding_rule(cfg))
    if sent_on != "forward":
        return sent_on
    clear = has_abstract and decide(per_model, cfg["combine"]["clear_include"]) == "forward"
    return "include" if clear else "unresolved"


def contested(answers) -> int:
    """How split a record is: the number of answers that differ from its most common one. Takes the counts of
    include, unsure and exclude over all models."""
    return sum(answers) - max(answers)


def decide(per_model: dict, rule: dict) -> str:
    """Turn answer counts (one Counter per model) into forward, exclude or no-answer.

    Without per_model in the rule, all answers are pooled. With per_model, each model decides on its own answers;
    'either' forwards if any model does, 'both' only if all do."""
    def one(c: Counter) -> str:
        n = sum(c[d] for d in DECISIONS)
        if n == 0:
            return "no-answer"
        hits = sum(c[d] for d in rule["forward_when"])
        if rule["threshold"] == "any":
            return "forward" if hits > 0 else "exclude"
        if rule["threshold"] == "majority":
            return "forward" if hits / n > 0.5 else "exclude"
        raise ValueError(f"unknown threshold {rule['threshold']!r}")

    how = rule.get("per_model")
    if how is None:
        return one(sum((Counter(c) for c in per_model.values()), Counter()))
    votes = [one(c) for c in per_model.values()]
    if not votes or "no-answer" in votes:
        return "no-answer"
    if how == "either":
        return "forward" if "forward" in votes else "exclude"
    if how == "both":
        return "exclude" if "exclude" in votes else "forward"
    raise ValueError(f"unknown per_model {how!r}")
