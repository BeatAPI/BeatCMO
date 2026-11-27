# System Guide: How BeatCMO Works

This guide explains how BeatCMO onboards an online business, maintains your **5-doc shared strategy base** and `./brand/` memory, routes across **9 deterministic goals** and **29 specialist CMO skills** orchestrated by `/start-here` (`30` skill packages total), and enforces human-in-the-loop safety gates.

## Install

| Path | Command | Where skills land |
|---|---|---|
| Any agent (Claude Code, Codex, Cursor, Gemini CLI, etc.) | `npx skills add BeatAPI/BeatCMO` | `.agents/skills/<name>/` in your project, with `.claude/skills/<name>` linked to it for Claude Code. Add `-g` for global install. |
| Claude Code plugin | `/plugin marketplace add BeatAPI/BeatCMO` then `/plugin install beatcmo@BeatCMO` | Plugin cache (`/beatcmo:start-here`). Client-isolation and asset-manifest hooks load automatically. |
| Installer script | `bash _system/scripts/install.sh` from a clone | `~/.claude/skills/` plus `~/.claude/_system/` |

The shared runtime scripts (`brand_context.py`, `capability.py`, `route.py`, `beatapi_env.py`) ship inside `skills/start-here/scripts/` (mirrored byte-for-byte from `_system/scripts/`) so every install layout resolves them via `${CLAUDE_SKILL_DIR}/../start-here/scripts/...`.

## How the Closed Loop Works (`SEE → BET → SHIP → LEARN`)

1. **Onboard & Shared Strategy Base (`/start-here`):** Share a product URL. The 3-minute Lite Read scrapes the live homepage, `/pricing`, docs, `/llms.txt`, and public reviews, then writes `brand.yaml` (with `source_refreshed_at` + `source_fingerprint`) alongside the **5-doc shared strategy base** (`product-information.md`, `marketing-strategy.md`, `competitor-analysis.md`, `brand-voice.md`, `content-strategy.md`). Say **`deep`** to dispatch 4 parallel research agents (`skills/start-here/references/deep-foundation.md`).
2. **Automatic Staleness & Drift Detection (`brand_context.py --refresh`):** Before relying on saved context, `/start-here` checks whether `source_refreshed_at` is `>30` days old or whether live homepage/pricing copy drifted from `source_fingerprint`. When pricing or positioning changes on your website, BeatCMO refreshes the shared strategy docs first so downstream copy never quotes stale tiers.
3. **Deterministic 9-Goal Routing (`route.py`):** Route by outcome across all **9 goals** (`diagnose`, `unsure`, `traffic`, `leads`, `convert`, `saas-cro`, `authority`, `launch`, `retain`). Every goal plan automatically prepends missing foundation steps, attaches a structured `bet_tracking` retest contract, and ends with `/performance-review`.
4. **Selective Context Loading (`brand_context.py`):** Every skill loads ONLY the files declared in its frontmatter `reads:` (`metadata.beatcmo` or `metadata.beatapi`), writes deliverables to `./campaigns/<name>/`, and appends to `./brand/assets.md`.
5. **Compounding Memory (`/performance-review`):** Ingest real Stripe/billing denominators, GSC queries, GA4/PostHog cohorts, or ad exports. `/performance-review` is the **sole writer** to `./brand/learnings.md`, turning confirmed and refuted bets into priors every generator skill applies on the next run.

## Publish, Spend & Repo Safety Model

- **Local drafts first:** Social posts, newsletters, blog articles, and email sequences save as local files (`status: draft`); ESP pushes create inactive drafts only after confirmation.
- **Zero unapproved ad spend:** `skills/paid-ads/scripts/campaign.mjs` verifies ad-account ownership, paginates existing ads completely, creates and read-verifies new ads **`PAUSED` first**, and pauses old ads by default (`--delete-old` is opt-in). Turning spend `ACTIVE` is always a human decision in the ad platform UI.
- **Safe local git branches / Unified Diffs:** When run inside a website repository, `/growth-diagnosis`, `/site-audit`, `/ai-search`, `/i18n-seo`, `/comparison-pages`, and `/content-decay-and-links` stage code/schema/`llms.txt` fixes on a local branch (`fix/beatcmo-*`) or `.patch` file—never pushing to `main` or merging PRs automatically.
- **Simulated vs. empirical truth:** Pre-launch persona scores in `/launch-stress-test` (`jev_buyer_panel.py`) carry a mandatory `SIMULATED BUYER-PANEL SIGNALS` banner and are never conflated with real customer data.

## One-Key BeatAPI Acceleration

All **30** skill packages (`/start-here` + **29** specialist CMO skills) run at baseline with zero keys using your agent's built-in web tools. Adding **one** `BEATAPI_API_KEY` (resolved in priority order `process env > active brand .env > workspace .env`, or via connected BeatAPI MCP at `https://beatapi.io/mcp`) unlocks:

- **Web Search & Page Reading (`web-search`, `web-scrape`):** `data:web.search`, `data:web.read`, `data:web.map`, `data:web.research`
- **Live SEO Data (`seo-data`):** 12 `data:seo.*` endpoints (volume, difficulty, ideas, domain overview, DR, traffic, ranked keywords, top pages, competitors, backlinks)
- **Social Data (`social-data`):** 20+ platforms (X, Reddit, YouTube, Instagram, TikTok, LinkedIn, Threads, Xiaohongshu, Douyin, Bilibili, WeChat, Weibo, Zhihu)
- **AI Creative & Decisioning (`creative`):** 32 verified capabilities across image, video, Suno v6 music, ecommerce video workflows, `model:beat-moderation-2.0`, and `model:jev-1.14`

See [TOOLS.md](TOOLS.md) for setup and optional customer-owned SaaS connections.

## Workspace Files (`./brand/` and `./campaigns/`)

Runtime directories (`./brand/`, `./brands/`, `./campaigns/`, `dist/`, `.env*`) live in your project workspace and are gitignored in this repository:

| File | Written by | Purpose |
|---|---|---|
| `brand.yaml` | `/start-here`, `/growth-diagnosis` | Manifest: name, URL, Central Entity, `source_refreshed_at`, `source_fingerprint`, file timestamps |
| `product-information.md` | `/start-here`, `/growth-diagnosis` | Shared strategy doc 1: verified tiers, value metric, free tier/sandbox, integrations, security |
| `marketing-strategy.md` | `/start-here`, `/positioning-angles`, `/growth-diagnosis` | Shared strategy doc 2: Central Entity, ICP, primary wedge, active growth bets |
| `competitor-analysis.md` | `/start-here`, `/competitive-intel`, `/growth-diagnosis` | Shared strategy doc 3: peer positioning/pricing matrix and exploitable gaps |
| `brand-voice.md` & `voice-profile.md` | `/start-here`, `/brand-voice` | Shared strategy doc 4 + full exhibit-backed voice profile and platform adaptations |
| `content-strategy.md` & `keyword-plan.md` | `/start-here`, `/keyword-research`, `/growth-diagnosis` | Shared strategy doc 5 + prioritized search/AI topic clusters (`NOW` / `NEXT` / `HOLD`) |
| `positioning.md` | `/start-here`, `/positioning-angles` | Chosen angle, claim-gated offer, guarantee, mechanism, and VoC bank |
| `audience.md` & `voc.md` | `/start-here`, `/audience-research` | Buyer segments, watering holes, and verbatim customer quotes with URLs |
| `competitors.md` | `/start-here`, `/competitive-intel` | Detailed competitor profiles and `Watch baseline` |
| `creative-kit.md` | `/creative` | Visual identity: palette, typography, style locks, reference images |
| `social-canon.md` | `/social-content` | Niche structural weights, personal credential bank, and owned-topic ledger |
| `stack.md` & `preferences.md` | `/start-here` / user | Active goal, detected toolset names (never key values), standing rules, budget caps |
| `checks.md` & `gold/<skill>/` | Taste loop (`skills/start-here/references/taste-loop.md`) | User-edit checks and shipped gold-standard examples |
| `assets.md` | Every skill (append-only) | Deliverable registry |
| `learnings.md` | `/performance-review` **only** (append-only) | Data-backed priors (`n=` + `source:`) applied by every generator skill |

Overwriting any profile file archives the previous version to `./brand/.history/`.

## Agency Mode (Multi-Client Isolation)

- Run `"new client acme.com"` to scaffold `./brands/acme/` and point `./brands/active` to `acme`.
- Store client-specific keys in `./brands/acme/.env` (automatically prioritized over workspace `.env` by `beatapi_env.py` and `capability.py`).
- Plugin `PreToolUse` hooks block accidental writes to non-active client directories (`automations/hooks/hooks.json`).
- Run `route.py --all-brands --goal <goal>` for isolated cross-client workflow plans.
