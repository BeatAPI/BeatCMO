#!/usr/bin/env python3
"""Pre-delivery hygiene gate for client-facing growth diagnosis HTML reports (EN + ZH).

Usage:
  python3 check_client_html.py report.html [--subject-brand NAME] [--allow TERM] [--market en|zh] [--lang en|zh]

Exits 0 on pass, 1 on any internal leakage, serialization artifact, length violation,
layout regression, or keyword-fidelity issue.
"""
from __future__ import annotations

import html
import re
import sys

BANNED_COMMON = [
    "BeatAPI", "beatapi", "api.beatapi.io",
    "capabilities/run", "capabilities/search", "capabilities/inspect", "v1/capabilities",
    "capabilities_run", "capabilities_search", "capabilities_inspect",
    "request_id", "price_usd",
    "Similarweb", "AITDK", "Semrush", "Ahrefs", "DataForSEO", "Serper",
    "TODO", "undefined", "NaN", "NoneType", "Keyword Planner",
    "Domain Rating", "Domain Authority", "Authority Score", "URL Rating", "Trust Flow",
]

# When diagnosing BeatAPI itself (subject brand), BeatAPI / beatapi.io may appear as the
# diagnosed product name, while internal vendor-disclosure phrases remain strictly banned.
BEATAPI_VENDOR_LEAK_RES = [
    (r"(?:powered\s+by|via|using|through|pulled\s+from|fetched\s+from|data\s+from|collected\s+via)\s+BeatAPI", "BeatAPI vendor disclosure"),
    (r"(?:通过|使用|调用|基于|来自)\s*BeatAPI\s*(?:接口|抓取|采集|拉取|数据|模型)", "BeatAPI 供应商披露"),
    (r"\bapi\.beatapi\.io\b", "internal gateway hostname"),
    (r"\bbeatapi\.io/mcp\b", "internal MCP endpoint"),
]

BANNED_EN = [
    "API cost", "API spend", "call cost", "research cost", "three-role review",
    "skill version", "internal log", "data vendor",
]

BANNED_ZH = [
    "Agent 对话", "Agent对话", "我们问了", "调用了", "接口返回", "数据供应商",
    "三角色", "审稿", "Skill版本号", "模板版本号", "广告规划师", "第三方词库", "内部抽查", "接口采集",
    "API 花费", "API花费", "调用花费", "调用费用", "调用成本", "取数花费", "取数费用",
    "接口费用", "接口花费", "本次花费", "研究花费", "研究费用", "数据花费", "数据费用",
    "数据成本", "本次实付", "本次调用", "调用单价", "美元以内", "内部花费",
]

# Catch raw Python/JSON serialization leaks (`: None`, `>None<`, `: null`, `>null<`)
# without false-positiving normal English prose ("None of the top pages...").
SERIALIZATION_LEAK_RES = [
    (r"(?:[:=]\s*None\b|\(\s*None\s*\)|\[\s*None\s*\])", "serialized None"),
    (r">\s*None\s*<", "empty-cell None"),
    (r"(?:[:=]\s*null\b|>\s*null\s*<)", "serialized null"),
]

SOFT_MAX_HAN, HARD_MAX_HAN, MIN_HAN = 6500, 7200, 1500
SOFT_MAX_WORDS, HARD_MAX_WORDS, MIN_WORDS = 3500, 4200, 600


def check_layout(doc, problems):
    """Ensure header .top-inner aligns with body .wrap via --page-width and cards don't double-narrow."""
    style = "".join(re.findall(r"<style[^>]*>(.*?)</style>", doc, flags=re.S | re.I))
    style_nc = re.sub(r"/\*.*?\*/", "", style, flags=re.S)
    if (
        "var(--page-width)" not in style_nc
        or not re.search(r"\.wrap\{[^}]*width:\s*var\(--page-width\)", style_nc)
        or not re.search(r"\.top-inner\{[^}]*width:\s*var\(--page-width\)", style_nc)
    ):
        problems.append("layout: .top-inner and .wrap must share width:var(--page-width)")


def check_seo_keyword_fidelity(doc, market, problems):
    """Ensure non-ZH market SEO tables preserve exact Latin query strings alongside volume."""
    if market == "zh":
        return
    m = re.search(r'<section[^>]*id="seo"[^>]*>(.*?)</section>', doc, flags=re.S)
    if not m:
        return
    tbl = re.search(r"<tbody>(.*?)</tbody>", m.group(1), flags=re.S)
    if not tbl:
        return
    for idx, tr in enumerate(re.findall(r"<tr>(.*?)</tr>", tbl.group(1), flags=re.S), start=1):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)
        if len(cells) < 2:
            continue
        first_html = cells[0]
        first_txt = html.unescape(re.sub(r"<[^>]+>", " ", first_html)).strip()
        vol_txt = html.unescape(re.sub(r"<[^>]+>", " ", " ".join(cells[1:3]))).strip()
        if not re.search(r"\d", vol_txt):
            continue
        has_kw_tag = "<code" in first_html
        cleaned = re.sub(r"\b(AI|PDF|SEO|B2B|B2C|SaaS|UI|API)\b", "", first_txt)
        has_latin_query = bool(re.search(r"[a-z]{2,}", cleaned))
        if not (has_kw_tag or has_latin_query):
            problems.append(
                f'keyword fidelity: SEO table row {idx} ("{first_txt}") has search volume but lacks an exact query string'
            )


def detect_lang(doc, explicit):
    if explicit:
        return "zh" if explicit.lower().startswith("zh") else "en"
    m = re.search(r'<html[^>]+lang="([^"]+)"', doc, re.I)
    if m and m.group(1).lower().startswith("zh"):
        return "zh"
    return "en"


def detect_subject_brand(doc):
    """Detect the diagnosed subject company name from <title> or header <h1>."""
    m = re.search(r"<h1[^>]*>(.*?)</h1>", doc, re.S | re.I)
    if m:
        return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
    m = re.search(r"<title[^>]*>(.*?)</title>", doc, re.S | re.I)
    if m:
        return html.unescape(m.group(1)).split("·")[0].strip()
    return ""


def main():
    args = sys.argv[1:]
    allow = set()
    subject_brand = None
    market = "en"
    lang_arg = None
    while "--allow" in args:
        i = args.index("--allow")
        allow.add(args[i + 1])
        del args[i:i + 2]
    while "--subject-brand" in args:
        i = args.index("--subject-brand")
        subject_brand = args[i + 1]
        del args[i:i + 2]
    while "--market" in args:
        i = args.index("--market")
        market = args[i + 1].lower()
        del args[i:i + 2]
    while "--lang" in args:
        i = args.index("--lang")
        lang_arg = args[i + 1].lower()
        del args[i:i + 2]

    if not args:
        sys.exit("Usage: python3 check_client_html.py report.html [--subject-brand NAME] [--allow TERM] [--market en|zh] [--lang en|zh]")

    s = open(args[0], encoding="utf-8").read()
    lang = detect_lang(s, lang_arg)
    detected_subject = (subject_brand or detect_subject_brand(s)).strip()
    subject_is_beatapi = detected_subject.lower() in ("beatapi", "beatapi.io") or "beatapi" in detected_subject.lower()

    banned_pool = list(BANNED_COMMON) + (BANNED_ZH if lang == "zh" else BANNED_EN)
    if subject_is_beatapi:
        # Subject brand is BeatAPI itself: allow brand name mentions while keeping all vendor-disclosure & API-endpoint bans active.
        banned_pool = [w for w in banned_pool if w not in ("BeatAPI", "beatapi")]
    banned = [w for w in banned_pool if w not in allow]

    # Full visible HTML body (INCLUDING <ul class="peer-facts">!) for banned-term & cost leak scanning.
    full_body = re.sub(r"<style.*?</style>|<script.*?</script>", "", s, flags=re.S)
    full_text = html.unescape(re.sub(r'<a [^>]*href="[^"]*"', "<a", full_body))
    full_text = re.sub(r"<[^>]+>", " ", full_text)

    # Separate prose-only copy (excluding peer-facts chips) ONLY for body length measurement.
    prose_body = re.sub(r'<ul class="peer-facts"[^>]*>.*?</ul>', "", full_body, flags=re.S)
    prose_text = html.unescape(re.sub(r'<a [^>]*href="[^"]*"', "<a", prose_body))
    prose_text = re.sub(r"<[^>]+>", " ", prose_text)

    problems = []
    check_layout(s, problems)
    check_seo_keyword_fidelity(s, market, problems)

    for w in banned:
        pat = (r"(?<![A-Za-z])" + re.escape(w) + r"(?![A-Za-z])") if w.isascii() else re.escape(w)
        for m in re.finditer(pat, full_text):
            ctx = full_text[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")
            problems.append(f'internal/banned term "{w}": ...{ctx}...')

    if subject_is_beatapi:
        for leak_re, leak_label in BEATAPI_VENDOR_LEAK_RES:
            for m in re.finditer(leak_re, full_text, flags=re.I):
                ctx = full_text[max(0, m.start() - 25):m.end() + 25].replace("\n", " ")
                problems.append(f'vendor disclosure leak ({leak_label}): ...{ctx}...')

    # Also check clickable <a href="..."> targets for internal gateway/MCP leaks
    href_leak_re = r"(?:api\.beatapi\.io|beatapi\.io/mcp|/v1/capabilities)"
    for u in re.findall(r'href="([^"#][^"]*)"', full_body):
        if re.search(href_leak_re, u, flags=re.I):
            problems.append(f"internal endpoint/MCP link leaked in href: {u}")

    for leak_re, leak_label in SERIALIZATION_LEAK_RES:
        if leak_label in allow:
            continue
        for m in re.finditer(leak_re, full_body if "<" in leak_re else full_text):
            hay = full_body if "<" in leak_re else full_text
            ctx = hay[max(0, m.start() - 25):m.end() + 25].replace("\n", " ")
            problems.append(f'serialization artifact ({leak_label}): ...{ctx}...')

    if re.search(r"<p>\s*</p>|<h3>\s*</h3>", full_body):
        problems.append("empty paragraph or h3 heading found")

    if not subject_is_beatapi:
        for m in re.finditer(r"\$0\.\d{3,}", full_text):
            ctx = full_text[max(0, m.start() - 20):m.end() + 20].replace("\n", " ")
            problems.append(f'per-call API unit cost "{m.group()}" leaked into client report: ...{ctx}...')

    for u in re.findall(r'href="([^"#][^"]*)"', full_body):
        if not re.match(r"https?://", u):
            problems.append(f"non-http(s) link: {u}")

    if lang == "zh":
        cut = prose_text.find("数据说明与公开来源")
        han = len(re.findall(r"[\u4e00-\u9fff]", prose_text[:cut if cut > 0 else len(prose_text)]))
        print(f"Body Han characters (before sources): {han} (required {MIN_HAN}-{HARD_MAX_HAN}, soft target {MIN_HAN}-{SOFT_MAX_HAN})")
        if han < MIN_HAN:
            problems.append(f"length below minimum {MIN_HAN} Han chars: {han}")
        elif han > HARD_MAX_HAN:
            problems.append(f"length exceeds hard max {HARD_MAX_HAN} Han chars: {han}")
    else:
        cut = prose_text.find("Data Notes & Public Sources")
        words = len(re.findall(r"[A-Za-z0-9'-]+", prose_text[:cut if cut > 0 else len(prose_text)]))
        print(f"Body word count (before sources): {words} (required {MIN_WORDS}-{HARD_MAX_WORDS}, soft target {MIN_WORDS}-{SOFT_MAX_WORDS})")
        if words < MIN_WORDS:
            problems.append(f"length below minimum {MIN_WORDS} words: {words}")
        elif words > HARD_MAX_WORDS:
            problems.append(f"length exceeds hard max {HARD_MAX_WORDS} words: {words}")

    print("\n".join(problems) if problems else "OK: client HTML passed hygiene, layout, length, and keyword checks")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
