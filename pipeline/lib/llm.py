"""Model calls. Every call is recorded and cached (METHODS.md section 4).

A call is identified by a fingerprint (sha256) of its full request parameters plus a repeat number.
The cache is a JSON Lines file; re-running replays from it and calls no model. A call that errors is
not cached, so the next run tries it again. The cache holds the full requests and responses and is kept
by the author, not in the repository; write_log() writes the public trace of it (one row per call, with
its fingerprint), from which any call can be asked for.

Two ways to send what is not cached:
  - direct: many calls at once from here (for small runs and tests)
  - batch:  the Message Batches API (half price; for full runs)
"""

import asyncio
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import anthropic

# $ per million tokens (input, output), Anthropic list prices as of Nov 2026. Used only for cost estimates.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-haiku-4-5-20251001": (1.00, 5.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
FALLBACK_BETA = "server-side-fallback-2026-07-01"


def build_params(model: str, system: str, user: str, schema: dict, effort: str,
                 max_tokens: int = 8000, fallbacks: str | None = None) -> dict:
    p = {
        "model": model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user}],
        "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": schema}},
    }
    if fallbacks:
        p["betas"] = [FALLBACK_BETA]
        p["fallbacks"] = fallbacks
    return p


def call_key(params: dict, repeat: int) -> str:
    blob = json.dumps({"params": params, "repeat": repeat}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


class Cache:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.items: dict[str, dict] = {}
        if self.path.exists():
            with self.path.open(encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        rec = json.loads(line)
                        self.items[rec["key"]] = rec

    def get(self, key: str) -> dict | None:
        return self.items.get(key)

    def put(self, rec: dict) -> None:
        self.items[rec["key"]] = rec
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def write_log(cache: "Cache", jobs: list[dict], path: Path) -> None:
    """Public trace of the cache: one row per call (fingerprint, time, model, outcome, tokens, what it was for),
    plus the sha256 of the cache file it came from."""
    import csv
    digest = hashlib.sha256(cache.path.read_bytes()).hexdigest() if cache.path.exists() else ""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["key", "created", "mode", "batch_id", "model", "served_model", "effort", "repeat", "stop_reason",
              "input_tokens", "output_tokens", "meta", "cache_file", "cache_sha256"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for j in jobs:
            rec = cache.get(j["key"])
            if not rec:
                continue
            u = rec.get("usage") or {}
            w.writerow({"key": rec["key"], "created": rec["created"], "mode": rec["mode"], "batch_id": rec["batch_id"],
                        "model": rec["params"]["model"], "served_model": rec["served_model"],
                        "effort": rec["params"]["output_config"].get("effort"), "repeat": rec["repeat"],
                        "stop_reason": rec["stop_reason"], "input_tokens": u.get("input_tokens"),
                        "output_tokens": u.get("output_tokens"),
                        "meta": json.dumps(rec["meta"], ensure_ascii=False, sort_keys=True),
                        "cache_file": cache.path.name, "cache_sha256": digest})


def _record(job: dict, msg: dict, mode: str, batch_id: str | None = None) -> dict:
    stop = msg.get("stop_reason")
    parsed = None
    if stop not in ("refusal", "max_tokens"):
        text = next((b.get("text") for b in msg.get("content", []) if b.get("type") == "text"), None)
        try:
            parsed = json.loads(text) if text else None
        except json.JSONDecodeError:
            parsed = None
    return {
        "key": job["key"],
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "mode": mode,
        "batch_id": batch_id,
        "repeat": job["repeat"],
        "meta": job.get("meta", {}),
        "params": job["params"],
        "served_model": msg.get("model"),
        "stop_reason": stop,
        "stop_details": msg.get("stop_details"),
        "usage": msg.get("usage"),
        "parsed": parsed,
        "response": msg,
    }


def make_job(params: dict, repeat: int, meta: dict) -> dict:
    return {"key": call_key(params, repeat), "params": params, "repeat": repeat, "meta": meta}


def estimate_cost(jobs: list[dict], out_tokens: int, batch: bool) -> tuple[float, dict]:
    """Rough estimate: ~3.5 characters per input token; out_tokens per call includes thinking."""
    by_model: dict[str, list[float]] = {}
    for j in jobs:
        p = j["params"]
        chars = len(p["system"]) + sum(len(m["content"]) for m in p["messages"]) + len(json.dumps(p["output_config"]))
        tin, tout = chars / 3.5, out_tokens
        pin, pout = PRICES.get(p["model"], (float("nan"), float("nan")))
        cost = (tin * pin + tout * pout) / 1e6 * (0.5 if batch else 1.0)
        acc = by_model.setdefault(p["model"], [0, 0.0])
        acc[0] += 1
        acc[1] += cost
    return sum(v[1] for v in by_model.values()), by_model


# ---------------------------------------------------------------- direct

async def _run_direct(jobs: list[dict], cache: Cache, concurrency: int) -> int:
    client = anthropic.AsyncAnthropic(max_retries=6)
    sem = asyncio.Semaphore(concurrency)
    done = failed = 0

    async def one(job):
        nonlocal done, failed
        async with sem:
            p = dict(job["params"])
            try:
                if "betas" in p:
                    msg = await client.beta.messages.create(**p)
                else:
                    msg = await client.messages.create(**p)
            except (anthropic.APIStatusError, anthropic.APIConnectionError) as e:
                failed += 1
                print(f"  error ({type(e).__name__}) on {job['meta']}: {getattr(e, 'message', e)}")
                return
            cache.put(_record(job, msg.to_dict(), "direct"))
            done += 1
            if done % 50 == 0:
                print(f"  {done}/{len(jobs)} done")

    await asyncio.gather(*(one(j) for j in jobs))
    return failed


def run_direct(jobs: list[dict], cache: Cache, concurrency: int = 16) -> int:
    """Send jobs concurrently; returns the number that failed (not cached)."""
    return asyncio.run(_run_direct(jobs, cache, concurrency)) if jobs else 0


# ---------------------------------------------------------------- batch

def run_batch(jobs: list[dict], cache: Cache, state_path: Path, chunk: int = 10000, poll_s: int = 30) -> int:
    """Send jobs through the Message Batches API and wait for the results.

    Submitted batch ids are kept in state_path, so an interrupted run picks its batches up again
    instead of paying for them twice. Returns the number of requests that did not succeed."""
    if any("fallbacks" in j["params"] for j in jobs):
        raise ValueError("the Batches API does not accept fallbacks; run these jobs in direct mode")
    client = anthropic.Anthropic(max_retries=6)
    state_path = Path(state_path)
    state = json.loads(state_path.read_text()) if state_path.exists() else {"batches": []}
    by_key = {j["key"]: j for j in jobs}

    # submit what is not already in a submitted, unfinished-or-uncollected batch
    pending_keys = set()
    for b in state["batches"]:
        if not b.get("collected"):
            pending_keys.update(b["keys"])
    to_send = [j for j in jobs if j["key"] not in pending_keys]
    for i in range(0, len(to_send), chunk):
        part = to_send[i:i + chunk]
        batch = client.messages.batches.create(
            requests=[{"custom_id": j["key"], "params": j["params"]} for j in part])
        state["batches"].append({"id": batch.id, "keys": [j["key"] for j in part], "collected": False})
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(state, indent=1))
        print(f"  submitted batch {batch.id} ({len(part)} requests)")

    not_ok = 0
    for b in state["batches"]:
        if b.get("collected"):
            continue
        while True:
            info = client.messages.batches.retrieve(b["id"])
            if info.processing_status == "ended":
                break
            c = info.request_counts
            print(f"  {b['id']}: {info.processing_status}, processing {c.processing}, succeeded {c.succeeded}")
            time.sleep(poll_s)
        for res in client.messages.batches.results(b["id"]):
            job = by_key.get(res.custom_id)
            if res.result.type == "succeeded":
                if job and not cache.get(job["key"]):
                    cache.put(_record(job, res.result.message.to_dict(), "batch", b["id"]))
            else:
                not_ok += 1
                print(f"  {res.result.type}: {job['meta'] if job else res.custom_id}")
        b["collected"] = True
        state_path.write_text(json.dumps(state, indent=1))
    return not_ok
