"""Model calls. Every call is recorded and cached (METHODS.md section 4).

A call is identified by a fingerprint (sha256) of its full request parameters plus a repeat number.
The cache is a JSON Lines file; re-running replays from it and calls no model. A call that errors is
not cached, so the next run tries it again. The cache holds the full requests and responses and is kept
by the author, not in the repository; write_log() writes the public trace of it (one row per call, with
its fingerprint), from which any call can be asked for.

Two ways to send what is not cached:
  - direct: many calls at once from here (for small runs and tests)
  - batch:  the provider's batch API (half price; for full runs)

Two providers: models named gpt-* go to OpenAI, all others to Anthropic. The OpenAI key is read from
OPENAI_API_KEY or, on a Mac, from the Keychain item "openai-evidence-blob". It is never printed or stored.
"""

import asyncio
import base64
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import anthropic
import openai

# $ per million tokens (input, output), list prices as of Dec 2026. Used only for cost estimates.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-haiku-4-5-20251001": (1.00, 5.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
    "claude-opus-5-6": (4.00, 20.00),
    "claude-fable-5-2": (8.00, 40.00),
    "gpt-6-luna": (0.10, 0.50),
    "gpt-6.3-astra": (8.00, 40.00),
}
CALL_TIMEOUT = 180  # seconds before a direct call is given up and tried again
FALLBACK_BETA = "server-side-fallback-2026-07-01"


def is_openai(params: dict) -> bool:
    return params["model"].startswith("gpt-")


def openai_client(cls):
    key = os.environ.get("OPENAI_API_KEY")
    if not key and sys.platform == "darwin":
        key = subprocess.run(["security", "find-generic-password", "-s", "openai-evidence-blob", "-w"],
                             capture_output=True, text=True).stdout.strip()
    if not key:
        raise SystemExit("No OpenAI key found: set OPENAI_API_KEY or save it in the Keychain (openai-evidence-blob).")
    return cls(api_key=key, max_retries=6)


def build_params(model: str, system: str, user: str, schema: dict, effort: str,
                 max_tokens: int = 8000, fallbacks: str | None = None) -> dict:
    if is_openai({"model": model}):
        return {
            "model": model,
            "max_output_tokens": max_tokens,
            "instructions": system,
            "input": user,
            "reasoning": {"effort": effort},
            "text": {"format": {"type": "json_schema", "name": "answer", "strict": True, "schema": schema}},
            "store": False,
        }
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


# ---------------------------------------------------------------- PDFs

PDFS: dict[str, tuple[Path, int]] = {}  # hash of a file -> where it is and its number of pages
PDF_PAGE_TOKENS = 4500                  # text and image of one page, for the cost estimate


def add_pdf(path: Path, pages: int) -> str:
    """Make a PDF known, so that a call can refer to it by its hash."""
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    PDFS[digest] = (Path(path), pages)
    return digest


def pdf_params(params: dict, digest: str) -> dict:
    """The same call with a PDF before the message. Only the hash is in the parameters, so neither the fingerprint nor the
    cache holds the file; it is put in when the call is sent."""
    p = dict(params)
    if is_openai(p):
        p["input"] = [{"role": "user", "content": [{"type": "pdf", "sha256": digest},
                                                   {"type": "input_text", "text": p["input"]}]}]
    else:
        p["messages"] = [{"role": "user", "content": [{"type": "pdf", "sha256": digest},
                                                      {"type": "text", "text": p["messages"][0]["content"]}]}]
    return p


def sendable(params: dict) -> dict:
    """The parameters as the provider gets them, with the file in place of its hash."""
    where = "input" if is_openai(params) else "messages"
    if not isinstance(params[where], list) or not isinstance(params[where][0]["content"], list):
        return params

    def block(b):
        if b["type"] != "pdf":
            return b
        data = Path(PDFS[b["sha256"]][0]).read_bytes()
        if hashlib.sha256(data).hexdigest() != b["sha256"]:
            raise SystemExit(f"{PDFS[b['sha256']][0]} has changed since the call was made")
        text = base64.standard_b64encode(data).decode("ascii")
        if is_openai(params):
            return {"type": "input_file", "filename": "paper.pdf", "file_data": f"data:application/pdf;base64,{text}"}
        return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": text}}

    return {**params, where: [{**m, "content": [block(b) for b in m["content"]]} for m in params[where]]}


def _size(content) -> tuple[int, int]:
    """Characters of text and pages of PDF in a message."""
    if isinstance(content, str):
        return len(content), 0
    return (sum(len(b.get("text", "")) for b in content),
            sum(PDFS[b["sha256"]][1] for b in content if b["type"] == "pdf"))


def actual_cost(rec: dict) -> float:
    """What a cached call cost, by the list prices above."""
    u, (pin, pout) = rec.get("usage") or {}, PRICES.get(rec["params"]["model"], (float("nan"), float("nan")))
    return ((u.get("input_tokens") or 0) * pin + (u.get("output_tokens") or 0) * pout) / 1e6 * (0.5 if rec["mode"] == "batch" else 1)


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


def write_log(cache: "Cache", jobs: list[dict], path: Path, keep: bool = False) -> None:
    """Public trace of the cache: one row per call (fingerprint, time, model, outcome, tokens, what it was for),
    plus the sha256 of the cache file it came from. With keep, rows already in the file for other calls stay."""
    import csv
    digest = hashlib.sha256(cache.path.read_bytes()).hexdigest() if cache.path.exists() else ""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["key", "created", "mode", "batch_id", "model", "served_model", "effort", "repeat", "stop_reason",
              "input_tokens", "output_tokens", "meta", "cache_file", "cache_sha256"]
    old = []
    if keep and path.exists():
        now = {j["key"] for j in jobs if cache.get(j["key"])}
        with path.open(encoding="utf-8") as f:
            old = [r for r in csv.DictReader(f) if r["key"] not in now]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(old)
        for j in jobs:
            rec = cache.get(j["key"])
            if not rec:
                continue
            u = rec.get("usage") or {}
            w.writerow({"key": rec["key"], "created": rec["created"], "mode": rec["mode"], "batch_id": rec["batch_id"],
                        "model": rec["params"]["model"], "served_model": rec["served_model"],
                        "effort": (rec["params"].get("output_config") or rec["params"].get("reasoning")).get("effort"), "repeat": rec["repeat"],
                        "stop_reason": rec["stop_reason"], "input_tokens": u.get("input_tokens"),
                        "output_tokens": u.get("output_tokens"),
                        "meta": json.dumps(rec["meta"], ensure_ascii=False, sort_keys=True),
                        "cache_file": cache.path.name, "cache_sha256": digest})


def _record(job: dict, msg: dict, mode: str, batch_id: str | None = None) -> dict:
    parsed = None
    if is_openai(job["params"]):
        parts = [c for o in msg.get("output", []) if o.get("type") == "message" for c in o.get("content", [])]
        details = msg.get("incomplete_details")
        if any(c.get("type") == "refusal" for c in parts):
            stop = "refusal"
        else:
            stop = msg.get("status") if not details else details.get("reason")  # completed, max_output_tokens, ...
        usable = stop == "completed"
        text = next((c.get("text") for c in parts if c.get("type") == "output_text"), None)
    else:
        details = msg.get("stop_details")
        stop = msg.get("stop_reason")
        usable = stop not in ("refusal", "max_tokens", "schema_enforcement_failed")
        text = next((b.get("text") for b in msg.get("content", []) if b.get("type") == "text"), None)
    if usable:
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
        "stop_details": details,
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
        if is_openai(p):
            sizes = [_size(p["input"])] if isinstance(p["input"], str) else [_size(m["content"]) for m in p["input"]]
            chars = len(p["instructions"]) + len(json.dumps(p["text"]))
        else:
            sizes = [_size(m["content"]) for m in p["messages"]]
            chars = len(p["system"]) + len(json.dumps(p["output_config"]))
        chars += sum(c for c, _ in sizes)
        tin, tout = chars / 3.5 + PDF_PAGE_TOKENS * sum(n for _, n in sizes), out_tokens
        pin, pout = PRICES.get(p["model"], (float("nan"), float("nan")))
        cost = (tin * pin + tout * pout) / 1e6 * (0.5 if batch else 1.0)
        acc = by_model.setdefault(p["model"], [0, 0.0])
        acc[0] += 1
        acc[1] += cost
    return sum(v[1] for v in by_model.values()), by_model


# ---------------------------------------------------------------- direct

async def _run_direct(jobs: list[dict], cache: Cache, concurrency: int, timeout: int) -> int:
    client = oai = None
    if any(not is_openai(j["params"]) for j in jobs):
        client = anthropic.AsyncAnthropic(max_retries=6, timeout=timeout)
    if any(is_openai(j["params"]) for j in jobs):
        oai = openai_client(openai.AsyncOpenAI).with_options(timeout=timeout)
    sem = asyncio.Semaphore(concurrency)
    done = failed = 0

    async def one(job):
        nonlocal done, failed
        async with sem:
            p = dict(sendable(job["params"]))
            try:
                if is_openai(p):
                    msg = await oai.responses.create(**p)
                elif "betas" in p:
                    msg = await client.beta.messages.create(**p)
                else:
                    msg = await client.messages.create(**p)
            except (anthropic.APIStatusError, anthropic.APIConnectionError,
                    openai.APIStatusError, openai.APIConnectionError) as e:
                failed += 1
                print(f"  error ({type(e).__name__}) on {job['meta']}: {getattr(e, 'message', e)}")
                return
            cache.put(_record(job, msg.to_dict(), "direct"))
            done += 1
            if done % 50 == 0:
                print(f"  {done}/{len(jobs)} done")

    await asyncio.gather(*(one(j) for j in jobs))
    return failed


def run_direct(jobs: list[dict], cache: Cache, concurrency: int = 16, timeout: int = CALL_TIMEOUT) -> int:
    """Send jobs concurrently; returns the number that failed (not cached)."""
    return asyncio.run(_run_direct(jobs, cache, concurrency, timeout)) if jobs else 0


# ---------------------------------------------------------------- batch

class _AnthropicBatches:
    def __init__(self):
        self.client = anthropic.Anthropic(max_retries=6)

    def submit(self, jobs):
        return self.client.messages.batches.create(
            requests=[{"custom_id": j["key"], "params": sendable(j["params"])} for j in jobs]).id

    def progress(self, batch_id):
        """None when finished, otherwise a line about how far it is."""
        b = self.client.messages.batches.retrieve(batch_id)
        c = b.request_counts
        return None if b.processing_status == "ended" else f"processing {c.processing}, succeeded {c.succeeded}"

    def results(self, batch_id):
        """(key, message or None, what went wrong) for each request."""
        for res in self.client.messages.batches.results(batch_id):
            ok = res.result.type == "succeeded"
            yield res.custom_id, res.result.message.to_dict() if ok else None, res.result.type


class _OpenAIBatches:
    def __init__(self):
        self.client = openai_client(openai.OpenAI)

    def submit(self, jobs):
        lines = "\n".join(json.dumps({"custom_id": j["key"], "method": "POST", "url": "/v1/responses",
                                      "body": sendable(j["params"])}, ensure_ascii=False) for j in jobs)
        f = self.client.files.create(file=("batch.jsonl", lines.encode("utf-8")), purpose="batch")
        return self.client.batches.create(input_file_id=f.id, endpoint="/v1/responses", completion_window="24h").id

    def progress(self, batch_id):
        b = self.client.batches.retrieve(batch_id)
        if b.status in ("completed", "failed", "expired", "cancelled"):
            return None
        c = b.request_counts
        return f"{b.status}, succeeded {c.completed} of {c.total}" if c else b.status

    def results(self, batch_id):
        b = self.client.batches.retrieve(batch_id)
        if b.status == "failed":
            why = "; ".join(e.message or "" for e in (b.errors.data or [])) if b.errors else "no reason given"
            print(f"  {batch_id} failed: {why}")
        for file_id in (b.output_file_id, b.error_file_id):
            if not file_id:
                continue
            for line in self.client.files.content(file_id).text.splitlines():
                if line.strip():
                    r = json.loads(line)
                    resp = r.get("response") or {}
                    ok = resp.get("status_code") == 200
                    err = r.get("error") or (resp.get("body") or {}).get("error") or {}
                    yield r["custom_id"], resp["body"] if ok else None, err.get("message") or "error"


MAX_BATCH_BYTES = 90_000_000  # of PDFs, before encoding; both providers have a limit on the size of a batch


def _parts(jobs: list[dict], chunk: int) -> list[list[dict]]:
    """The jobs in batches of at most `chunk` calls and MAX_BATCH_BYTES of PDFs."""
    parts, size = [], 0
    for j in jobs:
        p = j["params"]
        content = [b for m in p.get("messages") or p.get("input") or [] if isinstance(m, dict) and isinstance(m["content"], list) for b in m["content"]]
        own = sum(PDFS[b["sha256"]][0].stat().st_size for b in content if b["type"] == "pdf")
        if not parts or len(parts[-1]) >= chunk or size + own > MAX_BATCH_BYTES:
            parts.append([])
            size = 0
        parts[-1].append(j)
        size += own
    return parts


BATCHES = {"anthropic": _AnthropicBatches, "openai": _OpenAIBatches}


def run_batch(jobs: list[dict], cache: Cache, state_path: Path, chunk: int = 10000, poll_s: int = 30) -> int:
    """Send jobs through the providers' batch APIs and wait for the results.

    Submitted batch ids are kept in state_path, so an interrupted run picks its batches up again
    instead of paying for them twice. Returns the number of jobs left without an answer."""
    if any("fallbacks" in j["params"] for j in jobs):
        raise ValueError("the Batches API does not accept fallbacks; run these jobs in direct mode")
    apis = {}

    def api(name):
        if name not in apis:
            apis[name] = BATCHES[name]()
        return apis[name]

    state_path = Path(state_path)
    state = json.loads(state_path.read_text()) if state_path.exists() else {"batches": []}
    by_key = {j["key"]: j for j in jobs}

    # submit what is not already in a submitted, uncollected batch; one model per batch
    pending_keys = set()
    for b in state["batches"]:
        if not b.get("collected"):
            pending_keys.update(b["keys"])
    by_model: dict[str, list[dict]] = {}
    for j in jobs:
        if j["key"] not in pending_keys:
            by_model.setdefault(j["params"]["model"], []).append(j)
    for model, to_send in by_model.items():
        name = "openai" if is_openai({"model": model}) else "anthropic"
        for part in _parts(to_send, chunk):
            batch_id = api(name).submit(part)
            state["batches"].append({"id": batch_id, "provider": name, "keys": [j["key"] for j in part],
                                     "collected": False})
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(json.dumps(state, indent=1))
            print(f"  submitted batch {batch_id} ({model}, {len(part)} requests)", flush=True)

    for b in state["batches"]:
        # a batch with none of these jobs belongs to another run that shares the cache; that run collects it
        if b.get("collected") or not any(k in by_key for k in b["keys"]):
            continue
        a = api(b.get("provider", "anthropic"))
        while (progress := a.progress(b["id"])) is not None:
            print(f"  {b['id']}: {progress}", flush=True)
            time.sleep(poll_s)
        for key, msg, problem in a.results(b["id"]):
            job = by_key.get(key)
            if msg is None:
                print(f"  {problem}: {job['meta'] if job else key}")
            elif job and not cache.get(key):
                cache.put(_record(job, msg, "batch", b["id"]))
        b["collected"] = True
        state_path.write_text(json.dumps(state, indent=1))
    return sum(1 for j in jobs if not cache.get(j["key"]))
