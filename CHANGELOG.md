# Changelog

## 1.0.1 — Cross-Host, Gate & Pipeline Hardening (2026-11-29)

Maintenance and reliability release incorporating dual-model technical, security, and cross-host DX audits:

### Fixed
- **Site Audit & Report Renderer Crashes:** Fixed `_beatapi_env` alias `NameError` in `skills/site-audit/scripts/crawl_audit.py` default BeatAPI render path and missing `import sys` in `skills/growth-diagnosis/scripts/render_html.py`.
- **X Posts → Social Metrics CLI Pipeline:** Added `--metrics-format` to `normalize_x_posts.py` and automatic normalized-list coercion in `social_metrics.py` so the documented two-step CLI pipeline runs end-to-end without `TypeError`.
- **Evidence, Keyword & HTML Gates:** Tightened `check_evidence.py` to verify sub-100% and decimal percentages plus multi-currency amounts (`$/€/£/¥/₹`); fixed `check_keywords.py` zero-key false failures when no search-volume column exists and added Chinese `万`/`亿` parsing; narrowed overly broad `BANNED_ZH` phrases in `check_client_html.py`.
- **Buyer Panel Integrity:** `jev_buyer_panel.py` now fails cleanly on 0 valid answers instead of reporting `live-simulated` success with `null` aggregates, and surfaces `valid_personas` / `partial` counts.
- **Routing & Multi-Host Detection:** Added CJK token/bigram matching in `route.py --request` (e.g., `增长诊断`), wired `ai-search` into the `traffic` goal, fixed `OTHER_PRODUCER["content-strategy"]`, surfaced `missing_skills` on partial installs, added Codex/Cursor/Gemini CLI detection in `capability.py`, and extended read-only MCP config checks in `beatapi_env.py`.
- **Multi-Client Safety & Memory Bounds:** Added strict brand-slug validation across `beatapi_env.py` and `brand_context.py`, made `verify_models.sh` honor `./brands/active`, bounded `deflate`/gzip decompression in `crawl_audit.py`, capped streaming media downloads at 50 MB in `ad_library.py`, and restricted `package.sh` to git-tracked checkouts.
- **Model Registry Sync:** Updated `model:seedance-2.5-flash` 8s pricing (`$0.4777` 480p / `$1.0273` 720p) and resolution enum (`480p|720p`) in `MODEL_REGISTRY.md` to match live BeatAPI inspect output.

### Added
- Non-Claude-Code fallback notes for `${CLAUDE_SKILL_DIR}` across all 30 skills, minimal `.env` fallback in 4 standalone scripts, and `.env.example`.
- Open-source contributor kit (`CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/`, `.github/PULL_REQUEST_TEMPLATE.md`), multi-host MCP setup snippets and single-skill install guidance in `README.md` / `README.zh-CN.md`, a 16:9 `beatapi.io`-aligned social share graphic (`assets/beatcmo-social-share.png`), and 13 new regression tests (`tests/test_v101_fixes.py`, 130 tests total).

## 1.0.0 — BeatCMO Initial Release (2026-11-27)

First open-source release of **BeatCMO** (`BeatAPI/BeatCMO`) — **29 specialist AI CMO skills orchestrated by `/start-here` (`30` skill packages total)** across **9 deterministic growth goals** (`diagnose`, `unsure`, `traffic`, `leads`, `convert`, `saas-cro`, `authority`, `launch`, `retain`), powered by BeatAPI's unified gateway (`https://api.beatapi.io`) and remote MCP (`https://beatapi.io/mcp`).

### Highlights
- **Closed `SEE → BET → SHIP → LEARN` Operating Loop:** All 9 deterministic workflows in `route.py` attach a structured `bet_tracking` retest contract and close with `/performance-review` (the sole writer to `./brand/learnings.md`).
- **5-Doc Shared Strategy Base + Live Drift Refresh (`brand_context.py --refresh`):** Initializes `product-information.md`, `marketing-strategy.md`, `competitor-analysis.md`, `brand-voice.md`, and `content-strategy.md`, detecting `>30`-day staleness and live homepage/pricing SHA-256 drift (`source_fingerprint`).
- **Flagship Company Growth Diagnosis (`/growth-diagnosis`):** Standalone, offline-readable HTML executive growth reports in English (`--lang en`) and Simplified Chinese (`--lang zh`), auditing Central Entity, live SEO, AI readiness (`/llms.txt`, AI crawlers, JSON-LD, 10–20 buyer-prompt accuracy checks), and 20+ social platforms, enforced by three automated pre-delivery gates (`check_client_html.py`, `check_keywords.py`, `check_evidence.py`).
- **Deep SaaS, PLG & Global SEO Playbooks:** Consolidated and deepened `pricing-strategy`, `plg-activation-and-paywall` (onboarding + contextual paywalls + PostHog/GA4 event schema), `lead-magnet` (search-validated ungated free tools + interactive apps), `comparison-pages`, `i18n-seo` (automated `crawl_audit.py` `hreflang` reciprocity checks), `churn-and-referrals`, `content-decay-and-links`, and `launch-distribution`.
- **Pre-Launch Buyer-Panel Stress Testing (`/launch-stress-test`):** Hostile 3-lens executive board + `jev_buyer_panel.py` powered by BeatAPI `model:jev-1.14` (`noul`/`choice`/`score`/`box`), clearly labeled as simulated buyer-panel signals.
- **Publish, Spend & Repo Safety Model:** Locked `https://api.beatapi.io` origin (`beatapi_env.py`), `PAUSED`-first Meta Marketing API ad creation and safe `--replace-ads` rotation (`skills/paid-ads/scripts/campaign.mjs`), local git branch/diff patch handoff (`fix/beatcmo-*`), and multi-client write isolation (`automations/hooks/hooks.json`).
