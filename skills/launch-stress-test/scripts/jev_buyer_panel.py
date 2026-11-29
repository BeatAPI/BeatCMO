#!/usr/bin/env python3
"""Run a virtual buyer panel against BeatAPI `model:jev-1.14` (or `--dry-run` with $0 spend).

Validates every question against the live `model:jev-1.14` schema verified via
`POST https://api.beatapi.io/v1/capabilities/inspect`:
  - `type` strictly in `{"noul", "choice", "score", "box"}`
  - `noul`: calibrated 0-1 probability (`instructions` required)
  - `choice`: categorical pick (`criteria` required dict mapping option keys to definitions)
  - `score`: ordinal rating (`criteria` required list of 1..10 ordered scale labels)
  - `box`: image bounding box (`instructions` required)

IMPORTANT: All outputs are explicitly labeled as SIMULATED BUYER-PANEL SIGNALS — directional
pre-launch stress-test evidence, NEVER actual conversion rates.

Usage:
  python3 jev_buyer_panel.py panel-spec.json --dry-run --out ./campaigns/q4/buyer-panel
  python3 jev_buyer_panel.py panel-spec.json --out ./campaigns/q4/buyer-panel
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

_SCRIPT_DIR = Path(__file__).resolve().parent
for _cand in (_SCRIPT_DIR.parents[1] / "start-here" / "scripts", _SCRIPT_DIR.parents[2] / "_system" / "scripts"):
    if (_cand / "beatapi_env.py").is_file():
        sys.path.insert(0, str(_cand))
        break

try:
    import beatapi_env  # type: ignore
except ImportError:  # pragma: no cover
    beatapi_env = None  # type: ignore

BEATAPI_RUN_URL = "https://api.beatapi.io/v1/capabilities/run"
MODEL_REFERENCE = "model:jev-1.14"
VALID_QUESTION_TYPES = {"noul", "choice", "score", "box"}
SIMULATION_BANNER = (
    "SIMULATED BUYER-PANEL SIGNALS (model:jev-1.14) — "
    "Directional pre-launch stress-test estimates only; NEVER report as actual conversion rates."
)

DEFAULT_QUESTIONS: Dict[str, Dict[str, Any]] = {
    "cta_click": {
        "type": "noul",
        "instructions": "Would this buyer persona click the primary CTA after reading the first screen?",
    },
    "self_serve_pay": {
        "type": "noul",
        "instructions": "Would this buyer persona start or pay for the stated offer without requiring a sales call?",
    },
    "top_objection": {
        "type": "choice",
        "instructions": "Which single objection is most likely to stop this buyer persona from converting today?",
        "criteria": {
            "unclear_value": "Cannot tell what the product concretely does or replaces in the first 5 seconds",
            "price_friction": "Pricing unit, tier jump, or commitment feels risky for current urgency",
            "missing_proof": "Lacks credible benchmarks, named customer proof, or security assurance",
            "switching_cost": "Migration effort or workflow disruption outweighs the promised gain",
            "wrong_fit": "Offer targets a different company stage, stack, or role",
            "none_ready": "No major blocker — persona has enough clarity and proof to proceed",
        },
    },
    "differentiation_clarity": {
        "type": "score",
        "instructions": "How clear and unmistakable is this product's differentiation versus the persona's current workflow alternative?",
        "criteria": [
            "1 - indistinguishable commodity claim",
            "2 - vague AI/automation promise with no concrete mechanism",
            "3 - understandable category fit but interchangeable with peers",
            "4 - clear workflow advantage for this persona",
            "5 - unmistakable category winner with specific proof",
        ],
    },
}


class SchemaValidationError(ValueError):
    pass


def resolve_api_key(root: str = ".") -> str:
    if beatapi_env is not None:
        return beatapi_env.resolve_beatapi_key(root=root)
    val = os.environ.get("BEATAPI_API_KEY", "").strip()
    if val:
        return val
    env_path = Path(root) / ".env"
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


def validate_questions(questions: Dict[str, Any]) -> None:
    if not isinstance(questions, dict) or not questions:
        raise SchemaValidationError("`questions` must be a non-empty JSON object mapping question names to definitions.")

    for q_name, q_def in questions.items():
        if not isinstance(q_name, str) or not q_name.strip():
            raise SchemaValidationError("Question names must be non-empty strings.")
        if not isinstance(q_def, dict):
            raise SchemaValidationError(f"Question '{q_name}' must be an object.")
        extra = set(q_def.keys()) - {"type", "instructions", "criteria"}
        if extra:
            raise SchemaValidationError(f"Question '{q_name}' has unsupported fields {sorted(extra)}; allowed: type, instructions, criteria.")

        q_type = q_def.get("type")
        if q_type not in VALID_QUESTION_TYPES:
            raise SchemaValidationError(
                f"Question '{q_name}' has invalid type {q_type!r}. "
                f"model:jev-1.14 strictly requires one of {sorted(VALID_QUESTION_TYPES)}."
            )

        instructions = q_def.get("instructions")
        criteria = q_def.get("criteria")

        if q_type == "noul":
            if not instructions or (isinstance(instructions, str) and not instructions.strip()):
                raise SchemaValidationError(f"noul question '{q_name}' requires non-empty `instructions`.")
            if criteria is not None:
                if not isinstance(criteria, dict) or set(criteria.keys()) != {"true", "false"}:
                    raise SchemaValidationError(
                        f"noul question '{q_name}' optional `criteria` must be an object with keys 'true' and 'false'."
                    )
        elif q_type == "choice":
            if not isinstance(criteria, dict) or len(criteria) < 2:
                raise SchemaValidationError(
                    f"choice question '{q_name}' requires `criteria` as an object with at least 2 option definitions."
                )
            for opt_k, opt_v in criteria.items():
                if not str(opt_k).strip() or not isinstance(opt_v, str) or not opt_v.strip():
                    raise SchemaValidationError(
                        f"choice question '{q_name}' option '{opt_k}' must have a non-empty string definition."
                    )
        elif q_type == "score":
            if not isinstance(criteria, list) or not (1 <= len(criteria) <= 10):
                raise SchemaValidationError(
                    f"score question '{q_name}' requires `criteria` as an ordered list of 1 to 10 scale label strings."
                )
            for item in criteria:
                if not isinstance(item, str) or not item.strip():
                    raise SchemaValidationError(f"score question '{q_name}' scale labels must be non-empty strings.")
        elif q_type == "box":
            if not instructions or (isinstance(instructions, str) and not instructions.strip()):
                raise SchemaValidationError(f"box question '{q_name}' requires non-empty `instructions`.")


def validate_panel_spec(spec: Dict[str, Any]) -> Tuple[Any, List[Dict[str, Any]], Dict[str, Any], Optional[Dict[str, Any]]]:
    if not isinstance(spec, dict):
        raise SchemaValidationError("Panel spec must be a JSON object.")
    stimulus = spec.get("stimulus")
    if not stimulus or (isinstance(stimulus, str) and not stimulus.strip()):
        raise SchemaValidationError("Panel spec requires non-empty `stimulus` (landing page copy, offer, or pricing table).")

    personas = spec.get("personas")
    if not isinstance(personas, list) or not personas:
        raise SchemaValidationError("Panel spec requires a non-empty `personas` list.")
    normalized_personas: List[Dict[str, Any]] = []
    for idx, p in enumerate(personas, start=1):
        if not isinstance(p, dict) or not str(p.get("name") or p.get("id") or "").strip():
            raise SchemaValidationError(f"Persona #{idx} must be an object with a non-empty `name` or `id`.")
        normalized_personas.append(p)

    questions = spec.get("questions") or DEFAULT_QUESTIONS
    validate_questions(questions)
    assets = spec.get("assets")
    if assets is not None:
        if not isinstance(assets, dict):
            raise SchemaValidationError(
                "Optional `assets` must be a JSON object mapping asset names to "
                '`{"type": "image", "format": "png"|"jpg"|"jpeg", "data_base64": "..."}` objects.'
            )
        for asset_name, asset_val in assets.items():
            if not isinstance(asset_val, dict):
                raise SchemaValidationError(
                    f"Asset '{asset_name}' must be an object with `format` ('png'|'jpg'|'jpeg') and `data_base64` "
                    "(model:jev-1.14 rejects raw URL strings)."
                )
            fmt = str(asset_val.get("format") or "").lower()
            b64 = asset_val.get("data_base64")
            a_type = asset_val.get("type", "image")
            if a_type != "image":
                raise SchemaValidationError(f"Asset '{asset_name}' field `type` must be 'image' if provided.")
            if fmt not in {"png", "jpg", "jpeg"}:
                raise SchemaValidationError(
                    f"Asset '{asset_name}' requires `format` in ('png', 'jpg', 'jpeg'), got {asset_val.get('format')!r}."
                )
            if not isinstance(b64, str) or not b64.strip() or b64.strip().startswith("data:"):
                raise SchemaValidationError(
                    f"Asset '{asset_name}' requires non-empty `data_base64` string without a `data:` URI prefix."
                )
    return stimulus, normalized_personas, questions, assets


def build_persona_payload(
    stimulus: Any,
    persona: Dict[str, Any],
    questions: Dict[str, Any],
    run_slot: str = "",
    assets: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    state = {
        "buyer_persona": persona,
        "stimulus": stimulus,
    }
    input_body: Dict[str, Any] = {
        "state": state,
        "questions": questions,
    }
    if assets:
        input_body["assets"] = assets
    canonical = json.dumps({"input": input_body, "slot": run_slot}, sort_keys=True, ensure_ascii=False)
    idem = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:32]
    return {
        "reference": MODEL_REFERENCE,
        "operation": "start",
        "idempotency_key": idem,
        "input": input_body,
    }


def _extract_answers(resp_doc: Dict[str, Any], question_names: List[str]) -> Dict[str, Any]:
    """Extract JEV answers across BeatAPI response envelopes."""
    candidates = [resp_doc]
    if isinstance(resp_doc.get("data"), dict):
        candidates.insert(0, resp_doc["data"])
        if isinstance(resp_doc["data"].get("output"), dict):
            candidates.insert(0, resp_doc["data"]["output"])
        if isinstance(resp_doc["data"].get("answers"), dict):
            candidates.insert(0, resp_doc["data"]["answers"])
    if isinstance(resp_doc.get("output"), dict):
        candidates.insert(0, resp_doc["output"])
    if isinstance(resp_doc.get("answers"), dict):
        candidates.insert(0, resp_doc["answers"])

    for cand in candidates:
        if isinstance(cand, dict) and any(q in cand for q in question_names):
            return {q: cand.get(q) for q in question_names}
        if isinstance(cand, dict) and isinstance(cand.get("results"), dict):
            res = cand["results"]
            if any(q in res for q in question_names):
                return {q: res.get(q) for q in question_names}
    return {}


def _standalone_safe_urlopen(req, timeout: float = 90.0):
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


def _default_transport(payload: Dict[str, Any], key: str, timeout: float = 90.0) -> Dict[str, Any]:
    req = urllib.request.Request(
        BEATAPI_RUN_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "User-Agent": "BeatCMO/1.0",
        },
    )
    opener = beatapi_env.beatapi_urlopen if beatapi_env is not None else _standalone_safe_urlopen
    with opener(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_jev_with_polling(
    payload: Dict[str, Any],
    key: str,
    transport: Callable[[Dict[str, Any], str, float], Dict[str, Any]] = _default_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
    max_polls: int = 20,
) -> Dict[str, Any]:
    doc = transport(payload, key, 90.0)
    polls = 0
    while polls < max_polls and isinstance(doc, dict):
        data = doc.get("data") if isinstance(doc.get("data"), dict) else {}
        nxt = doc.get("next") if isinstance(doc.get("next"), dict) else {}
        status = str(data.get("status") or doc.get("status") or "").lower()
        task_id = data.get("task_id") or doc.get("task_id") or (nxt.get("input") or {}).get("task_id")
        if status in ("queued", "running", "processing", "pending") and task_id:
            poll_wait = float(doc.get("poll_after_seconds") or data.get("poll_after_seconds") or 2.0)
            sleep_fn(max(0.2, min(poll_wait, 15.0)))
            polls += 1
            doc = transport(
                {"reference": MODEL_REFERENCE, "operation": "status", "task_id": str(task_id)},
                key,
                60.0,
            )
            continue
        break
    if isinstance(doc, dict) and doc.get("error"):
        raise RuntimeError(f"BeatAPI model:jev-1.14 error: {doc['error']}")
    return doc


def _numeric_score(val: Any) -> Optional[float]:
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return float(val)
    if isinstance(val, dict):
        # Official BeatAPI model:jev-1.14 returns `{"noul": 0.68}` for noul and `{"score": 2.4}` for score
        for k in ("noul", "score", "probability", "value", "expected", "mean"):
            if isinstance(val.get(k), (int, float)) and not isinstance(val.get(k), bool):
                return float(val[k])
    if isinstance(val, str):
        s = val.strip()
        try:
            return float(s)
        except ValueError:
            if s and s[0].isdigit():
                try:
                    return float(s.split()[0].rstrip("-:"))
                except ValueError:
                    return None
    return None


def _choice_label(val: Any) -> str:
    if isinstance(val, str):
        return val
    if isinstance(val, dict):
        for k in ("choice", "selected", "top", "label", "value"):
            if isinstance(val.get(k), str):
                return val[k]
        # Argmax over probability distribution dict if returned
        num_items = [(k, float(v)) for k, v in val.items() if isinstance(v, (int, float))]
        if num_items:
            return max(num_items, key=lambda kv: kv[1])[0]
    return str(val) if val is not None else "unknown"


def render_markdown_summary(summary: Dict[str, Any]) -> str:
    lines = [
        "# Virtual Buyer Panel Stress-Test Report",
        "",
        f"> **{SIMULATION_BANNER}**",
        "",
        f"- **Model:** `{summary['model']}` (`{summary['mode']}`)",
        f"- **Personas tested:** {len(summary['personas'])}",
        "",
        "## Per-Persona Simulated Signals",
        "",
        "| Persona | Role / Segment | CTA Click (sim) | Self-Serve Pay (sim) | Top Objection | Differentiation Score |",
        "|---|---|---:|---:|---|---|",
    ]
    for row in summary["personas"]:
        ans = row.get("answers") or {}
        cta = _numeric_score(ans.get("cta_click"))
        pay = _numeric_score(ans.get("self_serve_pay"))
        obj = _choice_label(ans.get("top_objection"))
        diff = ans.get("differentiation_clarity")
        diff_str = f"{_numeric_score(diff):.2f}" if _numeric_score(diff) is not None else str(diff or "—")
        lines.append(
            "| {name} | {seg} | {cta} | {pay} | `{obj}` | {diff} |".format(
                name=row["name"],
                seg=row.get("segment") or row.get("role") or "—",
                cta=f"{cta:.2f}" if cta is not None else "—",
                pay=f"{pay:.2f}" if pay is not None else "—",
                obj=obj,
                diff=diff_str,
            )
        )
    agg = summary.get("aggregates") or {}
    if agg:
        lines.extend(
            [
                "",
                "## Aggregated Directional Summary (Simulated)",
                "",
                f"- **Mean simulated CTA click probability:** {agg.get('mean_cta_click', 'n/a')}",
                f"- **Mean simulated self-serve pay probability:** {agg.get('mean_self_serve_pay', 'n/a')}",
                f"- **Top blocking objection across panel:** `{agg.get('dominant_objection', 'n/a')}`",
            ]
        )
    return "\n".join(lines) + "\n"


def run_panel(
    spec: Dict[str, Any],
    *,
    dry_run: bool = False,
    out_dir: Optional[Path] = None,
    key: Optional[str] = None,
    root: str = ".",
    transport: Callable[[Dict[str, Any], str, float], Dict[str, Any]] = _default_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> Dict[str, Any]:
    stimulus, personas, questions, assets = validate_panel_spec(spec)
    q_names = list(questions.keys())
    payloads = [
        build_persona_payload(stimulus, p, questions, run_slot=str(p.get("id") or p.get("name") or i), assets=assets)
        for i, p in enumerate(personas, start=1)
    ]

    if dry_run:
        result = {
            "disclaimer": SIMULATION_BANNER,
            "mode": "dry-run",
            "model": MODEL_REFERENCE,
            "api_url": BEATAPI_RUN_URL,
            "persona_count": len(personas),
            "requests": payloads,
            "personas": [
                {
                    "name": str(p.get("name") or p.get("id")),
                    "role": p.get("role") or p.get("segment") or "",
                    "answers": {},
                }
                for p in personas
            ],
            "aggregates": {},
        }
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "buyer-panel.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
            (out_dir / "buyer-panel.md").write_text(render_markdown_summary(result), encoding="utf-8")
        return result

    resolved_key = key if key is not None else resolve_api_key(root=root)
    if not resolved_key:
        raise RuntimeError(
            "BEATAPI_API_KEY is not set in process env, .env, or active brand .env. "
            "Pass --dry-run to validate schema and inspect payloads at $0 cost."
        )

    persona_rows = []
    cta_vals: List[float] = []
    pay_vals: List[float] = []
    objection_counts: Dict[str, int] = {}
    valid_personas = 0
    missing_answers = []

    for persona, payload in zip(personas, payloads):
        raw_resp = call_jev_with_polling(payload, resolved_key, transport=transport, sleep_fn=sleep_fn)
        answers = _extract_answers(raw_resp, q_names)
        non_empty = {k: v for k, v in answers.items() if v is not None}
        if non_empty:
            valid_personas += 1
        missing_q = [q for q in q_names if answers.get(q) is None]
        if missing_q:
            missing_answers.append({"persona": str(persona.get("name") or persona.get("id")), "missing": missing_q})
        c_score = _numeric_score(answers.get("cta_click"))
        p_score = _numeric_score(answers.get("self_serve_pay"))
        if c_score is not None:
            cta_vals.append(c_score)
        if p_score is not None:
            pay_vals.append(p_score)
        if "top_objection" in answers and answers["top_objection"] is not None:
            lbl = _choice_label(answers["top_objection"])
            objection_counts[lbl] = objection_counts.get(lbl, 0) + 1

        persona_rows.append(
            {
                "name": str(persona.get("name") or persona.get("id")),
                "role": persona.get("role") or persona.get("segment") or "",
                "answers": answers,
            }
        )

    if valid_personas == 0:
        raise RuntimeError(
            "JEV buyer panel returned 0 valid answers across all personas; "
            "check raw API response shape or question schema before publishing results."
        )

    dominant_obj = max(objection_counts.items(), key=lambda kv: kv[1])[0] if objection_counts else "n/a"
    result = {
        "disclaimer": SIMULATION_BANNER,
        "mode": "live-simulated",
        "model": MODEL_REFERENCE,
        "api_url": BEATAPI_RUN_URL,
        "personas": persona_rows,
        "aggregates": {
            "requested_personas": len(personas),
            "valid_personas": valid_personas,
            "partial": bool(missing_answers),
            "missing_answers": missing_answers,
            "mean_cta_click": round(sum(cta_vals) / len(cta_vals), 3) if cta_vals else None,
            "mean_self_serve_pay": round(sum(pay_vals) / len(pay_vals), 3) if pay_vals else None,
            "objection_distribution": objection_counts,
            "dominant_objection": dominant_obj,
        },
    }
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "buyer-panel.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        (out_dir / "buyer-panel.md").write_text(render_markdown_summary(result), encoding="utf-8")
    return result


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Validate and run a BeatAPI model:jev-1.14 simulated buyer panel.")
    ap.add_argument("spec", nargs="?", default=None, help="Path to panel JSON file containing `stimulus`, `personas`, and optional `questions`")
    ap.add_argument("--input", dest="input_file", default=None, help="Alias for positional spec path")
    ap.add_argument("--dry-run", action="store_true", help="Validate schema and emit exact BeatAPI payloads without spending credits")
    ap.add_argument("--out", "--output", dest="out", default=None, help="Directory (or .json file path) to write buyer-panel.json and buyer-panel.md")
    ap.add_argument("--root", default=".", help="Workspace root for .env / active brand .env resolution")
    args = ap.parse_args(argv)

    spec_path = args.input_file or args.spec
    if not spec_path:
        ap.error("a panel spec file path is required (positional `spec` or `--input <path>`).")

    try:
        spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
        out_dir = None
        if args.out:
            out_cand = Path(args.out)
            out_dir = out_cand.parent if out_cand.suffix.lower() == ".json" else out_cand
        res = run_panel(spec, dry_run=args.dry_run, out_dir=out_dir, root=args.root)
        if args.out and Path(args.out).suffix.lower() == ".json":
            Path(args.out).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    except SchemaValidationError as exc:
        sys.stderr.write(f"Schema validation error: {exc}\n")
        return 2
    except (OSError, ValueError, RuntimeError, urllib.error.URLError) as exc:
        sys.stderr.write(f"Buyer panel failed: {exc}\n")
        return 1

    print(render_markdown_summary(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
