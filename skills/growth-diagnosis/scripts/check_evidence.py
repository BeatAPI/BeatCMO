#!/usr/bin/env python3
"""Verify evidence.json against raw files AND cross-check render-data.json for unregistered metric claims.

Usage:
  python3 check_evidence.py <case-dir>

Gates:
  1. Every cited source file in evidence.json exists under <case-dir>.
  2. Every token/number in an evidence entry appears in its cited source file — and when a JSON source
     contains a list of records (`results` / `items` / `timeline`), multi-token entries (e.g. a keyword
     paired with its volume) must co-occur within the SAME record so cross-row mixups fail.
  3. If `render-data.json` is present in <case-dir>, every numeric metric in `seo.table` volume/difficulty
     cells and `peers[].facts` must be registered in `evidence.json`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def norm(s):
    return re.sub(r"\s+", "", str(s).replace(",", "").replace("\\n", "\n")).lower()


def leaves(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from leaves(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from leaves(v)
    elif obj is not None:
        yield str(obj)


def _extract_record_list(parsed):
    if isinstance(parsed, list) and parsed and all(isinstance(x, dict) for x in parsed):
        return parsed
    if isinstance(parsed, dict):
        cur = parsed
        for _ in range(4):
            for key in ("results", "items", "timeline", "pages"):
                val = cur.get(key)
                if isinstance(val, list) and val and all(isinstance(x, dict) for x in val):
                    return val
            nxt = cur.get("data")
            if isinstance(nxt, dict):
                cur = nxt
            else:
                break
    return None


def load_source(path: Path):
    raw = path.read_text(encoding="utf-8", errors="ignore")
    leaf_set = set()
    records = []
    extra = raw
    if path.suffix == ".json":
        try:
            parsed = json.loads(raw)
            vals = list(leaves(parsed))
            leaf_set = {norm(v) for v in vals}
            extra = raw + "\n" + "\n".join(vals)
            rec_list = _extract_record_list(parsed)
            if rec_list:
                for rec in rec_list:
                    rec_vals = list(leaves(rec))
                    rec_text = norm(json.dumps(rec, ensure_ascii=False) + "\n" + "\n".join(rec_vals))
                    records.append((rec_text, {norm(v) for v in rec_vals}))
        except ValueError:
            pass
    return norm(extra), leaf_set, records


def match_token(token, text, leaf_set):
    nt = norm(token)
    if not nt:
        return False
    if re.fullmatch(r"\d{1,3}", nt):
        if nt in leaf_set:
            return True
        return bool(re.search(r"(?<!\d)" + re.escape(nt) + r"(?!\d)", text))
    return nt in text


def _iter_prose_strings(obj, prefix=""):
    if isinstance(obj, str):
        yield prefix, obj
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from _iter_prose_strings(item, f"{prefix}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("id", "lang", "brand", "domain", "report_date", "evidence_date", "target_keywords", "sources", "table", "facts"):
                continue
            sub = f"{prefix}.{k}" if prefix else str(k)
            yield from _iter_prose_strings(v, sub)


def extract_report_metrics(render_data: dict) -> list[tuple[str, str]]:
    """Collect explicit numeric claims from structured tables, peer chips, and notable narrative metrics."""
    claims: list[tuple[str, str]] = []
    seo_tbl = (render_data.get("seo") or {}).get("table") or {}
    headers = [str(h).lower() for h in (seo_tbl.get("headers") or [])]
    for r_idx, row in enumerate(seo_tbl.get("rows") or [], start=1):
        for c_idx, cell in enumerate(row):
            if c_idx == 0:
                continue
            hdr = headers[c_idx] if c_idx < len(headers) else ""
            # Position/status columns ("Not in top 20", "Top 10") are qualitative ranks unless numeric metric columns
            if any(k in hdr for k in ("position", "rank", "status", "排名", "位置")):
                continue
            s = "" if cell is None else str(cell)
            for m in re.finditer(r"(?:\$\s?\d[\d,.]*|\d[\d,]*%?)", s):
                tok = m.group(0).strip()
                digits = re.sub(r"[^\d]", "", tok)
                if digits:
                    claims.append((f"seo.table row {r_idx} col {c_idx + 1} ({s})", digits))

    for p_idx, peer in enumerate(render_data.get("peers") or [], start=1):
        for k, v in peer.get("facts") or []:
            s = "" if v is None else str(v)
            for m in re.finditer(r"(?:\$\s?\d[\d,.]*|\d[\d,]*%?)", s):
                tok = m.group(0).strip()
                digits = re.sub(r"[^\d]", "", tok)
                if digits and not (len(digits) == 4 and 2015 <= int(digits) <= 2035):
                    claims.append((f"peers[{p_idx - 1}].facts '{k}: {s}'", digits))

    # Also catch large/explicit quantitative claims in narrative conclusions (business lead/headline,
    # verdict, summary, findings, peers narrative). Skip future action targets/retest windows
    # (`actions`, `defer`, `limits`, `business.question`, `business.path_note`).
    biz = render_data.get("business") or {}
    narrative_sections = {
        k: v for k, v in render_data.items()
        if k in ("verdict", "summary", "seo", "social", "peers", "peer_takeaway")
    }
    if isinstance(biz, dict):
        narrative_sections["business"] = {
            k: v for k, v in biz.items()
            if k in ("headline", "lead")
        }
    for where, text in _iter_prose_strings(narrative_sections):
        # Catch percentages (including <100% and decimals such as 47% or 12.5%),
        # multi-currency amounts ($/€/£/¥/₹ >= 2 digits or with decimals), and >=4-digit/comma counts.
        for m in re.finditer(
            r"(?:[\$€£¥₹]\s?\d[\d,.]*|(?<!\d)\d+(?:\.\d+)?%|(?<!\d)\d{1,3}(?:,\d{3})+(?!\d)|(?<!\d)\d{5,}(?!\d))",
            text,
        ):
            tok = m.group(0).strip()
            num_tok = re.sub(r"[^\d.]", "", tok).strip(".")
            digits_only = re.sub(r"[^\d]", "", tok)
            if not num_tok:
                continue
            # Ignore standalone 4-digit years (2015-2035) and single-digit/trivial currency markers like "$0"
            if len(digits_only) == 4 and "." not in num_tok and 2015 <= int(digits_only) <= 2035 and not tok.endswith("%") and tok[0] not in "$€£¥₹":
                continue
            if tok[0] in "$€£¥₹" and len(digits_only) < 2 and "." not in num_tok:
                continue
            claims.append((f"{where} ({tok})", num_tok))
    return claims


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 check_evidence.py <case-dir>")
    case = Path(sys.argv[1])
    ev_path = case / "evidence.json"
    if not ev_path.is_file():
        print("FAIL: evidence.json is missing")
        sys.exit(1)

    ev = json.loads(ev_path.read_text(encoding="utf-8"))
    rows = ev if isinstance(ev, list) else ev.get("evidence", [])
    if not isinstance(rows, list) or not rows:
        print("FAIL: evidence.json is empty or invalid")
        sys.exit(1)

    bad = 0
    registered_digits = set()
    registered_norm_tokens = set()

    for e in rows:
        raw_src = e.get("source") or e.get("raw_file") or ""
        srcs = [s.strip() for s in str(raw_src).split(";") if s.strip()]
        nums = e.get("numbers")
        if not nums and e.get("value") is not None:
            nums = [e["value"]] if not isinstance(e["value"], list) else e["value"]
        nums = nums or []
        if not srcs or not nums:
            print(f"FAIL {e.get('id')}: missing source/raw_file or numbers/value")
            bad += 1
            continue

        for n in nums:
            registered_norm_tokens.add(norm(n))
            cleaned_n = str(n).replace(",", "")
            for d_match in re.findall(r"\d+(?:\.\d+)?", cleaned_n):
                registered_digits.add(d_match)
            for d_match in re.findall(r"\d+", cleaned_n):
                registered_digits.add(d_match)

        loaded = []
        case_root = case.resolve()
        for s in srcs:
            p = (case_root / s).resolve()
            try:
                p.relative_to(case_root)
            except ValueError:
                print(f"FAIL {e.get('id')}: source path escapes case directory: {s}")
                bad += 1
                break
            if not p.exists():
                print(f"FAIL {e.get('id')}: missing source file {s}")
                bad += 1
                break
            loaded.append((s, *load_source(p)))
        else:
            miss = [n for n in nums if not any(match_token(n, t, ls) for _, t, ls, _ in loaded)]
            if miss:
                print(f"FAIL {e.get('id')}: tokens {miss} not found in {srcs}")
                bad += 1
                continue

            # Record-level co-occurrence check when a single list-structured JSON source is cited with >=2 tokens
            if len(srcs) == 1 and len(nums) >= 2 and loaded[0][3]:
                records = loaded[0][3]
                same_record = any(
                    all(match_token(n, rec_t, rec_ls) for n in nums)
                    for rec_t, rec_ls in records
                )
                if not same_record:
                    print(
                        f"FAIL {e.get('id')}: tokens {nums} appear in {srcs[0]} but NOT in the same record"
                    )
                    bad += 1
                    continue

            print(f"OK   {e.get('id')}")

    # Cross-check structured metrics in render-data.json against registered evidence
    rd_path = case / "render-data.json"
    if rd_path.is_file():
        rd = json.loads(rd_path.read_text(encoding="utf-8"))
        for where, digits in extract_report_metrics(rd):
            if digits not in registered_digits and digits not in registered_norm_tokens:
                print(f"FAIL unregistered metric '{digits}' in render-data.json ({where}) — add provenance to evidence.json")
                bad += 1

    if bad:
        print(f"\n{bad} evidence check(s) failed")
        sys.exit(1)
    print("\nOK: all evidence.json entries and structured report metrics verified")


if __name__ == "__main__":
    main()
