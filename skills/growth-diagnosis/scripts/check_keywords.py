#!/usr/bin/env python3
"""Verify every target keyword has its own raw SERP file, appears verbatim, and matches raw search volume.

Usage:
  python3 check_keywords.py <case-dir>

Gates:
  1. Every keyword in target_keywords (and referenced from seo_keyword_overview*.json) has a non-empty raw/web_search_<slug>.json
     (unwrapping top-level `results`, nested `data.results`, and BeatAPI MCP `preview` `items`).
  2. Every target_keyword appears verbatim in visible report content.
  3. Every seo.table row containing a search volume number preserves an exact target query AND its reported
     search volume matches THAT specific keyword's `search_volume` in `seo_keyword_overview*.json`.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path


def slug(k):
    k_norm = unicodedata.normalize("NFKC", str(k)).strip().lower()
    ascii_part = re.sub(r"[^a-z0-9]+", "_", k_norm).strip("_")
    if ascii_part and all(ord(c) < 128 for c in k_norm):
        return ascii_part
    prefix = re.sub(r"[^\w]+", "_", k_norm, flags=re.U).strip("_")[:24]
    return f"{prefix}_{hashlib.sha1(k_norm.encode('utf-8')).hexdigest()[:8]}"


def legacy_slug(k):
    return re.sub(r"[^a-z0-9]+", "_", str(k).lower()).strip("_")


def normalize_kw_list(items):
    out = []
    for item in items or []:
        if isinstance(item, dict) and item.get("keyword"):
            out.append(str(item["keyword"]).strip().lower())
        elif isinstance(item, str) and item.strip():
            out.append(item.strip().lower())
    return out


def unwrap_records(doc):
    """Unwrap BeatAPI full (`results` / `data.results`) and MCP preview (`items` / `data.items`) lists."""
    if isinstance(doc, list):
        return [x for x in doc if isinstance(x, dict)]
    if not isinstance(doc, dict):
        return []
    cur = doc
    for _ in range(4):
        for key in ("results", "items"):
            val = cur.get(key)
            if isinstance(val, list):
                return [x for x in val if isinstance(x, dict)]
        nxt = cur.get("data")
        if isinstance(nxt, dict):
            cur = nxt
        elif isinstance(nxt, list):
            return [x for x in nxt if isinstance(x, dict)]
        else:
            break
    return []


def _find_volume_col_index(headers):
    for idx, h in enumerate(headers or []):
        h_low = str(h).lower()
        if any(tok in h_low for tok in ("volume", "搜索量", "月搜")):
            return idx
    return None


def _parse_ints(cell_str):
    text = str(cell_str)
    vals = []
    # Match shorthand magnitudes like 1.6K / 12k / 2.4M / 1.2万 / 3亿 first
    for m in re.finditer(r"(?<![A-Za-z0-9.])(\d+(?:\.\d+)?)\s*([kKmM])\b", text):
        num = float(m.group(1))
        mult = 1000 if m.group(2).lower() == "k" else 1000000
        vals.append(int(round(num * mult)))
    for m in re.finditer(r"(?<![0-9.])(\d+(?:\.\d+)?)\s*([万亿])", text):
        num = float(m.group(1))
        mult = 10000 if m.group(2) == "万" else 100000000
        vals.append(int(round(num * mult)))
    # Strip already-parsed shorthand tokens so "1.6K" / "1.2万" don't double-parse as plain ints
    cleaned = re.sub(r"(?<![A-Za-z0-9.])\d+(?:\.\d+)?\s*[kKmM]\b", " ", text)
    cleaned = re.sub(r"(?<![0-9.])\d+(?:\.\d+)?\s*[万亿]", " ", cleaned)
    for n in re.findall(r"(?<!\.)\b\d[\d,]*\b(?!\.)", cleaned):
        vals.append(int(n.replace(",", "")))
    return vals


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 check_keywords.py <case-dir>")
    case = Path(sys.argv[1])
    raw = case / "raw"
    d = json.loads((case / "render-data.json").read_text(encoding="utf-8"))
    body_text = json.dumps(
        {k: v for k, v in d.items() if k not in ("sources", "target_keywords")},
        ensure_ascii=False,
    ).lower()

    target_kws = set(normalize_kw_list(d.get("target_keywords")))
    if not target_kws:
        print("FAIL: render-data.json is missing target_keywords")
        sys.exit(1)

    kw_volumes = {}
    kws = set(target_kws)
    for f in sorted(raw.glob("seo_keyword_overview*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        for r in unwrap_records(doc):
            k = str(r.get("keyword") or "").strip().lower()
            if not k:
                continue
            vol = r.get("search_volume")
            if vol is None:
                vol = r.get("volume")
            if isinstance(vol, (int, float)) and not isinstance(vol, bool):
                kw_volumes[k] = int(vol)
            if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", body_text):
                kws.add(k)

    problems = []
    for k in sorted(kws):
        cand = [raw / f"web_search_{slug(k)}.json"]
        ls = legacy_slug(k)
        if ls and ls != slug(k):
            cand.append(raw / f"web_search_{ls}.json")
        ok = any(p.exists() and len(unwrap_records(json.loads(p.read_text(encoding="utf-8")))) > 0 for p in cand)
        print(("OK   " if ok else "MISS ") + k + ("" if ok else f"  -> needs {cand[0].name}"))
        if not ok:
            problems.append(f"missing SERP sample for keyword: {k}")

    for k in sorted(target_kws):
        if k not in body_text:
            msg = f"exact keyword missing from visible report body: {k}"
            print("FAIL " + msg)
            problems.append(msg)

    seo_tbl = (d.get("seo") or {}).get("table") or {}
    headers = seo_tbl.get("headers") or []
    vol_col = _find_volume_col_index(headers)
    all_known = kws | set(kw_volumes.keys())

    for idx, row in enumerate(seo_tbl.get("rows") or [], start=1):
        row_strs = ["" if c is None else str(c) for c in row]
        if not row_strs:
            continue
        first_low = row_strs[0].lower()
        row_low = " ".join(row_strs).lower()

        if vol_col is None or vol_col >= len(row_strs):
            continue
        vol_cell = row_strs[vol_col]
        vol_nums = _parse_ints(vol_cell)
        if not vol_nums:
            continue

        matched_kws = [
            k for k in sorted(all_known, key=len, reverse=True)
            if k in first_low or k in row_low
        ]
        if not matched_kws:
            msg = f"seo.table row {idx} has volume {vol_nums} without an exact target keyword: {row_strs[0]}"
            print("FAIL " + msg)
            problems.append(msg)
            continue

        primary_kw = matched_kws[0]
        if primary_kw not in kw_volumes:
            msg = (
                f"seo.table row {idx} reports volume {vol_nums} in '{vol_cell}' for '{primary_kw}', "
                "but no raw seo_keyword_overview*.json record exists for this keyword"
            )
            print("FAIL " + msg)
            problems.append(msg)
            continue
        expected_vol = kw_volumes[primary_kw]
        if expected_vol not in vol_nums:
            msg = (
                f"seo.table row {idx} volume mismatch for '{primary_kw}': "
                f"table reports {vol_nums} in '{vol_cell}', but raw keyword overview has {expected_vol}"
            )
            print("FAIL " + msg)
            problems.append(msg)

    if problems:
        print(f"\n{len(problems)} keyword/fidelity check(s) failed")
        sys.exit(1)
    print("\nOK: all keywords have SERP evidence, appear verbatim, and match raw search volumes")


if __name__ == "__main__":
    main()
