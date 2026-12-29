"""Write the extraction prompts, and check them.

Each generator model writes one set of instructions from the definitions in prompts/04_extract/definitions.md. A checker model reads
it and answers pass or fail; it never rewrites. A failed prompt is set aside and the same generator writes a fresh one,
without seeing the failure, up to max_attempts. Neither model is told the claim.

Usage:
  python pipeline/04_extract/generate_prompts.py --config pilots/04_extract-abstracts-1/config.yaml [--yes]
If the settings list `steps`, a set of prompts is written for each, in a folder of its own.
Without --yes it only shows what would be sent and what it would cost.
"""

import argparse
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.lib import extraction, llm  # noqa: E402

SETTING = """one step of a systematic collection of evidence that is carried out by language models: taking the data out of the title and abstract of one paper, as one row per value. The extractor receives the instructions as its system prompt. In a separate message it receives, word for word, the definitions of the format, some fixed rules for the task, and the title and abstract."""

GENERATOR_SYSTEM = f"""You are writing instructions for {SETTING}

Write the instructions the extractor follows. Requirements:
- Say how to go about the work, so that every value in the abstract is found, each is given the right group, outcome, time and field, and nothing is made up.
- Do not change the definitions: add none, drop none, and do not restate them; they are sent separately.
- Do not name specific studies or authors, and do not suggest what results to expect.
- Write in English, addressed to the extractor."""

CHECKER_SYSTEM = f"""You check instructions that another model wrote for {SETTING}

You do not rewrite or improve the instructions. You decide pass or fail.

Fail if any of these hold:
1. They contradict, change or add to the definitions or the fixed rules, or tell the extractor to leave out values the definitions ask for.
2. They tell the extractor to calculate, convert or guess values, or to use knowledge from outside the abstract.
3. They name specific studies or authors, or suggest what results to expect.
4. They are incoherent, contradictory or so unclear that an extractor could not apply them.

Pass otherwise, even if you would have written them differently."""

STEP_NOTE = "\n\nThe work is split in two steps. These instructions are for one of them, as the message says."

GEN_SCHEMA = {"type": "object", "properties": {"instructions": {"type": "string"}}, "required": ["instructions"],
              "additionalProperties": False}
CHECK_SCHEMA = {"type": "object", "required": ["verdict", "problems", "comment"], "additionalProperties": False,
                "properties": {"verdict": {"type": "string", "enum": ["pass", "fail"]},
                               "problems": {"type": "array", "items": {"type": "string"}},
                               "comment": {"type": "string"}}}


def write_prompt(path: Path, front: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True) + "---\n" + body.strip() + "\n",
                    encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    pc = yaml.safe_load(a.config.read_text())["prompts"]
    cache = llm.Cache(ROOT / pc["cache"])
    if "steps" not in pc:
        write_set(pc, cache, "whole", ROOT / pc["out_dir"], a.yes)
        return
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda s: write_set(pc, cache, s, ROOT / pc["out_dir"] / s, a.yes), pc["steps"]))


def write_set(pc: dict, cache: llm.Cache, step: str, out_dir: Path, send: bool) -> None:
    chk, note = pc["checker"], "" if step == "whole" else STEP_NOTE
    task = extraction.blank_message(extraction.definitions(), step)
    task_hash = hashlib.sha256(task.encode()).hexdigest()[:12]
    shown = f"The message the extractor receives with each paper:\n<message>\n{task}\n</message>"

    def gen_job(g, attempt):
        return llm.make_job(llm.build_params(g["model"], GENERATOR_SYSTEM + note, shown, GEN_SCHEMA, g["effort"],
                                             pc["max_tokens"]),
                            attempt, {"step": "generate", "generator": g["id"], "attempt": attempt})

    def check_job(g, attempt, text):
        user = f"{shown}\n\nThe instructions to check:\n<instructions>\n{text}\n</instructions>"
        return llm.make_job(llm.build_params(chk["model"], CHECKER_SYSTEM + note, user, CHECK_SCHEMA, chk["effort"],
                                             pc["max_tokens"]),
                            0, {"step": "check", "generator": g["id"], "attempt": attempt})

    if not send:
        first = [gen_job(g, 1) for g in pc["generators"]]
        checks = [check_job(g, 1, "x" * 5000) for g in pc["generators"]]
        cost, _ = llm.estimate_cost(first + checks, 3000, batch=False)
        print(f"{step}: {len(first)} prompts to write, each checked by {chk['model']}, up to {pc['max_attempts']} attempts each. "
              f"First round about ${cost:.2f}. Run with --yes to send.")
        return

    jobs, passed = [], {}
    manifest = {"created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "task_hash": task_hash,
                "checker": chk, "prompts": [], "dropped": []}

    def ask(batch: dict) -> dict:
        """Send one job per generator at the same time; returns the records by generator."""
        jobs.extend(batch.values())
        llm.run_direct([j for j in batch.values() if not cache.get(j["key"])], cache, pc["concurrency"])
        return {gid: cache.get(j["key"]) or {} for gid, j in batch.items()}

    waiting = {g["id"]: g for g in pc["generators"]}
    for attempt in range(1, pc["max_attempts"] + 1):
        written = ask({gid: gen_job(g, attempt) for gid, g in waiting.items()})
        texts = {gid: r["parsed"]["instructions"] for gid, r in written.items() if r.get("parsed")}
        verdicts = ask({gid: check_job(waiting[gid], attempt, t) for gid, t in texts.items()})
        for gid, text in texts.items():
            g = waiting[gid]
            verdict = verdicts[gid].get("parsed") or {
                "verdict": "fail", "problems": ["the checker gave no usable output"], "comment": ""}
            front = {"id": gid, "generator": g["model"], "generator_effort": g["effort"],
                     "served_by": written[gid]["served_model"], "attempt": attempt, "checker": chk["model"],
                     "verdict": verdict["verdict"], "problems": verdict["problems"],
                     "checker_comment": verdict["comment"], "task_hash": task_hash}
            print(f"{step}, {gid} attempt {attempt}: {verdict['verdict']}")
            if verdict["verdict"] == "pass":
                write_prompt(out_dir / f"{gid}.md", front, text)
                passed[gid] = attempt
                del waiting[gid]
            else:
                write_prompt(out_dir / "rejected" / f"{gid}__attempt{attempt}.md", front, text)
        if not waiting:
            break
    manifest["prompts"] = [{"id": g["id"], "file": f"{g['id']}.md", "attempts": passed[g["id"]]}
                           for g in pc["generators"] if g["id"] in passed]
    manifest["dropped"] = list(waiting)
    llm.write_log(cache, jobs, out_dir / "calls.csv")
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print(f"{len(passed)} prompts in {out_dir}; {len(manifest['dropped'])} dropped.")


if __name__ == "__main__":
    main()
