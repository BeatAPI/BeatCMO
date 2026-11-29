#!/usr/bin/env python3
"""Call one BeatAPI capability (sync 200 or async 201 with polling), save the terminal response, and append a call log line.

Usage:
  python3 beatapi_call.py <reference> '<json_input>' <output_path> [--task-key KEY] [--timeout SECS] [--max-polls N]

Security & Reliability:
  - Production origin is locked to https://api.beatapi.io (no env var origin redirection).
  - Resolves BEATAPI_API_KEY from process env, project `.env`, or active brand `.env`; never prints or writes the key.
  - Supports deterministic `--task-key` (or hashes reference + canonical input + resolved output target) so retries never double-charge and distinct runs on the same day never collide.
  - Handles BOTH HTTP 200 (sync) and HTTP 201 / non-terminal task states (`queued`, `running`, `processing`, `pending` or `next.operation == "status"`), polling `operation: "status"` until `succeeded` or `failed`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

_SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
for _cand in (_SCRIPT_DIR.parents[1] / "start-here" / "scripts", _SCRIPT_DIR.parents[2] / "_system" / "scripts"):
    if (_cand / "beatapi_env.py").is_file():
        sys.path.insert(0, str(_cand))
        break

try:
    import beatapi_env  # type: ignore
except ImportError:  # pragma: no cover
    beatapi_env = None  # type: ignore

ORIGIN = "https://api.beatapi.io"
RUN_URL = ORIGIN + "/v1/capabilities/run"

PENDING_STATUSES = {"queued", "running", "processing", "pending", "starting", "in_progress"}
SUCCESS_STATUSES = {"succeeded", "completed", "ready", "done", "ok"}
FAILURE_STATUSES = {"failed", "error", "canceled", "cancelled", "expired", "timed_out"}


def resolve_key(root: str = ".") -> str:
    if beatapi_env is not None:
        return beatapi_env.resolve_beatapi_key(root=root)
    val = os.environ.get("BEATAPI_API_KEY", "").strip()
    if val:
        return val
    env_path = pathlib.Path(root) / ".env"
    if env_path.is_file():
        for raw_line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if line.startswith("export "):
                line = line[7:].lstrip()
            if line.startswith("BEATAPI_API_KEY="):
                parsed = line.split("=", 1)[1].strip().strip("'\"")
                if parsed:
                    return parsed
    return ""


def find(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for val in obj.values():
            found = find(val, key)
            if found is not None:
                return found
    return None


def make_idempotency_key(ref: str, inp: object, out_path: pathlib.Path, task_key: str | None = None) -> str:
    canonical_in = json.dumps(inp, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    slot = task_key.strip() if task_key and task_key.strip() else str(out_path.resolve())
    seed = f"{ref}|{canonical_in}|{slot}"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:32]


def _extract_status_and_task(doc: dict) -> tuple[str | None, str | None, float]:
    if not isinstance(doc, dict):
        return None, None, 3.0
    data = doc.get("data") if isinstance(doc.get("data"), dict) else {}
    nxt = doc.get("next") if isinstance(doc.get("next"), dict) else {}

    raw_status = data.get("status") or doc.get("status")
    status = str(raw_status).strip().lower() if isinstance(raw_status, str) and raw_status.strip() else None

    task_id = (
        data.get("task_id")
        or doc.get("task_id")
        or (nxt.get("input") or {}).get("task_id")
        or (nxt.get("body") or {}).get("task_id")
        or (data.get("id") if status in PENDING_STATUSES | SUCCESS_STATUSES | FAILURE_STATUSES else None)
    )
    task_id_str = str(task_id).strip() if task_id else None

    poll_hint = (
        doc.get("poll_after_seconds")
        or data.get("poll_after_seconds")
        or nxt.get("poll_after_seconds")
        or 3.0
    )
    try:
        poll_secs = max(0.2, min(float(poll_hint), 30.0))
    except (TypeError, ValueError):
        poll_secs = 3.0

    if status is None and nxt.get("operation") == "status" and task_id_str:
        status = "queued"
    return status, task_id_str, poll_secs


def _post_json(payload: dict, key: str, timeout: float, urlopen, sleep_fn=time.sleep) -> tuple[int, bytes]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        RUN_URL,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + key,
            "User-Agent": "BeatCMO/1.0",
        },
    )
    try:
        with urlopen(req, timeout=timeout) as resp:
            status_code = getattr(resp, "status", None) or resp.getcode()
            return int(status_code), resp.read()
    except urllib.error.HTTPError as err:
        return int(err.code), err.read()


def _standalone_safe_urlopen(req, timeout: float = 90.0):
    """Fallback redirect-safe opener when beatapi_call.py runs standalone without beatapi_env.py."""
    import urllib.parse
    class _NoCrossOriginRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, r, fp, code, msg, headers, newurl):
            nxt = urllib.parse.urlsplit(urllib.parse.urljoin(r.full_url, newurl))
            if nxt.scheme != "https" or nxt.netloc.lower() != "api.beatapi.io":
                raise urllib.error.HTTPError(r.full_url, code, f"Refused cross-origin redirect to {nxt.scheme}://{nxt.netloc}", headers, fp)
            return super().redirect_request(r, fp, code, msg, headers, newurl)
    url = req.full_url if isinstance(req, urllib.request.Request) else str(req)
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https" or p.netloc.lower() != "api.beatapi.io":
        raise ValueError(f"Refusing to send BeatAPI credentials to non-official origin: {url}")
    return urllib.request.build_opener(_NoCrossOriginRedirect()).open(req, timeout=timeout)


def _default_urlopen(req, timeout: float = 90.0):
    if beatapi_env is not None:
        return beatapi_env.beatapi_urlopen(req, timeout=timeout)
    return _standalone_safe_urlopen(req, timeout=timeout)


def run_capability(
    ref: str,
    inp: object,
    out_path: pathlib.Path,
    key: str,
    *,
    task_key: str | None = None,
    timeout: float = 300.0,
    max_polls: int = 80,
    urlopen=_default_urlopen,
    sleep_fn=time.sleep,
) -> tuple[int, dict]:
    idem = make_idempotency_key(ref, inp, out_path, task_key=task_key)
    start_payload = {
        "reference": ref,
        "operation": "start",
        "input": inp,
        "view": "full",
        "idempotency_key": idem,
    }
    t0 = time.time()
    code, raw = _post_json(start_payload, key, min(180.0, timeout), urlopen)
    json_ok = True
    try:
        parsed = json.loads(raw.decode("utf-8", "replace"))
        if isinstance(parsed, dict):
            doc = parsed
        else:
            doc = {}
            json_ok = False
    except ValueError:
        doc = {}
        json_ok = False

    polls = 0
    status, task_id, poll_secs = _extract_status_and_task(doc)

    # Poll async tasks (HTTP 201 or 200 with pending status / next.operation == "status")
    while json_ok and code in (200, 201) and task_id and (status in PENDING_STATUSES or (code == 201 and status not in SUCCESS_STATUSES | FAILURE_STATUSES)):
        if polls >= max_polls or (time.time() - t0) >= timeout:
            break
        sleep_fn(poll_secs)
        polls += 1
        poll_payload = {
            "reference": ref,
            "operation": "status",
            "task_id": task_id,
            "view": "full",
        }
        code, raw = _post_json(poll_payload, key, min(120.0, timeout), urlopen)
        try:
            parsed = json.loads(raw.decode("utf-8", "replace"))
            if isinstance(parsed, dict):
                doc = parsed
            else:
                doc = {}
                json_ok = False
        except ValueError:
            doc = {}
            json_ok = False
        status, next_tid, poll_secs = _extract_status_and_task(doc)
        if next_tid:
            task_id = next_tid
        if status in SUCCESS_STATUSES or status in FAILURE_STATUSES:
            break

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(raw)

    ok = (
        json_ok
        and bool(doc)
        and code in (200, 201)
        and not doc.get("error")
        and status not in FAILURE_STATUSES
        and status not in PENDING_STATUSES
    )
    # HTTP 201 must carry either terminal success status or a non-empty payload/data object
    if code == 201 and (
        (task_id and status not in SUCCESS_STATUSES)
        or (not task_id and status not in SUCCESS_STATUSES and not doc.get("data"))
    ):
        ok = False

    log = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "reference": ref,
        "input": inp,
        "idempotency_key": idem,
        "http": code,
        "task_id": task_id,
        "status": status or ("succeeded" if ok else "failed"),
        "polls": polls,
        "request_id": find(doc, "request_id"),
        "usage": find(doc, "usage"),
        "has_data": find(doc, "has_data"),
        "error": (doc.get("error") or {}).get("code") if isinstance(doc.get("error"), dict) else None,
        "file": out_path.name,
        "secs": round(time.time() - t0, 2),
    }
    with open(out_path.parent / "_calls.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(log, ensure_ascii=False) + "\n")
    return (0 if ok else 1), log


def main(argv: list[str] | None = None, urlopen=_default_urlopen, sleep_fn=time.sleep, root: str = ".") -> int:
    ap = argparse.ArgumentParser(description="Call one BeatAPI capability (sync or async) and save the raw response.")
    ap.add_argument("reference", help="BeatAPI capability reference, e.g. data:seo.site_traffic or data:web.research")
    ap.add_argument("json_input", help="JSON input object string")
    ap.add_argument("output_path", help="Destination path for saved JSON response")
    ap.add_argument("--task-key", default=None, help="Explicit logical task key for deterministic idempotency")
    ap.add_argument("--timeout", type=float, default=300.0, help="Max total seconds including async polling (default 300)")
    ap.add_argument("--max-polls", type=int, default=80, help="Max status poll attempts for async tasks (default 80)")
    args = ap.parse_args(argv)

    try:
        inp = json.loads(args.json_input)
    except ValueError as exc:
        sys.stderr.write(f"Invalid JSON input: {exc}\n")
        return 2

    key = resolve_key(root=root)
    if not key:
        sys.stderr.write("BEATAPI_API_KEY is not set in process env, .env, or active brand .env.\n")
        return 1

    exit_code, log = run_capability(
        args.reference,
        inp,
        pathlib.Path(args.output_path),
        key,
        task_key=args.task_key,
        timeout=args.timeout,
        max_polls=args.max_polls,
        urlopen=urlopen,
        sleep_fn=sleep_fn,
    )
    print(json.dumps(log, ensure_ascii=False)[:500])
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
