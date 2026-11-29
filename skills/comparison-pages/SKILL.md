---
name: comparison-pages
description: Research, fact-check, and ship high-converting "X vs Y" and "Best X Alternatives" comparison pages for SaaS, AI products, developer tools, and e-commerce brands — grounded in dated BeatAPI reads of live competitor pricing/docs, real switching VoC, semantic HTML comparison tables for buyers and LLMs, and honest "when to pick Rival" verdicts.
when_to_use: comparison pages, competitor comparison page, X vs Y page, alternatives page, versus page, switching landing page, best alternatives page
argument-hint: "[competitor name or URL, 'alternatives <leader>', or 'hub' for top 5 rivals]"
metadata:
  beatapi:
    version: 1.0.1
    layer: execution
    reads: [product-information, brand-manifest, positioning#chosen-angle, voice-profile#voice-summary, competitors, competitor-analysis, voc, keyword-plan, learnings]
    writes: [assets]
    optional-keys: [BEATAPI_API_KEY]
    enhances_with:
      - toolset: seo-data
        gains: "validates search volume and difficulty for '<rival> alternative', '<rival> pricing', and '<us> vs <rival>' via BeatAPI SEO Data"
      - toolset: web-scrape
        gains: "reads live competitor /pricing, /features, and /docs pages via BeatAPI Web Read so every table cell is dated and verified"
      - toolset: social-data
        gains: "mines real switching complaints on Reddit, X, and G2 via BeatAPI Social Data"
---

# Comparison & Alternative Pages (`comparison-pages`)

Visitors searching `"<Competitor> alternative"`, `"<Competitor> pricing"`, or `"<Us> vs <Competitor>"` already understand the category, hold an approved budget, and are actively building a shortlist—or asking ChatGPT and Perplexity to build one for them. Most vendor comparison pages squander that intent with green-checkmark propaganda that claims 12-for-12 wins and quotes two-year-old competitor prices. Buyers spot the dishonesty in five seconds, and LLMs skip unsubstantiated tables. This skill ships **dated, verifiable, asymmetric-honesty comparison pages** that convert skeptical switchers and earn AI search citations.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for comparison-pages`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If unavailable, read `reads:` directly. Ask only for our product URL and the target rival name/URL if absent from `competitors.md`.)

## Modes

| Trigger | Mode | Output |
|---|---|---|
| Single rival (`"Northpeak vs Zapier"`) | **1v1 VERSUS PAGE** (`/vs/<rival-slug>`) | Full copy + semantic `table.html` + JSON-LD + optional local repo PR patch |
| Market leader (`"Zapier alternatives"`) | **MULTI-VENDOR ALTERNATIVES GUIDE** (`/alternatives/<rival-slug>`) | Honest 5–7 tool buyer's matrix (including us + real peers, each routed to a specific buyer fit) |
| `"hub"` or cluster from `/keyword-research` / `/programmatic-seo` | **COMPARISON HUB ARCHITECTURE** (`/compare` + prioritized 5–10 spoke queue) | Demand-ranked matrix + shared verification schema + Batch 1 pages |

---

## Phase 1: Live Fact-Checking & Switching VoC (Zero Memory Claims)

Never write a competitor price, limit, or missing-feature claim from model memory—inaccurate claims create legal/reputational blowback and destroy buyer trust:

1. **Demand & SERP shape:** when `BEATAPI_API_KEY` (or BeatAPI MCP) is available, call `data:seo.keyword_overview` and `data:seo.keyword_difficulty` on `<rival> alternative`, `<rival> alternatives`, `<us> vs <rival>`, `<rival> vs <us>`, and `<rival> pricing`. Call `data:web.search` on the primary query to inspect whether Google ranks 1v1 vendor pages, third-party G2/Reddit threads, or multi-tool roundups—match the page shape to the SERP (`1v1` vs `Alternatives roundup`).
2. **Dated live product verification:** call `data:web.read` (`POST https://api.beatapi.io/v1/web/read`, `$0.002`/page) on **our own** `/pricing` and docs AND the **competitor's** live `/pricing`, `/security`, and core feature docs (fallback: `WebFetch`). Record every verified tier price, billing unit, limit, and URL with today's `YYYY-MM-DD` date in `./campaigns/comparison-<rival>/notes.md`. Any fact that cannot be confirmed on a public URL is omitted—never marked `"No"` by guess.
3. **Verbatim switching triggers:** check `voc.md` first; when `BEATAPI_API_KEY` is set, query BeatAPI Social Data (`reddit`, `twitter`) and web search for `"switched from <rival>"`, `"leaving <rival>"`, and `"<rival> overage"` to find the 3 workflow/billing wedges that actually make buyers move.

---

## Phase 2: High-Trust Page & Table Architecture (Human + AI-Liftable)

### 1. Above-the-Fold Symmetric Verdict (`<= 120 words`)
Immediately under the `H1`, publish a self-contained verdict block an executive or LLM can lift verbatim:
- **Choose `<Our Product>` when:** 2–3 concrete workflow, architecture, or billing scenarios backed by verified product mechanics.
- **Stay with / Choose `<Rival>` when:** 2–3 genuine scenarios where the competitor's ecosystem, legacy integrations, or enterprise footprint is objectively stronger.

### 2. Semantic HTML Comparison Table (`<table>`, Never an Image)
Search crawlers and AI answer engines parse HTML `<table>` cells directly; PNG comparison graphics are invisible to citation extractors and unreadable on 375px phones. Enforce these markup rules in `table.html`:
- Proper `<table>`, `<caption>` (carrying `Pricing & capabilities verified on YYYY-MM-DD from published vendor docs`), `<thead>` with `<th scope="col">`, and `<tbody>` with `<th scope="row">`.
- **Replace binary `✓ / ✗` propaganda with specific facts:** instead of `Retries: ✓ vs ✗`, write `Webhook retry billing: Included free (exponential backoff) vs Counts as 1 task per retry step on Pro`.
- Cover **8–10 buyer-deciding rows**: primary billing unit, entry paid tier, cost at realistic mid-scale workload (worked math!), free tier/sandbox terms, core workflow differentiator, key ecosystem/integrations, security/SSO gate, and migration effort.

### 3. Three Job-to-be-Done Deep Dives + Total-Cost Scenario
Compare the two products on the **3 real operational moments** surfaced in Phase 1 switching VoC (e.g., *1. Debugging a failed multi-step webhook at 2am · 2. Monthly bill math at 100,000 events · 3. Inviting 12 cross-functional viewers*). Include one transparent worked monthly cost calculation with stated assumptions (`"Assumes 50,000 events × 6 steps; adjust with your own volume"`).

### 4. Mandatory `"When <Rival> Is the Better Fit"` Section
Dedicate an explicit `H2` to who should **not** switch to us yet (e.g., *"Stay on Zapier if your non-technical marketing team relies on 40+ niche long-tail SaaS connectors we don't maintain natively and runs under 2,000 tasks/month"*). Disqualifying bad-fit switchers increases conversion among right-fit buyers and prevents 30-day churn.

### 5. Zero-Drama Migration Block & Contextual CTA
Switching friction—not feature preference—is the #1 killer of bottom-of-funnel comparison pages. Specify exact migration steps, importer/API compatibility, dual-run/shadow testing (`"Keep <Rival> running while you test 1 workflow in parallel for 48 hours"`), and a message-matched CTA (`"Import a <Rival> workflow JSON in 3 minutes — no card"`).

### 6. Buyer FAQ (`4–6 Questions`) + Valid Schema
Answer real switching questions (`Can I import existing configs?`, `How does contract buyout / annual billing work?`, `Where do you store customer payloads?`) and output valid `WebPage` + `FAQPage` JSON-LD (no fabricated star ratings; no trademark misuse in paid ad headlines if `/paid-ads` bids on this page).

### 7. Local Repo Branch / Patch Handoff (When Run Inside a Website Repo)
If the current workspace contains the live marketing site codebase (Next.js, Astro, MDX, Hugo), offer to stage the comparison route on a **local git branch** (`fix/beatcmo-vs-<rival-slug>`) or save a clean Unified Diff patch in `./campaigns/comparison-<rival>/patches/`—**never push to `main` or merge without human review**.

---

## Phase 3: Internal Calibration Rubric (Silent 1–10 Gate)

Score privately across five dimensions before presenting (rewrite any `< 8`):
- **Factual Verification & Dating:** 100% of rival prices, caps, and feature claims trace to live URLs fetched in Phase 1 with `YYYY-MM-DD` dates; zero guessed `"No"` cells.
- **Asymmetric Credibility:** opening verdict and dedicated section name real cases where `<Rival>` wins; zero snarky adjectives.
- **Table Extractability:** semantic HTML `<table>` with `<caption>`, `<th scope="col/row">`, concrete cell strings (not bare checkmarks), and mobile horizontal-scroll wrapper.
- **Switching Friction Removal:** concrete migration path (time, import steps, parallel shadow test) + matched CTA.
- **SEO & AI-Citation Readiness:** exact target query in `<title>`, `<h1>`, URL slug, and 60-word verdict; valid JSON-LD; internal links from `/pricing` and relevant blog posts specified.

## Worked SaaS Example (Illustrative — Sample Company `Northpeak AI`)

- **Target route:** `/vs/zapier` (`northpeak ai vs zapier`, `zapier pricing alternative`).
- **Live facts anchored:** Compared Zapier's per-task multi-step metering against `Northpeak AI`'s per-completed-run metering at `10k`, `50k`, and `250k` monthly webhook runs, dated visibly under `<caption>`.
- **Honest concession:** Explicitly recommended staying on Zapier for teams needing 7,000+ point-and-click consumer app connectors at `< 2,000 tasks/mo`, while routing high-volume webhook/CRM ops teams (`20k+ runs/mo`) to Northpeak's 3-minute JSON importer.
- **30-Day Retest Contract (`/performance-review` + `/ai-search`):** GSC impressions/clicks on `/vs/zapier`, AI citation state on `"zapier alternatives for high-volume webhooks"`, and `page_view -> signup_completed` conversion rate.

## Output

Write files first (`start-here/references/output-format.md`):
- `./campaigns/comparison-<rival-slug>/page.md` (full SEO metadata, copy, JSON-LD, internal-link plan, 30-day retest contract)
- `./campaigns/comparison-<rival-slug>/table.html` (responsive semantic HTML comparison table)
- `./campaigns/comparison-<rival-slug>/notes.md` (dated source URLs, BeatAPI SEO volumes, VoC quotes, rubric check)
- Append one line to `./brand/assets.md`

**What's next:**
- `/landing-page`: integrate `page.md` and `table.html` into a deployable static or Next.js route (~15 min)
- `/content-decay-and-links`: add contextual internal links from high-traffic blog posts to `/vs/<rival-slug>` (~15 min)
- `/paid-ads`: launch high-intent competitor search ads pointing to this page (without rival trademarks in ad copy) (~20 min)
- `/performance-review` & `/ai-search`: verify search indexing, AI citations, and switcher signup conversion at Day 30 (~15 min)

## When the user edits your work

Apply the edit, save a gold case to `./brand/gold/<this skill>/` and 1–3 checks to `./brand/checks.md`, and confirm in one line (`${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`).
