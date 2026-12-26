"""What the screeners are asked, built from config/claim.yaml, and the fingerprint of the screening settings. The
screeners get the categories and what they mean, never the claim or the marks. Calls no model."""

import hashlib
import json
from pathlib import Path

import yaml

from pipeline.lib import directness
from pipeline.lib.directness import ELEMENTS, MARKS, UNCLEAR

ROOT = Path(__file__).resolve().parents[2]
CLAIM = ROOT / "config" / "claim.yaml"
DEFAULT_CONFIG = ROOT / "config" / "default.yaml"
PAPERS = {"own data": "reports results of its own, in any kind of paper, also a letter",
          "review": "a review or meta-analysis of other studies",
          "letter or comment": "a letter, comment or editorial without results of its own",
          "protocol": "a plan for a study, without results", "guideline": "a guideline or position paper"}
YES_NO = ["yes", "no", UNCLEAR]


def load_claim(path: Path = CLAIM) -> dict:
    claim = yaml.safe_load(path.read_text(encoding="utf-8"))
    for e in ELEMENTS:
        for name, c in claim[e]["categories"].items():
            if c.get("mark") not in MARKS or not c.get("means"):
                raise SystemExit(f"{path.name}: {e}, {name!r} needs what it means and a mark ({', '.join(MARKS)})")
            if c["mark"] in ("partly", "accepted") and not c.get("why"):
                raise SystemExit(f"{path.name}: {e}, {name!r} is {c['mark']} and needs a reason (why)")
            if not set(c.get("tissues", [])) <= set(claim[e].get("tissues", [])):
                raise SystemExit(f"{path.name}: {e}, {name!r} has a tissue that is not in the list")
    return claim


def categories(claim: dict, element: str) -> list:
    return [*claim[element]["categories"], UNCLEAR]


def schema(claim: dict) -> dict:
    def text():
        return {"type": "string"}

    def one_of(values):
        return {"type": "string", "enum": list(values)}

    def fields(props):
        return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}

    comparison = {"groups": text()}
    for e in ELEMENTS[:-1]:
        comparison |= {e: one_of(categories(claim, e)), f"{e}_quote": text()}
    comparison |= {"strength_training": one_of(YES_NO), "differ": one_of(YES_NO), "differ_quote": text()}
    outcome = {"name": text(), "outcome": one_of(claim["outcome"]["categories"]),
               "tissue": one_of([*claim["outcome"]["tissues"], UNCLEAR]), "quote": text()}
    return fields({"paper": one_of([*PAPERS, UNCLEAR]), "paper_quote": text(),
                   "exposed": one_of(YES_NO), "exposed_quote": text(), "disease": text(),
                   "comparisons": {"type": "array", "items": fields(comparison)},
                   "outcomes": {"type": "array", "items": fields(outcome)}})


def questions(claim: dict) -> str:
    """The questions, without a paper."""
    x = claim["exposure"]["name"]

    def ask(element):
        e = claim[element]
        lines = [f"{e['question']} {e.get('means', '')}".strip()]
        return lines + [f"    - {name}: {c['means']}" for name, c in e["categories"].items()]

    pop, cond, comp = (ask(e) for e in ELEMENTS[:-1])
    out = [
        f"Describe the paper below by answering these questions. The {x} is the treatment of interest: "
        f"{claim['exposure']['means'][0].lower()}{claim['exposure']['means'][1:]}",
        "",
        "1. `paper`: does the paper report data of its own?",
        *(f"    - {name}: {means}" for name, means in PAPERS.items()),
        f"2. `exposed`: did anyone or anything in the study get the {x}, or was already on it? For a paper without data of "
        f"its own: is it about the {x}?",
        "3. `disease`: the disease or condition of the people, in a few words; empty if healthy, not stated or not people.",
        f"4. `comparisons`: one entry for each comparison of the {x} in the paper. If nothing is compared but the {x} was "
        "given or taken, one entry for that. If groups that trained and groups that did not can be told apart, give them "
        "separate entries. If the paper tests whether the response to training differs with and without the "
        f"{x}, one entry is the comparison among those who trained. For each:",
        "  - `groups`: the groups compared, in a few words",
        *(f"  - `{e}`: {lines[0]}" + "".join("\n" + line for line in lines[1:])
          for e, lines in zip(ELEMENTS[:-1], (pop, cond, comp))),
        "  - `strength_training`: was strength training part of what the groups did?",
        f"  - `differ`: did the groups differ in more than the {x}, because one of them got another drug, treatment or "
        "programme that the other did not? For the same group before and after, whether something else was started or "
        "stopped at the same time. Ordinary differences between people who take it and people who don't, such as age, "
        "disease or their usual medicines, are not a yes.",
        "5. `outcomes`: " + "\n".join(ask("outcome")),
        "  One entry for each category and tissue. `name` is the paper's own word for it; `tissue` is where it was measured, "
        "and `whole body` for measurements on the person or animal as a whole, with `during exercise` if that is when they were "
        "made.",
        "",
        "Every `quote` is the words in the title or abstract that the answer rests on, copied exactly; empty if there are none.",
        "Use `unclear` when the text does not settle it. Describe only what the text says, not what you may know about the "
        "study.",
    ]
    return "\n".join(out)


def user_message(claim: dict, rec: dict) -> str:
    abstract = rec["abstract"].strip() or "[No abstract available. Answer from the title alone.]"
    return f"{questions(claim)}\n\nPaper:\nTitle: {rec['title'].strip()}\nAbstract:\n{abstract}"


def load_prompts(prompt_dir: Path) -> list[dict]:
    if not (prompt_dir / "manifest.json").exists():
        raise SystemExit(f"No screening prompts in {prompt_dir}. Write them with pipeline/03_screen_tiab/generate_prompts.py.")
    out = []
    for p in json.loads((prompt_dir / "manifest.json").read_text())["prompts"]:
        _, front, body = (prompt_dir / p["file"]).read_text(encoding="utf-8").split("---\n", 2)
        out.append({**p, "front": yaml.safe_load(front), "instructions": body.strip()})
    return out


def _hash(parts: dict) -> str:
    return hashlib.sha256(json.dumps(parts, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def _asked(cfg: dict, claim: dict) -> dict:
    sc = cfg["screening"]
    return {
        "question": user_message(claim, {"title": "", "abstract": ""}), "schema": schema(claim),
        "prompts": {p["id"]: p["instructions"] for p in load_prompts(ROOT / cfg["prompts"]["out_dir"])},
        "models": sc["models"], "repeats": sc["repeats"], "max_tokens": sc["max_tokens"],
    }


def asked_fingerprint(cfg: dict, claim: dict) -> str:
    """Fingerprint of what the models are asked: the questions, the answer format, the prompts, the models and the number of
    repeats. While it is the same, the answers there are can be used."""
    return _hash(_asked(cfg, claim))


def settings_fingerprint(cfg: dict, claim: dict | None = None) -> str:
    """Fingerprint of everything that can change where a reference ends up: what the models are asked, the marks in
    claim.yaml and the code of the rules."""
    claim = claim or load_claim()
    return _hash({
        **_asked(cfg, claim),
        "marks": {e: {n: [c["mark"], c.get("tissues", [])] for n, c in claim[e]["categories"].items()} for e in ELEMENTS},
        "rules": hashlib.sha256(Path(directness.__file__).read_bytes()).hexdigest(),
    })


def current_settings() -> str:
    return settings_fingerprint(yaml.safe_load(DEFAULT_CONFIG.read_text()))
