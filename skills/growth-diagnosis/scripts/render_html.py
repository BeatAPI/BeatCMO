#!/usr/bin/env python3
"""Render render-data.json into a standalone, offline-readable HTML growth diagnosis report.

Supports English (default, --lang en) and Chinese (--lang zh) report templates.

Usage:
  python3 render_html.py render-data.json --out-dir <dir> [--lang en|zh]

Outputs only <id>.html (self-contained CSS + JS, zero network calls).
"""
from pathlib import Path
import argparse
import html
import json
import re
import sys

ASSETS = Path(__file__).resolve().parent.parent / "assets"
URL = re.compile(r"^https?://")

I18N = {
    "en": {
        "html_lang": "en",
        "og_locale": "en_US",
        "default_brand": "BeatCMO",
        "brand_sub": "Company Growth Diagnosis",
        "skip": "Skip to content",
        "title_sep": " — Growth Diagnosis",
        "biz_kicker": "00 / Business Context",
        "ch_headers": ["Channel", "Observed Role", "Evidence"],
        "ch_title": "Current Acquisition Channels",
        "access_headers": ["Dimension", "Current State"],
        "access_default_title": "Free Tier, Pricing & Access",
        "path_default_title": "Discovery to Paid Path",
        "verdict_kicker": "01 / Executive Verdict",
        "evidence_date_prefix": "Public evidence date: ",
        "toc_label": "Table of contents",
        "toc": [
            ("#business", "00 Business"),
            ("#verdict", "01 Verdict"),
            ("#seo", "02 Search"),
            ("#social", "03 Social"),
            ("#peers", "04 Competitors"),
            ("#actions", "05 Priorities"),
            ("#sources", "06 Sources"),
        ],
        "sec_seo": "Search & AI Visibility",
        "sec_social": "Social & Off-Site Distribution",
        "sec_peers": "04 / Competitors & Benchmarks",
        "sec_actions": "05 / Growth Priorities",
        "sources_summary": "Data Notes & Public Sources",
        "footer_mid": "Growth Diagnosis",
        "tbl_aria": "Data table (horizontally scrollable)",
        "find_good": "What Works",
        "find_gap": "Gap",
        "find_impact": "Business Impact",
        "find_action": "Recommended Fix",
        "peer_seen": "What We Observed",
        "peer_practice": "Playbook",
        "peer_lesson_fmt": "Takeaway for {company}",
        "peer_limit": "Where It Does Not Apply",
        "action_signal": "Signal to double down: ",
        "defer_label": "Defer for now: ",
        "colon": ": ",
        "tone_good_tokens": ("works", "strength", "strong", "做得好"),
        "tone_gap_tokens": ("gap", "risk", "weak", "issue", "problem", "问题", "不足"),
    },
    "zh": {
        "html_lang": "zh-CN",
        "og_locale": "zh_CN",
        "default_brand": "BeatCMO",
        "brand_sub": "公司增长诊断",
        "skip": "跳到正文",
        "title_sep": "｜增长诊断",
        "biz_kicker": "00 / 先看懂这门生意",
        "ch_headers": ["渠道", "目前看到的作用", "依据"],
        "ch_title": "现在靠什么渠道吸引用户",
        "access_headers": ["项目", "现状"],
        "access_default_title": "免费额度与开放方式",
        "path_default_title": "从看到到付费",
        "verdict_kicker": "01 / 结论先看",
        "evidence_date_prefix": "公开资料日期：",
        "toc_label": "目录",
        "toc": [
            ("#business", "00 生意"),
            ("#verdict", "01 结论"),
            ("#seo", "02 搜索"),
            ("#social", "03 社媒"),
            ("#peers", "04 竞对"),
            ("#actions", "05 增长机会"),
            ("#sources", "06 样本与来源"),
        ],
        "sec_seo": "搜索获客",
        "sec_social": "社媒获客",
        "sec_peers": "04 / 竞对",
        "sec_actions": "05 / 增长机会",
        "sources_summary": "数据说明与公开来源",
        "footer_mid": "增长诊断",
        "tbl_aria": "表格（可左右滑动）",
        "find_good": "做得好",
        "find_gap": "不足",
        "find_impact": "为什么影响生意",
        "find_action": "怎么改",
        "peer_seen": "看了什么",
        "peer_practice": "做法",
        "peer_lesson_fmt": "对 {company} 的启发",
        "peer_limit": "不适用之处",
        "action_signal": "什么信号说明值得加大投入：",
        "defer_label": "暂缓：",
        "colon": "：",
        "tone_good_tokens": ("做得好", "优势", "works", "strength"),
        "tone_gap_tokens": ("问题", "不足", "短板", "风险", "gap", "risk"),
    },
}


def _s(val):
    return "" if val is None else str(val)


def esc(s):
    return html.escape(_s(s), quote=True)


def inline(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r'<code class="kw">\1</code>', s)
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener noreferrer">\1 ↗</a>',
        s,
    )
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)


def paragraphs(s):
    chunks = [c.strip() for c in re.split(r"\n\s*\n", _s(s).strip()) if c.strip()]
    return "".join(f"<p>{inline(c)}</p>" for c in chunks) if chunks else ""


def plain(s):
    s = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r"\1", _s(s))
    return re.sub(r"\s+", " ", s.replace("**", "")).strip()


def plain_visible(s):
    s = re.sub(r"<[^>]+>", "", _s(s))
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def split_outside_tags(s, marks="。；"):
    parts, buf, in_tag = [], [], False
    for ch in _s(s):
        if ch == "<":
            in_tag = True
            buf.append(ch)
        elif ch == ">":
            in_tag = False
            buf.append(ch)
        elif not in_tag and ch in marks:
            buf.append(ch)
            piece = "".join(buf).strip()
            if piece:
                parts.append(piece)
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def split_practice(html_str, lang="en"):
    if lang == "zh":
        out = []
        for sent in split_outside_tags(html_str, marks="。") or []:
            bits = split_outside_tags(sent, marks="；")
            if len(bits) >= 2 and all(len(plain_visible(b)) >= 20 for b in bits):
                out.extend(bits)
            else:
                out.append(sent)
        return out
    # English: split on explicit newlines or semicolon-separated clauses of >=35 chars
    lines = [x.strip() for x in re.split(r"\n+", html_str or "") if x.strip()]
    if len(lines) >= 2:
        return lines
    bits = split_outside_tags(html_str, marks=";")
    if len(bits) >= 2 and all(len(plain_visible(b)) >= 35 for b in bits):
        return bits
    return [html_str] if html_str else []


def peer_article(company, role, name, seen, practice, lesson, t, limit="", explicit_facts=None, lang="en"):
    seen_h, practice_h, lesson_h = inline(seen), inline(practice), inline(lesson)
    limit_h = inline(limit) if limit else ""
    name_h = inline(name)
    role_h = esc(role)
    plain_body = plain_visible(f"{seen_h} {practice_h}")
    facts = []
    if explicit_facts:
        facts = [
            (_s(k), _s(v))
            for k, v in explicit_facts
            if _s(v).strip() != "" and (_s(v).strip() in plain_body or len(plain_body) > 0)
        ][:4]
    chips = ""
    if facts:
        items = "".join(
            f'<li><span class="k">{esc(k)}</span><span class="v">{esc(v)}</span></li>'
            for k, v in facts
        )
        chips = f'<ul class="peer-facts">{items}</ul>'
    steps = split_practice(practice_h, lang=lang)
    if len(steps) >= 2:
        prac = '<ul class="peer-steps">' + "".join(f"<li>{x}</li>" for x in steps) + "</ul>"
    else:
        prac = f"<p>{practice_h}</p>"

    def block(extra, label, body):
        return f'<div class="peer-block {extra}"><span class="peer-k">{label}</span>{body}</div>'

    lim = block("peer-limit", t["peer_limit"], f"<p>{limit_h}</p>") if limit_h else ""
    return (
        f'<article class="peer"><span class="lab">{role_h}</span><h3>{name_h}</h3>{chips}'
        f'{block("", t["peer_seen"], f"<p>{seen_h}</p>")}'
        f'{block("", t["peer_practice"], prac)}'
        f'{block("peer-lesson", t["peer_lesson_fmt"].format(company=esc(company)), f"<p>{lesson_h}</p>")}'
        f"{lim}</article>"
    )


def need(d, keys, where):
    for k in keys:
        if not d.get(k):
            raise ValueError(f"{where}: missing required key '{k}'")


EXTRA_CSS = """
.v5 .verdict .va{font-size:17px;line-height:1.75;margin:12px 0 0;color:#333}
.v5 h1{font-size:clamp(28px,4vw,44px);line-height:1.25;margin:18px 0 8px}
.v5 .kicker{font-family:'SFMono-Regular',Consolas,monospace;font-size:12px;letter-spacing:1px;color:var(--muted)}
.v5 .biz{background:var(--soft);border:1px solid var(--line);border-radius:var(--radius);padding:32px;margin:28px 0}
.v5 .biz-head{font-size:22px;font-weight:650;line-height:1.5;margin:6px 0 10px}
.v5 .cards4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:22px 0}
.v5 .cards4 article,.v5 .sum article{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.v5 .cards4 h3,.v5 .sum h3{font-size:16px;margin:6px 0;line-height:1.5}
.v5 .cards4 p,.v5 .sum p{margin:0;color:#353943;font-size:14px}
.v5 .lab{display:inline-block;font-size:12px;color:var(--accent);background:var(--blue-soft);border-radius:999px;padding:1px 10px}
.v5 table{width:100%;border-collapse:collapse;font-size:14px;background:#fff}
.v5 th,.v5 td{border-bottom:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
.v5 th{background:var(--soft);font-weight:600}
.v5 .tbl{overflow-x:auto;border:1px solid var(--line);border-radius:12px;margin:14px 0}
.v5 .path{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:18px 0 6px}
.v5 .path li{background:#fff;border:1px solid var(--line);border-radius:999px;padding:4px 14px;font-size:14px}
.v5 .path li+li:before{content:'→ ';color:var(--muted)}
.v5 .note{font-size:13px;color:var(--muted)}
.v5 .q{border-left:4px solid var(--accent);padding:6px 14px;margin-top:16px;font-weight:600}
.v5 .verdict{margin:30px 0 14px}.v5 .verdict h2{font-size:clamp(21px,2.6vw,28px);line-height:1.45;margin:6px 0}
.v5 .sum{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.v5 .sec{padding:44px 0;border-top:1px solid var(--line)}
.v5 .sec>h2{font-size:clamp(20px,2.4vw,26px);line-height:1.45;margin:4px 0 12px}
.v5 .find{border:1px solid var(--line);border-radius:16px;padding:22px 24px;margin:18px 0;background:#fff}
.v5 .find h3{font-size:18px;line-height:1.5;margin:0 0 12px}
.v5 .grid4{display:grid;grid-template-columns:1fr 1fr;gap:14px 20px}
.v5 .grid4 div span{display:block;font-size:12px;font-weight:650;letter-spacing:.5px;color:var(--muted)}
.v5 .grid4 div p{margin:2px 0 0}
.v5 .grid4 .k-good,.v5 .grid4 .k-gap{background:var(--soft);border-radius:12px;padding:12px 14px}
.v5 .grid4 .k-gap:first-child{grid-column:1/-1}
.v5 .grid4 .k-impact{grid-column:1/-1;border-top:1px solid var(--line);padding-top:12px}
.v5 .grid4 .act{grid-column:1/-1;background:var(--blue-soft);border-left:3px solid var(--accent);border-radius:10px;padding:12px 16px}
.v5 .grid4 .act span{color:var(--accent)}
.v5 code.kw{font-family:var(--mono);font-size:.87em;font-weight:600;background:#f0f4ff;color:#1d367a;border:1px solid #d7e0f7;border-radius:6px;padding:1px 6px;white-space:nowrap}
.v5 td.num,.v5 th.num{text-align:right;font-family:var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap}
.v5 .sum article.tone-good .lab{color:#1f6f4a;background:#eaf7f0}
.v5 .sum article.tone-gap .lab{color:#a34a1a;background:#fff2ea}
.v5 .verdict{background:linear-gradient(180deg,#f6f8ff,#fff);border:1px solid #d6dff7;border-left:4px solid var(--accent);border-radius:16px;padding:22px 26px;margin:26px 0 18px}
@media(max-width:1000px){.edition{display:inline-block!important}}
.v5 .links{margin-top:10px;font-size:13px}.v5 .links a{margin-right:14px}
.v5 .peers{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:stretch}
.v5 .peer{border:1px solid var(--line);border-radius:16px;padding:18px 20px 16px;background:#fff;display:flex;flex-direction:column}
.v5 .peer h3{margin:4px 0 8px;font-size:18px;line-height:1.4}
.v5 .peer p{margin:0;font-size:14px;line-height:1.8}
.v5 .peer:last-child:nth-child(odd){grid-column:1/-1}
.v5 .peer-facts{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:0 0 12px;padding:0}
.v5 .peer-facts li{display:flex;align-items:baseline;gap:6px;background:var(--soft);border:1px solid var(--line);border-radius:999px;padding:4px 10px;font-size:12px;line-height:1.4}
.v5 .peer-facts .k{color:var(--muted)}
.v5 .peer-facts .v{font-weight:650;color:var(--ink)}
.v5 .peer-block{border-top:1px solid var(--line);padding:12px 0 10px}
.v5 .peer-block:first-of-type{border-top:0;padding-top:0}
.v5 .peer-k{display:block;font-size:12px;font-weight:650;letter-spacing:.04em;color:var(--muted);margin:0 0 6px}
.v5 .peer-steps{margin:0;padding-left:1.15em}
.v5 .peer-steps li{margin:0 0 6px;padding-left:2px;font-size:14px;line-height:1.8}
.v5 .peer-steps li:last-child{margin-bottom:0}
.v5 .peer-lesson{background:var(--blue-soft);border:0;border-radius:12px;padding:12px 14px;margin-top:4px;box-shadow:inset 3px 0 0 var(--accent)}
.v5 .peer-lesson .peer-k{color:var(--accent)}
.v5 .peer-lesson p{color:var(--ink)}
.v5 .peer-limit{border-top:1px solid var(--line);padding:10px 0 0;margin-top:4px}
.v5 .peer-limit .peer-k,.v5 .peer-limit p{color:var(--muted);font-size:13px;line-height:1.75;font-weight:400}
.v5 .take{background:var(--soft);border-radius:14px;padding:14px 18px;margin-top:16px}
.v5 .action{display:grid;grid-template-columns:64px 1fr;gap:14px;border:1px solid var(--line);border-radius:16px;padding:18px 20px;margin:14px 0}
.v5 .action .n{font-size:28px;font-weight:700;color:var(--accent)}
.v5 .action h3{margin:0 0 6px;font-size:18px}.v5 .action p{margin:4px 0}
.v5 .defer{border:1px dashed var(--line);border-radius:14px;padding:12px 16px;color:#353943}
.v5 details{border:1px solid var(--line);border-radius:14px;padding:12px 18px;margin:36px 0}
.v5 details summary{cursor:pointer;font-weight:600}
.v5 details li{word-break:break-all;font-size:13px}
.v5 nav.toc{position:sticky;top:0;background:rgba(255,255,255,.97);border-bottom:1px solid var(--line);z-index:5}
.v5 nav.toc .wrap{display:flex;gap:18px;overflow-x:auto;padding:12px 0;font-size:14px;white-space:nowrap}
@media(max-width:860px){.v5 .cards4{grid-template-columns:1fr 1fr}.v5 .grid4{grid-template-columns:1fr}.v5 .biz{padding:20px}.v5 .peers{grid-template-columns:1fr}.v5 .peer:last-child:nth-child(odd){grid-column:auto}}
@media(max-width:520px){.v5 .cards4{grid-template-columns:1fr}.v5 .action{grid-template-columns:1fr}}
.v5{font-size:16px;line-height:1.85;font-variant-numeric:tabular-nums;font-feature-settings:"tnum"}
.v5 .kicker,.brand-small,.edition{font-family:var(--sans);letter-spacing:.06em}
.v5 .kicker{font-size:12.5px}
.v5 h1{letter-spacing:-.01em}
.v5 .biz>h3{font-size:17px;margin:30px 0 8px;line-height:1.5}
.v5 .sec>p{color:#2c3038}
.v5 .note{font-size:13.5px;line-height:1.75}
.v5 .q{background:#fff;border-radius:0 10px 10px 0;padding:12px 16px;line-height:1.75}
.v5 table{font-size:14px;line-height:1.7}
.v5 thead th{white-space:nowrap;color:#3b404b;font-size:13px;letter-spacing:.02em}
.v5 tbody tr:nth-child(even) td{background:#fafbfe}
.v5 tbody tr:last-child td{border-bottom:0}
.v5 tbody td:first-child{font-weight:600;color:var(--ink);min-width:6.5em}
.v5 .tbl{-webkit-overflow-scrolling:touch}
.v5 .tbl table{background:transparent}
.v5 .tbl:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.v5 .find{padding:24px 26px}
.v5 .grid4 div span{font-size:12.5px;margin-bottom:2px}
.v5 .grid4 .k-good span{color:#2c7a4b}
.v5 .grid4 .k-gap span{color:#a65a00}
.v5 .grid4 div p{color:#2c3038}
.v5 .links{display:flex;flex-wrap:wrap;gap:6px 16px}.v5 .links a{margin-right:0}
.v5 .action p{font-size:15px;line-height:1.85;color:#2c3038}
.v5 .action .note{font-size:14px;color:#4a505c;margin-top:8px}
.v5 a{text-decoration-thickness:1px}
.v5 p a,.v5 td a{word-break:break-word}
.v5 nav.toc{backdrop-filter:saturate(1.4) blur(6px)}
.v5 nav.toc a{color:var(--muted);padding:2px 0;border-bottom:2px solid transparent}
.v5 nav.toc a:hover{color:var(--ink);text-decoration:none}
.v5 nav.toc a.active{color:var(--accent);border-bottom-color:var(--accent)}
.v5 details{background:var(--soft);margin:12px 0 36px}
.v5 details[open]{padding-bottom:18px}
.v5 details summary{padding:4px 0;font-size:16px}
.v5 details>p{margin:12px 0 14px;font-size:14px;line-height:1.8;color:#3b404b}
.v5 details ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:0 24px}
.v5 details li{font-size:13.5px;padding:8px 0;border-top:1px solid var(--line);line-height:1.6;color:var(--ink);word-break:normal}
.v5 details li a{display:block;color:var(--muted);font-family:var(--mono);font-size:12px;word-break:break-all}
.v5 details li a:hover{color:var(--accent)}
footer.wrap{display:block;margin-top:8px;padding:22px 0 40px;border-top:1px solid var(--line)}
footer.wrap .note{font-size:13px;color:var(--muted);margin:0;text-align:center;max-width:none}
@media(max-width:860px){.v5 .tbl.wide table{min-width:640px}}
@media(max-width:520px){.v5{font-size:15.5px}.v5 h1{font-size:30px}.v5 .biz{padding:18px 16px;border-radius:16px}.v5 .find{padding:18px 16px}.v5 .peer,.v5 .action{padding:16px}.v5 .action .n{font-size:22px}.v5 .sec{padding:34px 0}.v5 details ul{grid-template-columns:1fr}.v5 .kicker{font-size:12px}.v5 .tbl.wide table{min-width:600px}:root{--page-width:calc(100% - 32px)}.top-inner{padding:0;min-height:60px}}
@media print{
 @page{size:A4;margin:14mm 13mm}
 body{background:#fff;font-size:10.5pt}
 .v5{font-size:10.5pt;line-height:1.7}
 .v5 nav.toc,.skip{display:none!important}
 .top{border-bottom:1px solid #ccc}:root{--page-width:100%}.top-inner{min-height:0;padding:0 0 8px;width:var(--page-width)}
 .wrap,.v5 .wrap{width:100%!important}
 .v5 .tbl{overflow:visible;background:none;border-color:#ccc}
 .v5 .tbl.wide table{min-width:0}
 .v5 tr,.v5 .grid4>div,.v5 .peer,.v5 .action,.v5 .cards4 article,.v5 .sum article,.v5 .q{break-inside:avoid}
 .v5 .find,.v5 .biz{break-inside:auto}
 .v5 .peers{grid-template-columns:1fr 1fr}
 .v5 .grid4{grid-template-columns:1fr 1fr}
 .v5 .cards4{grid-template-columns:1fr 1fr}
 .v5 h2,.v5 h3{break-after:avoid}
 .v5 .sec{padding:18px 0}
 .v5 .find,.v5 .peer,.v5 .action,.v5 .biz,.v5 details{box-shadow:none;border-color:#ccc}
 .v5 .peer-lesson{background:#eef1fb;box-shadow:none;border:1px solid #c5cee8}
 .v5 details{background:#fff}
 .v5 a{color:#1d3d9a;text-decoration:none}
 footer.wrap{padding:10px 0 0}
}
@media(prefers-reduced-motion:reduce){.v5 nav.toc{backdrop-filter:none}}
"""


def table(tbl, aria_label):
    if not tbl:
        return ""
    num_cols = set()
    for ci, h in enumerate(tbl["headers"]):
        if any(k in str(h) for k in ("Volume", "Traffic", "Visits", "KD", "搜索量", "月搜", "访问")):
            num_cols.add(ci)
    num_cls = ' class="num"'
    heads = "".join(
        f'<th scope="col"{num_cls if i in num_cols else ""}>{esc(h)}</th>'
        for i, h in enumerate(tbl["headers"])
    )
    rows = "".join(
        "<tr>"
        + "".join(
            f'<td{num_cls if i in num_cols else ""}>{inline(c)}</td>'
            for i, c in enumerate(r)
        )
        + "</tr>"
        for r in tbl["rows"]
    )
    note = f'<p class="note">{inline(tbl.get("note"))}</p>' if tbl.get("note") else ""
    wide = " wide" if len(tbl["headers"]) >= 3 else ""
    return (
        f'<div class="tbl{wide}" tabindex="0" role="region" aria-label="{esc(aria_label)}">'
        f"<table><thead><tr>{heads}</tr></thead><tbody>{rows}</tbody></table></div>{note}"
    )


def finding(f, where, t):
    need(f, ["title", "gap", "impact", "action"], where)
    good = (
        f'<div class="k-good"><span>{t["find_good"]}</span><p>{inline(f["good"])}</p></div>'
        if f.get("good")
        else ""
    )
    links = "".join(
        f'<a href="{esc(u)}" target="_blank" rel="noopener noreferrer">{esc(lbl)} ↗</a>'
        for lbl, u in f.get("links", [])
        if URL.match(u)
    )
    return (
        f'<article class="find"><h3>{inline(f["title"])}</h3><div class="grid4">{good}'
        f'<div class="k-gap"><span>{t["find_gap"]}</span><p>{inline(f["gap"])}</p></div>'
        f'<div class="k-impact"><span>{t["find_impact"]}</span><p>{inline(f["impact"])}</p></div>'
        f'<div class="act"><span>{t["find_action"]}</span><p>{inline(f["action"])}</p></div></div>'
        + (f'<div class="links">{links}</div>' if links else "")
        + "</article>"
    )


def section(sec_id, num, label, s, t):
    need(s, ["title", "findings"], sec_id)
    intro = f'<p>{inline(s["intro"])}</p>' if s.get("intro") else ""
    body = "".join(finding(f, f"{sec_id}[{i}]", t) for i, f in enumerate(s["findings"]))
    return (
        f'<section class="sec wrap" id="{sec_id}">'
        f'<span class="kicker">{num} / {esc(label)}</span>'
        f'<h2>{inline(s["title"])}</h2>{intro}{table(s.get("table"), t["tbl_aria"])}{body}</section>'
    )


def build(d, lang=None):
    resolved_lang = (lang or d.get("lang") or "en").lower()
    if resolved_lang.startswith("zh"):
        resolved_lang = "zh"
    else:
        resolved_lang = "en"
    t = I18N[resolved_lang]

    need(
        d,
        [
            "id", "name", "domain", "business", "verdict", "verdict_action",
            "summary", "seo", "social", "peers", "peers_title", "actions",
            "actions_title", "limits", "sources", "report_date", "evidence_date",
        ],
        "report",
    )
    if not re.fullmatch(r"[a-z0-9_-]+", d["id"]):
        raise ValueError("id must use lowercase letters, digits, underscores, or hyphens only")
    if any(not (isinstance(s, list) and len(s) == 2) for s in d["sources"]):
        raise ValueError("each entry in sources must be [label, url]")
    bad = [u for _, u in d["sources"] if not URL.match(u)]
    if bad:
        raise ValueError(f"all source URLs must start with http(s): {bad}")
    if not 1 <= len(d["actions"]) <= 3:
        raise ValueError("actions must contain 1 to 3 items")
    if not 1 <= len(d["summary"]) <= 4:
        raise ValueError("summary must contain 1 to 4 cells")

    b = d["business"]
    need(b, ["headline", "cards", "channels", "access", "path", "question"], "business")
    cards = "".join(
        f'<article><span class="lab">{esc(lbl)}</span><h3>{inline(title)}</h3><p>{inline(txt)}</p></article>'
        for lbl, title, txt in b["cards"]
    )
    chan = table({"headers": b.get("channels_headers", t["ch_headers"]), "rows": b["channels"]}, t["tbl_aria"])
    access = table({"headers": b.get("access_headers", t["access_headers"]), "rows": b["access"]}, t["tbl_aria"])
    path = "".join(f"<li>{esc(p)}</li>" for p in b["path"])
    biz = (
        f'<section class="biz" id="business"><span class="kicker">{t["biz_kicker"]}</span>'
        f'<p class="biz-head">{inline(b["headline"])}</p>'
        + (f'<p>{inline(b["lead"])}</p>' if b.get("lead") else "")
        + f'<div class="cards4">{cards}</div>'
        f'<h3>{esc(b.get("channels_title", t["ch_title"]))}</h3>{chan}'
        f'<h3>{esc(b.get("access_title", t["access_default_title"]))}</h3>{access}'
        f'<h3>{esc(b.get("path_title", t["path_default_title"]))}</h3><ol class="path">{path}</ol>'
        + (f'<p class="note">{inline(b["path_note"])}</p>' if b.get("path_note") else "")
        + f'<p class="q">{inline(b["question"])}</p></section>'
    )

    def sum_cls(label):
        low = str(label).lower()
        if any(tok in low for tok in t["tone_good_tokens"]):
            return ' class="tone-good"'
        if any(tok in low for tok in t["tone_gap_tokens"]):
            return ' class="tone-gap"'
        return ""

    summ = "".join(
        f'<article{sum_cls(lbl)}><span class="lab">{esc(lbl)}</span><h3>{inline(title)}</h3><p>{inline(txt)}</p></article>'
        for lbl, title, txt in d["summary"]
    )

    peers = ""
    for i, p in enumerate(d["peers"]):
        need(p, ["name", "role", "seen", "practice", "lesson"], f"peers[{i}]")
        peers += peer_article(
            d["name"],
            p["role"],
            p["name"],
            p["seen"],
            p["practice"],
            p["lesson"],
            t,
            limit=p.get("limit") or "",
            explicit_facts=p.get("facts"),
            lang=resolved_lang,
        )

    take = f'<p class="take">{inline(d["peer_takeaway"])}</p>' if d.get("peer_takeaway") else ""
    acts = ""
    for i, a in enumerate(d["actions"]):
        need(a, ["title", "why", "signal"], f"actions[{i}]")
        acts += (
            f'<article class="action"><div class="n">0{i+1}</div><div><h3>{inline(a["title"])}</h3>'
            f'<p>{inline(a["why"])}</p>'
            f'<p class="note"><b>{t["action_signal"]}</b>{inline(a["signal"])}</p></div></article>'
        )
    defer = f'<p class="defer"><b>{t["defer_label"]}</b>{inline(d["defer"])}</p>' if d.get("defer") else ""
    srcs = "".join(
        f'<li>{esc(lbl)}{t["colon"]}<a href="{esc(u)}" target="_blank" rel="noopener noreferrer">{esc(u)}</a></li>'
        for lbl, u in d["sources"]
    )
    brand = esc(d.get("brand") or t["default_brand"])
    toc_links = "".join(f'<a href="{href}">{esc(label)}</a>' for href, label in t["toc"])
    title = f'{d["name"]}{t["title_sep"]}'
    body = f"""<a class="skip" href="#main">{t["skip"]}</a>
<header class="top"><div class="top-inner"><span class="brand">{brand}<span class="brand-sep">/</span><span class="brand-small">{t["brand_sub"]}</span></span><div class="top-actions"><span class="edition">{esc(d["report_date"])}</span></div></div></header>
<main id="main" class="v5"><div class="wrap"><div class="kicker">{esc(d["domain"])} · {esc(d.get("category", ""))}</div><h1>{esc(title)}</h1>{biz}
<div class="verdict" id="verdict"><span class="kicker">{t["verdict_kicker"]}</span><h2>{inline(d["verdict"])}</h2><p class="va">{inline(d["verdict_action"])}</p></div><div class="sum">{summ}</div>
<p class="note">{t["evidence_date_prefix"]}{esc(d["evidence_date"])}</p></div>
<nav class="toc" aria-label="{esc(t["toc_label"])}"><div class="wrap">{toc_links}</div></nav>
{section("seo", "02", t["sec_seo"], d["seo"], t)}{section("social", "03", t["sec_social"], d["social"], t)}
<section class="sec wrap" id="peers"><span class="kicker">{t["sec_peers"]}</span><h2>{inline(d["peers_title"])}</h2><div class="peers">{peers}</div>{take}</section>
<section class="sec wrap" id="actions"><span class="kicker">{t["sec_actions"]}</span><h2>{inline(d["actions_title"])}</h2>{acts}{defer}</section>
<section class="sec wrap" id="sources"><details><summary>{t["sources_summary"]}</summary>{paragraphs(d["limits"])}<ul>{srcs}</ul></details></section></main>
<footer class="wrap"><p class="note">{esc(d["name"])} · {t["footer_mid"]} · {brand}</p></footer>"""

    css = (ASSETS / "styles.css").read_text(encoding="utf-8") + EXTRA_CSS
    js = (ASSETS / "report.js").read_text(encoding="utf-8")
    desc = plain(d["verdict"])
    if len(desc) > 150:
        desc = desc[:148].rstrip(",.;:，。；、 ") + "…"
    meta = (
        f'<meta name="description" content="{esc(desc)}">'
        f'<meta property="og:type" content="article"><meta property="og:locale" content="{t["og_locale"]}">'
        f'<meta property="og:site_name" content="{brand}"><meta property="og:title" content="{esc(title)}">'
        f'<meta property="og:description" content="{esc(desc)}">'
        f'<meta name="twitter:card" content="summary"><meta name="twitter:title" content="{esc(title)}">'
        f'<meta name="twitter:description" content="{esc(desc)}">'
        f'<meta name="theme-color" content="#ffffff"><meta name="format-detection" content="telephone=no">'
    )
    return (
        f'<!doctype html><html lang="{t["html_lang"]}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        f'<meta name="robots" content="noindex,nofollow"><title>{esc(title)}</title>'
        f"{meta}<style>{css}</style></head><body>{body}<script>{js}</script></body></html>"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config", help="Path to render-data.json")
    ap.add_argument("--out-dir", required=True, help="Output directory for <id>.html")
    ap.add_argument("--lang", choices=("en", "zh"), default=None, help="Override language (en or zh)")
    a = ap.parse_args()
    d = json.loads(Path(a.config).read_text(encoding="utf-8"))
    raw_id = str(d.get("id") or "").strip()
    if not raw_id or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}", raw_id) or ".." in raw_id:
        sys.exit(f"Invalid report id {raw_id!r}: must be a safe slug matching [A-Za-z0-9][A-Za-z0-9._-]*")
    out = Path(a.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    target = (out / f"{raw_id}.html").resolve()
    try:
        target.relative_to(out)
    except ValueError:
        sys.exit(f"Refusing to write outside --out-dir: {target}")
    target.write_text(build(d, lang=a.lang), encoding="utf-8")
    print("wrote", target)


if __name__ == "__main__":
    main()
