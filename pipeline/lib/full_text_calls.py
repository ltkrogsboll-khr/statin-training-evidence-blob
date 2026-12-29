"""The calls about full texts, for 05 (sorting) and 06 (extraction): the PDFs, the cost limit, and asking again."""

import csv
import subprocess
from datetime import datetime, timezone
from collections.abc import Callable
from pathlib import Path

from pipeline import references
from pipeline.lib import full_text as ft
from pipeline.lib import llm

ROOT = Path(__file__).resolve().parents[2]
TIMEOUT = 1200  # seconds for a direct call; a whole paper takes longer than an abstract


RUNS = ["date", "commit", "uncommitted_changes", "settings", "calls_sent", "cost", "done", "left_out"]


NOTHING_TO_SEND = "Every answer is already here. Run with --yes to write the results; nothing will be sent."


class Stop(Exception):
    """Nothing more can be done in this run."""


def write(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, columns, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tier(ref: dict) -> str:
    return ref.get("steps", {}).get("screening", {}).get("outcome", "")


def selected(cfg: dict) -> dict:
    """The references whose full text is wanted, by where sorting put them."""
    wanted = {t for line in cfg["select"] for t in line["tiers"]}
    return {i: r for i, r in references.load_all(references.REFS).items() if tier(r) in wanted}


class Calls:
    """The calls of one stage. `ex` is its part of the settings, `refs` the papers. Those without a PDF that can be used are left out;
    why is in `left_out`."""

    def __init__(self, cfg: dict, ex: dict, refs, send: bool):
        self.cfg, self.ex, self.send = cfg, ex, send
        self.cache = llm.Cache(ROOT / ex["cache"])
        self.jobs: list[dict] = []
        self.used: dict = {}  # what an answer was for -> the key of its call
        self.sent = 0
        self.pdf, self.text, self.left_out = {}, {}, {}
        for ref in refs:
            path = ROOT / cfg["files"] / f"{ref}.pdf"
            if not path.exists():
                self.left_out[ref] = "no PDF"
                continue
            n, text = ft.pages(path), ft.pdf_text(path)
            if ft.no_text(text, n):
                self.left_out[ref] = "the PDF has no text layer; run it through OCR first"
                continue
            self.pdf[ref], self.text[ref] = llm.add_pdf(path, n), text

    def job(self, model: dict, system: str, message: str, schema: dict, ref: str, max_tokens: int, repeat: int, meta: dict) -> dict:
        params = llm.pdf_params(llm.build_params(model["model"], system, message, schema, model["effort"], max_tokens), self.pdf[ref])
        return llm.make_job(params, repeat, {"record_id": ref, "model_id": model["id"], **meta})

    def spent(self) -> float:
        return sum(llm.actual_cost(r) for r in self.cache.items.values())

    def ask(self, name: str, jobs: list[dict], est: int) -> None:
        """Send what is not cached. Raises Stop if that isn't allowed; a call that fails is not cached, so the next run sends it again."""
        self.jobs += jobs
        todo = list({j["key"]: j for j in jobs if not self.cache.get(j["key"])}.values())
        if not todo:
            return
        batch = self.cfg["mode"] == "batch"
        cost, spent = llm.estimate_cost(todo, est, batch)[0], self.spent()
        print(f"{name}: {len(todo)} calls to send, about ${cost:.2f}. Spent so far ${spent:.2f}.", flush=True)
        if not self.send:
            raise Stop("Run with --yes to send.")
        if spent + cost > self.ex["max_cost"]:
            raise Stop(f"That could take the total above max_cost (${self.ex['max_cost']}). Nothing sent.")
        self.sent += len(todo)
        if batch:
            llm.run_batch(todo, self.cache, ROOT / self.ex["batch_state"])
        else:
            llm.run_direct(todo, self.cache, self.cfg["concurrency"], TIMEOUT)

    def answers(self, name: str, make: dict, est: int, usable: Callable) -> dict:
        """The usable answers, by the keys of `make`: key -> a function from the attempt (1 or 2) to the call. An answer that was cut
        off, refused or fails `usable(key, answer)` is asked for once more. One that never came is left for the next run."""
        got, waiting = {}, list(make)
        for attempt in (1, 2):
            jobs = {k: make[k](attempt) for k in waiting}
            self.ask(name if attempt == 1 else f"{name}, asked again", list(jobs.values()), est)
            waiting = []
            for k, j in jobs.items():
                rec = self.cache.get(j["key"])
                if rec and rec["parsed"] and usable(k, rec["parsed"]):
                    got[k], self.used[name, k] = rec["parsed"], j["key"]
                elif rec:
                    print(f"  no usable answer ({rec['stop_reason']}): {j['meta']}")
                    waiting.append(k)
        return got

    def log(self, path: Path, keep: bool) -> None:
        sent = list({j["key"]: j for j in self.jobs if self.cache.get(j["key"])}.values())
        if sent:
            llm.write_log(self.cache, sent, path, keep=keep)

    def log_run(self, path: Path, settings: str, done: list[str], spent_before: float, new: bool = False) -> None:
        """Add a line about this run, if it sent anything or its results are new. The commit says which code, prompts and settings it used."""
        if not self.sent and not new:
            return
        git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()  # noqa: E731
        changed = git("status", "--porcelain", "--", "config", "prompts", "pipeline")
        write(path, RUNS, [*read(path), {
            "date": datetime.now(timezone.utc).isoformat(timespec="seconds"), "commit": git("rev-parse", "HEAD"),
            "uncommitted_changes": "yes" if changed else "no", "settings": settings, "calls_sent": self.sent,
            "cost": f"{self.spent() - spent_before:.2f}", "done": " ".join(done),
            "left_out": "; ".join(f"{r}: {w}" for r, w in sorted(self.left_out.items()))}])

    def costs(self) -> list[str]:
        """A table of what the calls of this run cost, by step and model."""
        costs: dict = {}
        for j in {j["key"]: j for j in self.jobs}.values():
            rec = self.cache.get(j["key"])
            if rec:
                c = costs.setdefault((j["meta"]["step"], j["meta"]["model_id"]), [0, 0.0])
                c[0] += 1
                c[1] += llm.actual_cost(rec)
        return ["| Step | Model | Calls | Cost |", "|---|---|---|---|",
                *(f"| {s} | {m} | {n} | ${c:.2f} |" for (s, m), (n, c) in costs.items()),
                f"| **All** | | {sum(n for n, _ in costs.values())} | **${sum(c for _, c in costs.values()):.2f}** |"]


def show_left_out(left_out: dict) -> None:
    for ref, why in sorted(left_out.items(), key=lambda x: (x[1], x[0])):
        print(f"  left out, {why}: {ref}")
