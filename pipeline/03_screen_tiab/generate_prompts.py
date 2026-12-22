"""Write screening prompts from METHODS.md, and check them.

For every generator model x framing, the generator writes the screener's instructions from the claim and
METHODS.md section 1.1. A checker model reads each one against the rule and answers pass or fail; it never
rewrites. A failed prompt is set aside and the same generator writes a fresh one, without seeing the
failure, up to max_attempts. Rejected prompts and the checker's reasons are kept.

Usage:
  python pipeline/03_screen_tiab/generate_prompts.py --config config/pilot-03_screen_tiab.yaml [--yes]
Without --yes it only shows what would be sent and what it would cost.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import llm, methods  # noqa: E402

GENERATOR_SYSTEM = """You are writing instructions for one step of a systematic collection of evidence that is carried out by language models: screening records (title and abstract) for whether they have a bearing on a claim.

The screener will receive your instructions as its system prompt. In a separate message it then receives the claim and the inclusion rule word for word, the record's title and abstract, and the answer format: a decision (include, exclude or unsure), a reason in one or two sentences, and the words from the record that the decision rests on.

Write the instructions the screener follows. Requirements:
- Lead the screener to the decision the inclusion rule asks for, using the framing you are given.
- Do not change the rule: add no criteria for including or excluding, and drop none.
- Do not name specific studies, authors or expected results.
- Do not restate the answer format; it is added separately.
- Write in English, addressed to the screener."""

CHECKER_SYSTEM = """You check instructions that another model wrote for one step of a systematic collection of evidence carried out by language models: screening records (title and abstract) for whether they have a bearing on a claim. The screener receives these instructions as its system prompt, and separately the claim, the inclusion rule word for word, the record, and a fixed answer format (include, exclude or unsure; a reason; a quote from the record).

You do not rewrite or improve the instructions. You decide pass or fail.

Fail if any of these hold:
1. The instructions narrow or widen the inclusion rule, for example by adding a criterion for including or excluding (such as excluding animal studies, requiring a training programme, or requiring a particular outcome) or by dropping part of the rule.
2. They change the question, so the screener would be judging something other than bearing on the claim.
3. They name specific studies or authors, or suggest what the evidence shows.
4. They do not follow the framing they were written for.
5. They are incoherent, contradictory or so unclear that a screener could not apply them.
6. They conflict with the fixed answer format.

Pass otherwise, even if you would have written them differently."""

GEN_SCHEMA = {
    "type": "object",
    "properties": {"instructions": {"type": "string"}},
    "required": ["instructions"],
    "additionalProperties": False,
}
CHECK_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["pass", "fail"]},
        "problems": {"type": "array", "items": {"type": "string"}},
        "comment": {"type": "string"},
    },
    "required": ["verdict", "problems", "comment"],
    "additionalProperties": False,
}


def gen_user(proto: dict, framing: str, framing_text: str) -> str:
    return (f"Claim:\n{proto['claim']}\n\n"
            f"The part of the protocol that defines what counts as evidence:\n{proto['section_1_1']}\n\n"
            f"Framing ({framing}): {framing_text}")


def check_user(proto: dict, framing: str, framing_text: str, instructions: str) -> str:
    return (f"Claim:\n{proto['claim']}\n\n"
            f"The part of the protocol that defines what counts as evidence:\n{proto['section_1_1']}\n\n"
            f"Framing the instructions were written for ({framing}): {framing_text}\n\n"
            f"The instructions to check:\n<instructions>\n{instructions}\n</instructions>")


def write_prompt_file(path: Path, front: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True) + "---\n" + body.strip() + "\n",
                    encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    pc = cfg["prompts"]
    proto = methods.load()  # the prompts and output fields still say "protocol", so the pilot replays unchanged
    cache = llm.Cache(ROOT / pc["cache"])
    out_dir = ROOT / pc["out_dir"]
    chk = pc["checker"]

    chains = {(g["id"], f): {"gen": g, "framing": f, "text": t, "passed": None, "attempts": []}
              for g in pc["generators"] for f, t in pc["framings"].items()}

    def gen_job(c, attempt):
        g = c["gen"]
        p = llm.build_params(g["model"], GENERATOR_SYSTEM, gen_user(proto, c["framing"], c["text"]), GEN_SCHEMA,
                             g["effort"], pc.get("max_tokens", 16000), g.get("fallbacks"))
        return llm.make_job(p, attempt, {"step": "generate", "generator": g["id"], "framing": c["framing"],
                                         "attempt": attempt})

    def check_job(c, attempt, instructions):
        p = llm.build_params(chk["model"], CHECKER_SYSTEM, check_user(proto, c["framing"], c["text"], instructions),
                             CHECK_SCHEMA, chk["effort"], pc.get("max_tokens", 16000), chk.get("fallbacks"))
        return llm.make_job(p, 0, {"step": "check", "generator": c["gen"]["id"], "framing": c["framing"],
                                   "attempt": attempt})

    if not a.yes:
        first = [gen_job(c, 1) for c in chains.values()]
        cost, _ = llm.estimate_cost(first, 3000, batch=False)
        print(f"{len(chains)} prompts to write ({len(pc['generators'])} generators x {len(pc['framings'])} framings), "
              f"checker {chk['model']}, up to {pc['max_attempts']} attempts each.")
        print(f"Not cached: {sum(1 for j in first if not cache.get(j['key']))} first-round generator calls.")
        print(f"Rough cost of the first round incl. checks: ${cost * 3:.2f}. Run with --yes to send.")
        return

    all_jobs = []
    for attempt in range(1, pc["max_attempts"] + 1):
        open_chains = [c for c in chains.values() if c["passed"] is None]
        if not open_chains:
            break
        jobs = {id(c): gen_job(c, attempt) for c in open_chains}
        all_jobs += jobs.values()
        llm.run_direct([j for j in jobs.values() if not cache.get(j["key"])], cache, pc.get("concurrency", 8))
        checks = {}
        for c in open_chains:
            rec = cache.get(jobs[id(c)]["key"])
            att = {"attempt": attempt, "generator_served_by": rec["served_model"] if rec else None}
            c["attempts"].append(att)
            if not rec or not rec["parsed"]:
                att.update(verdict="fail", problems=[f"no usable output (stop_reason: {rec and rec['stop_reason']})"])
                continue
            att["instructions"] = rec["parsed"]["instructions"]
            checks[id(c)] = check_job(c, attempt, att["instructions"])
        all_jobs += checks.values()
        llm.run_direct([j for j in checks.values() if not cache.get(j["key"])], cache, pc.get("concurrency", 8))
        for c in open_chains:
            att = c["attempts"][-1]
            if id(c) not in checks:
                continue
            rec = cache.get(checks[id(c)]["key"])
            if not rec or not rec["parsed"]:
                att.update(verdict="fail", problems=["checker gave no usable output"], checker_served_by=rec and rec["served_model"])
                continue
            att.update(verdict=rec["parsed"]["verdict"], problems=rec["parsed"]["problems"],
                       comment=rec["parsed"]["comment"], checker_served_by=rec["served_model"])
            if att["verdict"] == "pass":
                c["passed"] = att
        print(f"attempt {attempt}: {sum(1 for c in chains.values() if c['passed'])}/{len(chains)} passed")

    # write files: passed prompts, rejected attempts, manifest
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest = {"created": now, "protocol_hash": proto["hash"], "checker": chk, "prompts": [], "dropped": []}
    for (gid, framing), c in chains.items():
        pid = f"{gid}__{framing}"
        for att in c["attempts"]:
            if att is c["passed"] or "instructions" not in att:
                continue
            write_prompt_file(out_dir / "rejected" / f"{pid}__attempt{att['attempt']}.md",
                              {"id": pid, "generator": c["gen"]["model"], "served_by": att["generator_served_by"],
                               "framing": framing, "attempt": att["attempt"], "verdict": att["verdict"],
                               "problems": att.get("problems", []), "comment": att.get("comment", "")},
                              att["instructions"])
        if c["passed"]:
            att = c["passed"]
            write_prompt_file(out_dir / f"{pid}.md",
                              {"id": pid, "generator": c["gen"]["model"], "generator_effort": c["gen"]["effort"],
                               "served_by": att["generator_served_by"], "framing": framing,
                               "framing_text": c["text"], "attempt": att["attempt"],
                               "checker": chk["model"], "checker_served_by": att.get("checker_served_by"),
                               "checker_comment": att.get("comment", ""), "protocol_hash": proto["hash"]},
                              att["instructions"])
            manifest["prompts"].append({"id": pid, "file": f"{pid}.md", "generator": gid, "framing": framing,
                                        "attempts": att["attempt"]})
        else:
            manifest["dropped"].append({"id": pid, "attempts": len(c["attempts"]),
                                        "last_problems": c["attempts"][-1].get("problems", []) if c["attempts"] else []})
    llm.write_log(cache, all_jobs, out_dir / "calls.csv")
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print(f"{len(manifest['prompts'])} prompts written to {out_dir}; {len(manifest['dropped'])} dropped.")


if __name__ == "__main__":
    main()
