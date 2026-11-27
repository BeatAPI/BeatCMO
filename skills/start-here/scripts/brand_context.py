#!/usr/bin/env python3
"""
brand_context.py: brand-memory & shared strategy base loader for BeatCMO.

Reads the calling skill's frontmatter `metadata.beatcmo.reads` (or
`metadata.beatapi.reads`) list, resolves the active brand directory, and emits
ONE markdown context block to stdout with per-file freshness flags. Output order
is: workspace MARKETING.md, brand preferences.md, checks.md, gold cases, the
business block from brand.yaml, declared reads (including the 5-doc shared
strategy base), then a key-presence status. Missing files are listed as "absent",
never errors.

Also supports `--refresh` (`--json`, `--max-age-days 30`, `--snapshot-text`,
`--live-file`) to detect stale (`>30d`) or drifted (`source_fingerprint` changed)
shared strategy docs so skills refresh brand truth when pricing or positioning
changes on the live website.

Resolution order for the brand dir:
  1. --brand <slug>        -> <root>/brands/<slug>/
  2. <root>/brands/active  -> <root>/brands/<contents>/
  3. <root>/brand/

Python 3 stdlib only.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

# Brand-file tokens -> filenames (everything else is <token>.md)
TOKEN_FILES = {
    "brand-manifest": "brand.yaml",
    "preferences": "preferences.md",
    "product-information": "product-information.md",
    "marketing-strategy": "marketing-strategy.md",
    "competitor-analysis": "competitor-analysis.md",
    "brand-voice": "brand-voice.md",
    "content-strategy": "content-strategy.md",
}

SHARED_STRATEGY_DOCS = (
    "product-information.md",
    "marketing-strategy.md",
    "competitor-analysis.md",
    "brand-voice.md",
    "content-strategy.md",
)

FRESH_DAYS = 7
DATE_FLAG_DAYS = 30
STALE_NOTE_DAYS = 90


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="brand_context.py",
        description="Emit the brand-memory context block declared by a skill's "
                    "frontmatter reads: list, or inspect shared-strategy freshness.",
        epilog="Missing brand files are reported as 'absent', not errors. "
               "Exit code is 0 unless arguments are invalid.",
    )
    p.add_argument("--for", dest="skill_name", metavar="SKILL",
                   help="skill name; SKILL.md is located at ../../skills/<SKILL>/SKILL.md "
                        "relative to this script")
    p.add_argument("--skill-file", metavar="PATH",
                   help="explicit path to a SKILL.md (overrides --for lookup)")
    p.add_argument("--brand", metavar="SLUG",
                   help="brand slug; resolves to ./brands/<SLUG>/")
    p.add_argument("--root", metavar="DIR", default=".",
                   help="project root containing ./brand/ or ./brands/ (default: cwd)")
    p.add_argument("--dir", dest="dir_only", action="store_true",
                   help="print the resolved brand directory and exit")
    p.add_argument("--refresh", action="store_true",
                   help="check 5-doc shared strategy base freshness and live website drift")
    p.add_argument("--max-age-days", type=int, default=DATE_FLAG_DAYS,
                   help="staleness threshold in days for --refresh (default: 30)")
    p.add_argument("--snapshot-text", metavar="TEXT",
                   help="live homepage/pricing text to compare against brand.yaml source_fingerprint")
    p.add_argument("--live-file", metavar="PATH",
                   help="file containing live homepage/pricing text for fingerprint drift check")
    p.add_argument("--compute-fingerprint", action="store_true",
                   help="print canonical sha256 fingerprint for --snapshot-text or --live-file and exit")
    p.add_argument("--json", dest="as_json", action="store_true",
                   help="emit JSON output (supported with --refresh)")
    return p.parse_args(argv)


def resolve_brand_dir(root: Path, brand_slug):
    """Resolution order: --brand arg > brands/active pointer > ./brand/."""
    if brand_slug:
        return root / "brands" / brand_slug
    pointer = root / "brands" / "active"
    if pointer.is_file():
        slug = pointer.read_text(encoding="utf-8").strip()
        if slug:
            return root / "brands" / slug
    return root / "brand"


def locate_skill_file(args) -> Path:
    if args.skill_file:
        return Path(args.skill_file)
    root = Path(__file__).resolve().parent.parent.parent
    path = root / "skills" / args.skill_name / "SKILL.md"
    return path if path.is_file() else root / args.skill_name / "SKILL.md"


def extract_frontmatter(text: str):
    """Return the YAML frontmatter block between the leading --- fences, or None."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i])
    return None


def parse_reads(frontmatter: str):
    """Extract reads: from metadata.beatcmo or metadata.beatapi (flow or block style)."""
    lines = frontmatter.splitlines()
    in_meta_ns = False
    ns_indent = None
    for i, line in enumerate(lines):
        ns_match = re.match(r"^(\s*)(beatapi|beatcmo):\s*$", line)
        if ns_match:
            in_meta_ns = True
            ns_indent = len(ns_match.group(1))
            continue
        if in_meta_ns and line.strip() and not line.lstrip().startswith("#"):
            cur_indent = len(line) - len(line.lstrip())
            if ns_indent is not None and cur_indent <= ns_indent:
                in_meta_ns = False

        m = re.match(r"^(\s*)reads:\s*(.*)$", line)
        if not m:
            continue
        indent, rest = m.group(1), m.group(2).strip()
        if rest.startswith("["):
            buf = rest
            j = i
            while "]" not in buf and j + 1 < len(lines):
                j += 1
                buf += " " + lines[j].strip()
            if "]" not in buf:
                return []
            inner = buf[buf.index("[") + 1:buf.index("]")]
            return [t.strip().strip("'\"") for t in inner.split(",") if t.strip()]
        items = []
        for follow in lines[i + 1:]:
            fm = re.match(r"^(\s*)-\s*(.+?)\s*$", follow)
            if fm and len(fm.group(1)) > len(indent):
                items.append(fm.group(2).strip().strip("'\""))
            elif follow.strip() == "":
                continue
            else:
                break
        return items
    return []


def compute_fingerprint(text: str) -> str:
    """Compute normalized sha256 fingerprint for homepage + pricing text."""
    normalized = re.sub(r"\s+", " ", (text or "").strip().lower())
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]
    return f"sha256:{digest}"


def parse_manifest_scalar_fields(brand_dir: Path) -> dict[str, str]:
    """Extract simple scalar fields (e.g. url, source_refreshed_at, source_fingerprint) from brand.yaml."""
    manifest = brand_dir / "brand.yaml"
    fields: dict[str, str] = {}
    if not manifest.is_file():
        return fields
    try:
        lines = manifest.read_text(encoding="utf-8").splitlines()
    except OSError:
        return fields
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^\s*(url|name|slug|source_refreshed_at|source_fingerprint|updated):\s*(.+?)\s*$", line)
        if m:
            key, val = m.group(1), m.group(2).strip().strip("'\"")
            if val and not val.startswith("{") and not val.startswith("["):
                fields.setdefault(key, val)
    return fields


def parse_manifest_timestamps(brand_dir: Path):
    """Parse brand.yaml files: section -> {filename: (updated_date, owner)}."""
    manifest = brand_dir / "brand.yaml"
    out = {}
    if not manifest.is_file():
        return out
    try:
        lines = manifest.read_text(encoding="utf-8").splitlines()
    except OSError:
        return out
    in_files = False
    files_indent = None
    current = None
    for line in lines:
        if re.match(r"^files:\s*$", line):
            in_files = True
            files_indent = None
            continue
        if not in_files:
            continue
        if line.strip() == "" or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        if indent == 0:
            in_files = False
            continue
        m = re.match(r"^(\s*)([\w.\-]+):\s*(.*)$", line)
        if not m:
            continue
        if files_indent is None:
            files_indent = len(m.group(1))
        if len(m.group(1)) == files_indent:
            current = m.group(2)
            rest = m.group(3).strip()
            out.setdefault(current, {})
            if rest.startswith("{"):
                for kv in re.finditer(r"([\w\-]+):\s*([^,}]+)", rest):
                    out[current][kv.group(1)] = kv.group(2).strip()
        elif current and len(m.group(1)) > files_indent:
            out[current][m.group(2)] = m.group(3).strip()
    result = {}
    for fname, props in out.items():
        updated = parse_date(props.get("updated", ""))
        result[fname] = (updated, props.get("owner"))
    return result


def manifest_brand_block(brand_dir: Path) -> str:
    """Return the raw `brand:` block of brand.yaml, or ''."""
    try:
        lines = (brand_dir / "brand.yaml").read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    block, inside = [], False
    for line in lines:
        if re.match(r"^brand:\s*$", line):
            inside = True
        elif inside and line.strip() and not line[0].isspace():
            break
        if inside:
            block.append(line)
    return "\n".join(block[:40]).rstrip() if len(block) > 1 else ""


def parse_date(s: str):
    s = (s or "").strip().strip("'\"")
    try:
        return datetime.date.fromisoformat(s[:10])
    except ValueError:
        return None


def slugify(heading: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", heading.strip().lower()).strip("-")


def extract_section(text: str, anchor: str):
    """Return only the ## section whose slugified heading matches anchor, or None."""
    lines = text.splitlines()
    start = None
    level = None
    for i, line in enumerate(lines):
        m = re.match(r"^(#{2,6})\s+(.*?)\s*$", line)
        if not m:
            continue
        if start is None:
            if slugify(m.group(2)) == anchor:
                start = i
                level = len(m.group(1))
        elif len(m.group(1)) <= level:
            return "\n".join(lines[start:i]).rstrip()
    if start is not None:
        return "\n".join(lines[start:]).rstrip()
    return None


def freshness(updated: datetime.date, owner):
    """Map a last-updated date to (label, note)."""
    age = (datetime.date.today() - updated).days
    datestr = updated.isoformat()
    if age < FRESH_DAYS:
        return f"updated {datestr}, fresh", None
    if age < DATE_FLAG_DAYS:
        return f"updated {datestr}", None
    if age < STALE_NOTE_DAYS:
        return (f"updated {datestr}, {age} days old",
                "Note: may be stale; sanity-check against the current session.")
    refresh_hint = f" (re-run /{owner})" if owner else ""
    return (f"updated {datestr}, {age} days old",
            f"STALE: recommend refreshing this file before relying on it{refresh_hint}.")


def inspect_refresh_state(
    brand_dir: Path,
    max_age_days: int = DATE_FLAG_DAYS,
    live_text: str | None = None,
) -> dict:
    """Evaluate 5-doc shared strategy base freshness and optional website fingerprint drift."""
    today = datetime.date.today()
    if not brand_dir.is_dir() or not (brand_dir / "brand.yaml").is_file():
        return {
            "status": "MISSING",
            "needs_refresh": True,
            "snapshot_checked": False,
            "brand_dir": str(brand_dir),
            "max_age_days": max_age_days,
            "source_refreshed_at": None,
            "age_days": None,
            "fingerprint_match": None,
            "shared_docs": {doc: {"exists": False, "age_days": None} for doc in SHARED_STRATEGY_DOCS},
            "reasons": ["brand.yaml not initialized yet"],
            "recommended_action": "Run /start-here <url> or /growth-diagnosis <url> to initialize ./brand/ and the 5-doc shared strategy base.",
        }

    scalars = parse_manifest_scalar_fields(brand_dir)
    timestamps = parse_manifest_timestamps(brand_dir)
    refreshed_date = parse_date(scalars.get("source_refreshed_at", "") or scalars.get("updated", ""))
    recorded_fp = scalars.get("source_fingerprint")
    live_fp = compute_fingerprint(live_text) if live_text is not None else None

    docs_report = {}
    missing_docs = []
    stale_docs = []
    oldest_doc_age = None

    for doc in SHARED_STRATEGY_DOCS:
        p = brand_dir / doc
        if not p.is_file():
            docs_report[doc] = {"exists": False, "updated": None, "age_days": None}
            missing_docs.append(doc)
            continue
        upd, _ = timestamps.get(doc, (None, None))
        if upd is None:
            try:
                upd = datetime.date.fromtimestamp(p.stat().st_mtime)
            except OSError:
                upd = today
        age = (today - upd).days
        docs_report[doc] = {"exists": True, "updated": upd.isoformat(), "age_days": age}
        if oldest_doc_age is None or age > oldest_doc_age:
            oldest_doc_age = age
        if age > max_age_days:
            stale_docs.append(f"{doc} ({age}d)")

    source_age = (today - refreshed_date).days if refreshed_date else oldest_doc_age
    reasons = []
    status = "FRESH"

    fingerprint_match = None
    if live_fp is not None and recorded_fp:
        fingerprint_match = (live_fp == recorded_fp)
        if not fingerprint_match:
            status = "DRIFTED"
            reasons.append(f"live snapshot fingerprint ({live_fp}) differs from brand.yaml ({recorded_fp})")

    if status != "DRIFTED":
        if missing_docs:
            status = "MISSING"
            reasons.append("missing shared strategy docs: " + ", ".join(missing_docs))
        if source_age is not None and source_age > max_age_days:
            status = "STALE"
            reasons.append(f"source_refreshed_at is {source_age} days old (> {max_age_days}d)")
        elif stale_docs:
            status = "STALE"
            reasons.append("stale shared strategy docs: " + ", ".join(stale_docs))

    url_hint = scalars.get("url") or "<url>"
    snapshot_checked = bool(live_fp is not None and recorded_fp)
    if status != "FRESH":
        action = (
            f"Refresh shared strategy base from {url_hint}: re-read homepage & /pricing via BeatAPI data:web.read, "
            "update changed docs in ./brand/, and bump source_refreshed_at + source_fingerprint in brand.yaml."
        )
    elif not snapshot_checked:
        action = (
            f"Timestamps are within {max_age_days}d (live page snapshot not checked yet); "
            f"pass --live-file <snapshot> from {url_hint} to verify website drift."
        )
    else:
        action = "Shared strategy base is fresh and verified against the live website snapshot; proceed without re-scraping."

    return {
        "status": status,
        "needs_refresh": status != "FRESH",
        "snapshot_checked": snapshot_checked,
        "brand_dir": str(brand_dir),
        "url": scalars.get("url"),
        "max_age_days": max_age_days,
        "source_refreshed_at": refreshed_date.isoformat() if refreshed_date else None,
        "age_days": source_age,
        "recorded_fingerprint": recorded_fp,
        "live_fingerprint": live_fp,
        "fingerprint_match": fingerprint_match,
        "shared_docs": docs_report,
        "reasons": reasons,
        "recommended_action": action,
    }


def format_refresh_markdown(report: dict) -> str:
    lines = [
        f"# Shared Strategy Refresh Check ({report['status']})",
        f"brand dir: {report['brand_dir']} · max age: {report['max_age_days']}d",
        "",
        "| Shared Strategy Document | Present | Updated | Age (days) |",
        "|---|---|---|---|",
    ]
    for doc, info in report["shared_docs"].items():
        lines.append(
            f"| `{doc}` | {'yes' if info['exists'] else 'no'} | "
            f"{info.get('updated') or '—'} | {info['age_days'] if info['age_days'] is not None else '—'} |"
        )
    if report["reasons"]:
        lines.extend(["", "## Triggers", *[f"- {r}" for r in report["reasons"]]])
    lines.extend(["", "## Action", report["recommended_action"]])
    return "\n".join(lines)


def main(argv=None):
    args = parse_args(argv)
    root = Path(args.root)
    brand_dir = resolve_brand_dir(root, args.brand)

    if args.dir_only:
        print(brand_dir)
        return 0

    live_text = args.snapshot_text
    if args.live_file:
        live_text = Path(args.live_file).read_text(encoding="utf-8")

    if args.compute_fingerprint:
        if live_text is None:
            print("error: --compute-fingerprint requires --snapshot-text or --live-file", file=sys.stderr)
            return 2
        print(compute_fingerprint(live_text))
        return 0

    if args.refresh:
        report = inspect_refresh_state(
            brand_dir=brand_dir,
            max_age_days=args.max_age_days,
            live_text=live_text,
        )
        print(json.dumps(report, indent=2) if args.as_json else format_refresh_markdown(report))
        return 0

    if not args.skill_name and not args.skill_file:
        print("error: provide --for <skill-name>, --skill-file <path>, --refresh, or --dir",
              file=sys.stderr)
        return 2

    skill_file = locate_skill_file(args)
    skill_label = args.skill_name or skill_file.parent.name
    if not skill_file.is_file():
        print(f"error: skill file not found: {skill_file}", file=sys.stderr)
        return 2

    fm = extract_frontmatter(skill_file.read_text(encoding="utf-8"))
    reads = parse_reads(fm) if fm else []

    print(f"# Brand Context (skill: {skill_label}, brand dir: {brand_dir})")
    print()

    marketing = brand_dir / "MARKETING.md" if (brand_dir / "MARKETING.md").is_file() else root / "MARKETING.md"
    if marketing.is_file():
        lines = marketing.read_text(encoding="utf-8").splitlines()
        print("## MARKETING.md (standing brief: the user's own words; honour it before every other input)")
        print()
        print("\n".join(lines[:300]))
        if len(lines) > 300:
            print("\n(truncated at 300 lines; ask the user to trim MARKETING.md)")
        print()
    prefs = brand_dir / "preferences.md"
    if brand_dir.is_dir() and prefs.is_file():
        print("## preferences.md (standing preferences: banned words, channels, review rules, budgets)")
        print()
        print(prefs.read_text(encoding="utf-8").rstrip())
        print()

    checks = brand_dir / "checks.md"
    if brand_dir.is_dir() and checks.is_file():
        mine = [ln.strip() for ln in checks.read_text(encoding="utf-8").splitlines()
                if (m := re.match(r"\s*- \[([a-z0-9-]+)\]", ln)) and m.group(1) in ("all", skill_label)]
        if mine:
            print(f"## checks.md ({len(mine)} yes/no checks from the user's own edits: "
                  "answer each against your draft before handing it over, fix every no, "
                  "never show the list; see start-here/references/taste-loop.md)")
            print()
            print("\n".join(mine))
            print()
    gold = brand_dir / "gold" / skill_label
    if gold.is_dir():
        cases = sorted(gold.glob("*.md"), reverse=True)[:3]
        if cases:
            print("## Gold cases for this skill (finished work the user shipped; read the "
                  "newest before writing the same kind of piece)")
            print()
            for c in cases:
                print(f"- {c.relative_to(brand_dir.parent) if brand_dir.parent in c.parents else c}")
            print()

    business = manifest_brand_block(brand_dir)
    if business:
        print("## Business (brand.yaml)")
        print()
        print(business)
        print()

    if not brand_dir.is_dir():
        print("No brand directory found. Proceed standalone. Ask only for what the "
              "task strictly requires.")
        return 0
    if not reads:
        print("This skill declares no brand reads (`metadata.beatcmo.reads` / `metadata.beatapi.reads` is empty). "
              "Proceeding without brand context.")
        print(f"## Keys\nbrand .env present: {'yes' if (brand_dir / '.env').is_file() else 'no'} (per-client keys override the workspace .env; values are never shown)")
        return 0

    timestamps = parse_manifest_timestamps(brand_dir)
    absent = []

    for token in reads:
        name, _, anchor = token.partition("#")
        fname = TOKEN_FILES.get(name, f"{name}.md")
        path = brand_dir / fname
        if not path.is_file():
            absent.append(token)
            continue
        content = path.read_text(encoding="utf-8")
        if anchor:
            section = extract_section(content, anchor)
            if section is None:
                print(f"## {fname}#{anchor}: section not found "
                      f"(file exists; load the full file if the section matters)")
                print()
                continue
            content = section
        updated, owner = timestamps.get(fname, (None, None))
        if updated is None:
            try:
                updated = datetime.date.fromtimestamp(path.stat().st_mtime)
            except OSError:
                updated = datetime.date.today()
        label, note = freshness(updated, owner)
        suffix = f"#{anchor}" if anchor else ""
        print(f"## {fname}{suffix} ({label})")
        if note:
            print(f"> {note}")
        print()
        print(content.rstrip())
        print()

    if absent:
        print(f"## Absent: {', '.join(absent)}")
        print("(Not an error. Consolidate into one status line if mentioned; ask only "
              "what the task strictly requires.)")
    print(f"## Keys\nbrand .env present: {'yes' if (brand_dir / '.env').is_file() else 'no'} (per-client keys override the workspace .env; values are never shown)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
