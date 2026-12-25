# BeatCMO

![BeatCMO — Evidence-First, Multimodal AI CMO for Coding Agents](assets/beatcmo-social-preview.png)

**Your Evidence-First, Multimodal AI CMO for SaaS, AI Products, Developer Tools & Global Websites — 29 specialist CMO skills orchestrated by `/start-here` (`30` skill packages total), powered by one BeatAPI key.**

[English](README.md) · [简体中文](README.zh-CN.md) · [Third-Party Notices](THIRD_PARTY_NOTICES.md)

Most marketing skill repos hand your agent generic copywriting prompts and let it invent search volumes, competitor prices, and conversion claims. **BeatCMO** gives your agent **live eyes** (web search, JS-rendered page reading, 12 live SEO endpoints, 20+ social platforms), **a 5-doc shared strategy base with live website drift detection**, **hard evidence gates** (`raw/` logs, `evidence.json`, automated verification scripts), **creative hands** (image, video, ecommerce video, BGM, moderation, and `model:jev-1.14` buyer-panel scoring), and **human-gated publish/spend/PR safety** — all through **one `BEATAPI_API_KEY`** (with full zero-key baseline support).

Works in **Claude Code, Codex, Cursor, Gemini CLI**, and any Agent Skills host. **MIT licensed.**

Get a key: [beatapi.io/dashboard/apikeys](https://beatapi.io/dashboard/apikeys?utm_source=github&utm_medium=referral&utm_campaign=beatcmo) · Docs: [beatapi.io/docs](https://beatapi.io/docs?utm_source=github&utm_medium=referral&utm_campaign=beatcmo)

---

## Install

Any agent (Claude Code, Codex, Cursor, Gemini CLI, etc.):

```bash
npx skills add BeatAPI/BeatCMO
```

> **Installing a subset?** Include `start-here` (shared brand context, routing, and `.env` resolution) alongside any specialist skill, e.g. `npx skills add BeatAPI/BeatCMO --skill start-here --skill growth-diagnosis`.

Claude Code plugin:

```text
/plugin marketplace add BeatAPI/BeatCMO
/plugin install beatcmo@BeatCMO
```

Optional — connect BeatAPI MCP so every skill calls BeatAPI natively:

```bash
# Claude Code
claude mcp add --transport http beatapi https://beatapi.io/mcp \
  --header "Authorization: Bearer $BEATAPI_API_KEY"
```

<details>
<summary>MCP setup for Cursor, Codex, and Gemini CLI</summary>

- **Cursor** (`.cursor/mcp.json`):
  ```json
  { "mcpServers": { "beatapi": { "url": "https://beatapi.io/mcp", "headers": { "Authorization": "Bearer YOUR_BEATAPI_API_KEY" } } } }
  ```
- **Codex** (`~/.codex/config.toml`):
  ```toml
  [mcp_servers.beatapi]
  url = "https://beatapi.io/mcp"
  bearer_token_env_var = "BEATAPI_API_KEY"
  ```
- **Gemini CLI** (`.gemini/settings.json`):
  ```json
  { "mcpServers": { "beatapi": { "httpUrl": "https://beatapi.io/mcp", "headers": { "Authorization": "Bearer $BEATAPI_API_KEY" } } } }
  ```

</details>

Or copy [`.env.example`](.env.example) to `.env` and set `BEATAPI_API_KEY=sk-...` (or `./brands/<client>/.env` for multi-client isolation).

Start with either:
- `/growth-diagnosis <url>` → evidence-backed executive HTML growth report (`--lang en` default or `--lang zh`)
- `/start-here <url>` → 3-minute onboarding + 5-doc shared strategy base + 9-goal deterministic routing

### Real Output Example (`/growth-diagnosis`)

Run against our own site (`beatapi.io`) — every claim is backed by `raw/` crawl logs and `evidence.json`, passed all 3 automated quality gates (`check_client_html.py`, `check_keywords.py`, `check_evidence.py`), and caught real on-site indexing leaks we fixed directly in production:

![BeatCMO Real Growth Diagnosis HTML Report Preview](assets/beatcmo-diagnosis-preview.png)

---

## The Closed BeatCMO Loop (`SEE → BET → SHIP → LEARN`)

```text
                         ┌──────────────────────────────────────────────────────────────┐
                         │   /start-here (Control Plane · 5-Doc Strategy Base · 9 Goals) │
                         └──────────────┬───────────────┬───────────────┬───────────────┘
                                        ▼               ▼               ▼
STAGE 1: SEE (4)             STAGE 2: BET (4)                STAGE 3: SHIP (19)                   STAGE 4: LEARN (2)
See Reality & Evidence       Position, Price & Stress-Test   Execute Across Growth Channels       Verify & Compound
────────────────────────     ───────────────────────────     ─────────────────────────────────    ────────────────────
• growth-diagnosis ★         • positioning-angles            [Search, Global SEO & AI (6)]        • content-decay-and-links
  (URL → EN/ZH HTML +        • brand-voice                   • keyword-research · seo-content     • performance-review ★
   AI readiness + 3 gates)   • pricing-strategy              • comparison-pages · i18n-seo          (sole writer to
• site-audit                 • launch-stress-test ★          • programmatic-seo · ai-search          ./brand/learnings.md;
• competitive-intel            (jev_buyer_panel.py on        [Conversion, PLG & Retention (5)]       closes all 9 goals)
• audience-research             BeatAPI model:jev-1.14)      • landing-page · direct-response-copy
                                                             • plg-activation-and-paywall
                                                             • churn-and-referrals · lead-magnet
                                                             [Distribution & Creative Studio (8)]
                                                             • creative ★ · launch-distribution
                                                             • paid-ads (Copy + Safe PAUSED Meta API)
                                                             • social-content · content-atomizer
                                                             • long-form-article · email-sequences · newsletter
```

### Four high-leverage AI CMO differentiators
1. **5-Doc Shared Strategy Base + Website Drift Refresh (`brand_context.py --refresh`)** — Initializes `product-information.md`, `marketing-strategy.md`, `competitor-analysis.md`, `brand-voice.md`, and `content-strategy.md` alongside `./brand/` profiles, checks staleness (`>30d`) and live homepage/pricing SHA-256 drift (`source_fingerprint`), and isolates multi-client workspaces under `./brands/<slug>/`.
2. **AI Readiness, Buyer-Prompt Accuracy & Retest Contracts (`/growth-diagnosis`, `/ai-search`, `/site-audit`)** — Audits `/llms.txt` (plain text vs broken SPA HTML shells), `robots.txt` AI search crawlers (`OAI-SearchBot`, `PerplexityBot`, `Claude-SearchBot`), `Organization` + `SoftwareApplication` JSON-LD, and 10–20 buyer prompts for **AI misrepresentations** (stale pricing or wrong limits), ending every diagnosis with a 14/30-day Retest Contract.
3. **Pre-Spend Buyer-Panel Stress Testing + Safe Repo PR Handoff (`/launch-stress-test`)** — Pressure-tests offers and pricing via `jev_buyer_panel.py` (`model:jev-1.14` calibrated `noul`/`choice`/`score`/`box` distributions, explicitly labeled simulated buyer-panel signals) and stages technical/SEO/comparison fixes on local git branches (`fix/beatcmo-*`) or Unified Diff patches for human review.
4. **Closed-Loop Goal Routing (`route.py`)** — All **9 deterministic goals** (`diagnose`, `unsure`, `traffic`, `leads`, `convert`, `saas-cro`, `authority`, `launch`, `retain`) attach a structured `bet_tracking` contract and close with `/performance-review` (the sole writer to `./brand/learnings.md`).

---

## Publish, Spend & Repo Safety Model

BeatCMO is built for autonomous research and drafting with **strict human gates on irreversible actions**:

| Action Surface | Default Autonomous Behavior | Hard Human Safety Gate |
|---|---|---|
| **Content, Social & Email** | Writes finished drafts to `./campaigns/` (`status: draft`); checks DNS (`SPF`/`DKIM`/`DMARC`) | Never publishes posts, sends broadcasts, or activates ESP sequences without explicit approval |
| **Paid Ads (`paid-ads` / `campaign.mjs`)** | Validates minor-unit budgets (`cents`), verifies `adsetId` account ownership, paginates all ads, creates & verifies new ads **`PAUSED` first**, then pauses replaced ads (`--delete-old` opt-in only) | Never flips a campaign or ad set to `ACTIVE`; a human enables spend in Ads Manager |
| **Website Codebase Patches** | Stages `llms.txt`, `robots.txt`, JSON-LD, `hreflang`, and `/vs/` updates on a local branch (`fix/beatcmo-*`) or `.patch` file | Never pushes to `main`, force-pushes, or merges PRs automatically |
| **Credentials & Client Data** | Resolves keys locally via `beatapi_env.py` (`process env > active brand .env > workspace .env`); locks BeatAPI origin to `https://api.beatapi.io` | Never prints key values, commits `.env`/`brands/`/`campaigns/`, or mixes client folders (`PreToolUse` hook) |

---

## Skill Catalog (`/start-here` Control Plane + 29 Specialist CMO Skills)

### Control Plane (1)

| Skill | What it does |
|---|---|
| `start-here` | BeatCMO control plane: 3-minute onboarding, 5-doc shared strategy base, `--refresh` drift check, and 9-goal deterministic routing |

### Stage 1 · SEE — Evidence, Diagnosis & Intelligence (4)

| Skill | What it does |
|---|---|
| `growth-diagnosis` | Audits business model, Central Entity, SEO, AI readiness, buyer prompts, and social distribution into a standalone EN/ZH HTML report backed by 3 verification gates |
| `site-audit` | Crawls the site like Google and AI crawlers do, checks `robots.txt`, sitemaps, `hreflang` reciprocity, and Core Web Vitals, and ranks technical fixes |
| `competitive-intel` | Tears down 3–6 online rivals across positioning, pricing, paid ads, free tools, changelog velocity, and AI citations |
| `audience-research` | Mines Reddit, X, YouTube, G2, Capterra, and GitHub Issues for verbatim customer pain and switching language (`voc.md`) |

### Stage 2 · BET — Positioning, Pricing & Pre-Launch Validation (4)

| Skill | What it does |
|---|---|
| `positioning-angles` | Finds the category angle, unique mechanism, risk-reversal offer, and 12-cell ad matrix built strictly from verified facts |
| `brand-voice` | Extracts a falsifiable voice profile from real pages, social posts, and spoken transcripts so output never sounds generic |
| `pricing-strategy` | Designs value metrics, Good/Better/Best SaaS tiers, AI compute margin guardrails, WTP checks, and legacy price-increase migrations |
| `launch-stress-test` | Runs a 3-lens devil's-advocate board and segmented simulated buyer panel (`jev_buyer_panel.py` via BeatAPI `model:jev-1.14`) before ad spend |

### Stage 3 · SHIP — Search, Global SEO & AI Visibility (6)

| Skill | What it does |
|---|---|
| `keyword-research` | Combines free autocomplete mining and Search Console with BeatAPI live SEO volume/KD into prioritized topic clusters |
| `comparison-pages` | Researches and writes dated, fact-checked `X vs Y` and `Best Alternatives` pages with semantic HTML tables and honest rival verdicts |
| `i18n-seo` | Sizes international markets with country-specific BeatAPI SEO data, transcreates native queries, and verifies `hreflang` + self-canonicals |
| `seo-content` | Writes search- and AI-citation-ready articles grounded in live SERP and AI Overview citation analysis |
| `programmatic-seo` | Validates and generates 50–500 data-backed integration, template, or directory pages that pass strict anti-doorway gates |
| `ai-search` | Audits Share-of-Model and AI misrepresentations across 10–20 buyer prompts and ships answer-block, `llms.txt`, schema, and repo fixes |

### Stage 3 · SHIP — Conversion, PLG & Retention (5)

| Skill | What it does |
|---|---|
| `landing-page` | Architects and ships deployable single-file HTML or Next.js landing/sandbox pages with A/B variants, or tears down live pages |
| `direct-response-copy` | Writes message-matched headlines, offer stacks, and conversion copy through a calibrated 7-dimension scoring loop |
| `plg-activation-and-paywall` | Cuts signup-to-Aha drop-off with seeded sandboxes and checklists, designs state-preserving paywalls/reverse trials, and outputs PostHog/GA4 schemas |
| `churn-and-referrals` | Ships FTC-compliant 2-click cancel save flows, decline-code smart dunning, health-drop interventions, and post-Aha double-sided referrals |
| `lead-magnet` | Validates search demand for ungated free tools (calculators, graders, generators) and builds working interactive quizzes/magnets |

### Stage 3 · SHIP — Distribution & Multimodal Studio (8)

| Skill | What it does |
|---|---|
| `creative` | Produces product stills, UGC/brand video, ecommerce video, BGM, and code-cut motion ads via BeatAPI with Vision QA and `beat-moderation-2.0` |
| `launch-distribution` | Executes T-21 to T+14 launches across Product Hunt, Show HN, Reddit, X, LinkedIn, and vetted AI/SaaS directories with UTM attribution |
| `paid-ads` | Builds cell-mapped Meta, Google, LinkedIn, and TikTok campaigns, stages safe `PAUSED` Meta API ads, and verifies deployed Pixel + Server CAPI |
| `social-content` | Extracts winning niche structures via BeatAPI Social Data and writes original credential-backed X and LinkedIn posts |
| `content-atomizer` | Repurposes one finished article, benchmark, or video into native assets for 2–3 active platforms |
| `long-form-article` | Researches and drafts 3,000–5,000 word playbooks, technical migration guides, and X Articles with verified sources |
| `email-sequences` | Builds welcome, behavioral trial, dunning, launch, and B2B cold outbound sequences with `SPF`/`DKIM`/`DMARC` preflight |
| `newsletter` | Designs and writes owned-audience newsletter editions grounded in live primary sources and ESP per-link click stats |

### Stage 4 · LEARN — Compounding Loop (2)

| Skill | What it does |
|---|---|
| `content-decay-and-links` | Separates rank decay from AI Overview CTR compression, fixes keyword cannibalization via 301s, and wires hub-to-money internal links |
| `performance-review` | Sole writer to `./brand/learnings.md` — verifies BET predictions and channel incrementality against Stripe, GSC, GA4, and PostHog truth |

---

## One-Key BeatAPI Stack

| Capability | BeatAPI Endpoints / MCP Tools | Baseline (Zero Keys) |
|---|---|---|
| **Web Search & Research** | `data:web.search` (`$0.005`), `data:web.research` (`$0.05`) · MCP `web_search`, `web_research` | Agent built-in WebSearch |
| **Page Reading & Site Maps** | `data:web.read` (`$0.002`/page), `data:web.map` (`$0.001`/page) · MCP `web_read`, `web_map` | Agent built-in WebFetch |
| **Live SEO Data** | 12 `data:seo.*` endpoints (volume, KD, ideas, DR, traffic, top pages, competitors, backlinks) | Free Google Autocomplete (`suggest.py`) + crawler (`crawl_audit.py`) |
| **Social Data (20+ Platforms)** | X/Twitter, Reddit, YouTube, Instagram, TikTok, LinkedIn, Threads, Xiaohongshu, Douyin, Bilibili, WeChat, Weibo, Zhihu | Public pages only (login-walled hosts skipped) |
| **AI Images** | `model:nano-banana-2` (`$0.02+`), `nano-banana-pro`, `gpt-image-2.6-flare/sunburst`, `seedream-5.5`, `qwen-image-2.1`, `kling-image-v4`, `minimax-h3-image` | Prompt-only mode |
| **AI Video & Workflows** | `model:seedance-2.5` / `2`, `kling-v4` / `v3`, `veo-3.1`, `minimax-h3`, `wan-3.0`, `workflow:ecommerce-video`, `workflow:video-analysis`, `workflow:music-video` | Prompt-only mode + local HyperFrames (Apache-2.0) |
| **Audio, Moderation & Scoring** | `model:suno-v6` (`$0.10`), `model:beat-moderation-2.0`, `model:jev-1.14` (`jev_buyer_panel.py`) | Manual / local-model simulated estimate |

Customer-owned SaaS connections (Meta Ads, Google Ads, GA4, PostHog, Search Console, ESPs, schedulers) remain optional direct connections — see [TOOLS.md](TOOLS.md) and [SYSTEM-GUIDE.md](SYSTEM-GUIDE.md).

---

## Verification & Packaging

```bash
bash _system/scripts/doctor.sh
python3 -m unittest discover -s tests -v
bash tests/install_path_test.sh
bash tests/hooks_test.sh
bash _system/scripts/check_banned.sh .
python3 _system/scripts/refresh_check.py $(cat tests/ttl_files.txt)
bash _system/scripts/package.sh                 # builds dist/BeatCMO-1.0.0.zip
bash skills/creative/scripts/verify_models.sh   # keyless live check against BeatAPI
```

---

## License, Contributing & Attribution

MIT License. See [LICENSE](LICENSE), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), and [CONTRIBUTING.md](CONTRIBUTING.md).

Built by [BeatAPI](https://beatapi.io?utm_source=github&utm_medium=referral&utm_campaign=beatcmo). Incorporates MIT-licensed foundations and concepts adapted from:
- [boringmarketer/boring-marketing-skills](https://github.com/boringmarketer/boring-marketing-skills) (MIT)
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT)
- [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) (MIT)
- [nowork-studio/notfair-plugin](https://github.com/nowork-studio/notfair-plugin) (MIT — Toprank Contributors)
- [AgriciDaniel/claude-blog](https://github.com/AgriciDaniel/claude-blog) (MIT — AgriciDaniel)
- [ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills) (MIT — Single Grain)
