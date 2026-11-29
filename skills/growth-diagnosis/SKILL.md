---
name: growth-diagnosis
description: Diagnose any company's growth from its public URL — clarify product, buyers, pricing, and Central Entity, then audit Search, AI visibility, and Social distribution via BeatAPI against business-matched competitors, outputting a clean client-ready HTML report (English or Chinese) backed by raw evidence checks and a three-role review. Use when auditing a business, preparing a growth diagnosis, researching a prospect, or producing an executive HTML growth report.
when_to_use: growth diagnosis, diagnose this company, diagnose this site, company growth audit, client growth report, HTML growth report, prospect diagnosis, full growth teardown, 增长诊断, 出海增长诊断
argument-hint: "[company URL or domain] [--lang en|zh]"
metadata:
  beatapi:
    version: 1.0.1
    layer: foundation
    reads: [brand-manifest, product-information, marketing-strategy, positioning, competitors, competitor-analysis, keyword-plan]
    writes: [brand-manifest, product-information, marketing-strategy, competitor-analysis, content-strategy, positioning, competitors, keyword-plan, assets]
    optional-keys: [BEATAPI_API_KEY]
    enhances_with:
      - toolset: web-scrape
        gains: "reads full pages, pricing, sitemaps, robots.txt, and llms.txt"
      - toolset: seo-data
        gains: "pulls live keyword volume, difficulty, site traffic, DR, top pages, and backlinks"
      - toolset: social-data
        gains: "reads real posts, founder accounts, and third-party mentions across 20+ social platforms"
---

# Company Growth Diagnosis

Turn a single public URL into an executive, evidence-backed **standalone HTML growth
diagnosis** (English by default; Chinese when `--lang zh` or requested in Chinese) that any
founder or growth lead can read in 10 minutes — and automatically feed the verified facts
into `./brand/` so every downstream BeatCMO skill can act on the findings immediately.

**Core pipeline:** URL → business & Central Entity → Search & AI visibility → Social &
founder/third-party distribution → 3-role competitor teardown → 1–3 prioritized bets +
deferrals → standalone HTML → 3 automated gates → 3-role review → optional `./brand/` sync.

**Client-report boundary (hard):** Research runs on BeatAPI, and all raw calls, costs,
and logs live in `raw/_calls.jsonl` and `case-log.md`. The client HTML report NEVER
mentions API tools, vendors, per-call costs, internal workflows, or review rounds.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for growth-diagnosis`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If the script or python3 is unavailable, read the files named in `reads:` directly. If
diagnosing an external prospect, never overwrite the active brand's `./brand/` folder;
save under `./campaigns/diagnosis-<company-id>/`.)

## Step 0: Case Workspace & Logging

Create `./campaigns/diagnosis-<company-id>/`:

```text
raw/              Raw API responses and fetched pages; _calls.jsonl logs every call
evidence.json     Structured claim-to-source ledger (verified by check_evidence.py)
render-data.json  Structured report payload (input to render_html.py)
<company-id>.html Standalone client-facing HTML report (offline-readable)
case-log.md       Internal log: date, target market, sample scope, spend, gate exit codes, review rounds
```

## Step 1: Verify Identity & Understand the Business

1. Confirm company, product, domain, and official accounts belong to the same entity.
   Never attribute by name similarity alone; if identity is unverified, scope the report
   to the domain and state that upfront.
2. Read the homepage, pricing, core feature/solution pages, About (Entity Home), 1–2
   scenario pages, FAQ/login, plus `/sitemap.xml`, `/robots.txt`, and `/llms.txt`:
   - **Technical & AI Readiness accessibility:** check whether `robots.txt` allows major search and AI
     crawlers (`GPTBot`, `OAI-SearchBot`, `PerplexityBot`, `ClaudeBot`, `Claude-SearchBot`, `CCBot`), whether initial no-JS
     HTML exposes core copy, pricing, and `Organization` + `SoftwareApplication` JSON-LD (`sameAs`), whether `/sitemap.xml` is valid, and whether `/llms.txt` (if present) returns
     clean plain text rather than an SPA HTML shell.
   - **Cross-channel entity consistency:** compare homepage, About page, LinkedIn,
     product directories, and creator bios to check if category, audience, and core job
     match cleanly.
3. Answer five plain-language business questions at the top of the report, explicitly
   naming the **Central Entity** (category + core job for paying buyers):
   - What the product is and the real job it solves (`Central Entity`);
   - Who uses it vs. who pays (separate observed buyers from inferred segments);
   - How it charges and why customers keep paying (pricing != revenue);
   - Current acquisition channels (`Channel | Observed Role | Evidence`), distinguishing
     primary traffic drivers from emerging experiments;
   - End-to-end discovery → trial → paid path, including free-tier limits, waitlists,
     self-serve vs. sales-assisted tiers, and BYOK/credit structure (`business.access`).
4. State the single **business question** for this diagnosis: who to win next, via which
   demand and channel, and with what deliverable proof. Every later API call serves this.

## Step 2: Question-Driven Research via BeatAPI

Load `references/research-map.md` and `references/beatapi.md` before querying.

- **Search → Inspect → Run:** discover and verify contracts before running. Never guess
  an endpoint ID.
- **Save every raw response:** run `${CLAUDE_SKILL_DIR}/scripts/beatapi_call.py` so every
  response lands in `raw/` and logs to `raw/_calls.jsonl` with daily idempotency keys.
- **Start small:** pull 10–30 rows first; stop pulling once extra data stops changing the
  decision.
- **Unknown != zero:** if an endpoint returns `has_data: false`, empty results, or a
  block, record "Unknown (reason)" — never turn missing data into zero.
- **Public data != first-party analytics:** real search clicks, signup attribution, ad
  spend, retention, and revenue require the company's own analytics; label them as
  "requires first-party access."
- **No-key fallback:** if `BEATAPI_API_KEY` is unset, run from built-in web search/fetch,
  label estimates clearly in `limits`, and note that live SEO/social data was unavailable.

## Step 3: Search & AI Visibility Audit

Order: site traffic geography/language → target-market brand & 3 core commercial demand
clusters (category, alternatives/comparisons, task/template queries) → sitemap & landing
page audit → backlinks & technical blockers only where they change the decision.

Load `references/methodology.md` to avoid common misreads (low keyword coverage != zero
traffic; sitemap count != indexed pages; total visits != search visits).

Mandatory checks:
- **Separate site-wide traffic estimates from single-country keyword samples**; never
  blend different geographies or metrics.
- **Classify `/sitemap.xml` into three buckets:** (1) core Central Entity pages (use-case,
  solution, comparison pages), (2) **Central-Entity-aligned free tools / calculators /
  templates** (high-intent utility moat less vulnerable to AI Overview click loss), and
  (3) **off-core generic traffic pages** (unrelated model/utility pages that dilute
  topical authority).
- **Check core landing pages for 3 structural signals:** front-loaded answer & pricing
  clarity, clean HTML comparison tables (easily parsed by search and AI), and clean
  separation between educational reference pages and high-intent comparison/CTA pages.
- **Check page age before diagnosing "not ranking"**: newly published pages need time
  before blaming domain authority.
- **Top Buyer-Prompt & AI Misrepresentation Check (10–20 buyer-intent prompts):** sample
  category (`"best <category> for <ICP>"`), comparison (`"<company> vs <peer>"`, `"<peer> alternatives"`),
  and pricing/capability questions. Keep search-retrieval visibility strictly distinct from
  observed AI-answer citations: web-search snapshots (`data:web.search`) yield `SEARCH_VISIBLE` /
  `CANDIDATE` / `ABSENT`; only label `CITED` or `MENTIONED` when directly observed in an AI
  engine's generated answer, and flag any **AI Misrepresentation** (stale pricing, deprecated
  free-tier caps, or wrong feature/compliance claims circulating in cited third-party pages).
- **Verify every recommended keyword with its own `raw/web_search_<slug>.json`** and
  preserve exact target-market query strings in visible tables (never replace foreign
  keywords with paraphrased translations alone).
- **Rank every finding as:** What Works · Gap · Business Impact · Recommended Fix.

## Step 4: Social & Off-Site Distribution Audit

Order: confirm official handles from site links → confirm **founder / lead creator
accounts** (only attribute when linked from official pages or verified coverage) → sample
last 30–60 days of main-channel posts (normalize X posts via
`${CLAUDE_SKILL_DIR}/scripts/normalize_x_posts.py` and aggregate via `social_metrics.py`,
keeping originals separate from replies/reposts/threads) → search **third-party mentions**
(company name, product name, domain on X, Reddit, YouTube) → trace 1–2 representative
posts all the way to their landing page to test conversion continuity.

Also check:
- **YouTube search-driven tutorials & reviews** vs. official channel performance;
- **Market-channel fit** (B2B SaaS buyers rely heavily on comparison lists, Reddit
  discussions, and third-party reviews; prosumer/creator tools rely heavily on YouTube
  and UGC demos);
- **Stale negative labels** (old bugs or pricing complaints still circulating in brand
  search results);
- **For developer / API / AI SaaS products — Agent-Ready 3-step check:** (1) structured
  `/docs`, OpenAPI, MCP, or CLI availability; (2) plain-text readable pricing and free
  tier; (3) frictionless self-serve signup → key → first successful call.

## Step 5: Business-Matched Competitors (Three Roles)

Select 2–3 benchmarks explicitly labeled by role:
1. **Direct Peer:** solves the same job for the same buyer.
2. **SERP Rival:** specific page outranking the company on a priority search query (can
   be a directory, forum, or publisher).
3. **Messaging / GTM Reference:** relevant distribution playbook worth adapting, without
   pretending to compare business scale.

For each competitor, state: What We Observed → Playbook → Takeaway for `<Company>` (tied
to concrete pages/formats) → Where It Does Not Apply (scale, stage, market). Never invent
competitor growth attribution when outcomes are unverified.

## Step 6: Trade-Offs & Growth Priorities (1–3 Bets)

Deliver **1 to 3 ordered priorities** (never a 20-item laundry list), each specifying:
- What to do first (audience, demand, existing asset it builds on);
- Why now (directly resolves a bottleneck uncovered in Steps 1–5);
- Concrete observable signal that justifies doubling down (noting public vs. first-party);
- **Retest Contract (`14d / 30d`):** exact 2–3 checks and target thresholds to re-verify in `/performance-review` and `/ai-search` after fixes ship;
- **Explicit Deferral:** what NOT to build yet and what condition would reverse that call.

For younger or lower-authority domains, prioritize **bottom-of-funnel decision capture**
(specific workflow pages, `X vs Y` comparisons, transparent pricing/benchmarks, and
third-party validation) over broad head-term blogs.

## Step 7: Render HTML & Run Automated Gates

Load `references/report-template.md` and `references/html-output.md`, write
`render-data.json` (set `"lang": "en"` by default or `"zh"` when diagnosing in Chinese;
set `"brand"` from `./brand/brand.yaml` or `"BeatCMO"`), then run:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/render_html.py <case>/render-data.json --out-dir <case>
python3 ${CLAUDE_SKILL_DIR}/scripts/check_client_html.py <case>/<id>.html
python3 ${CLAUDE_SKILL_DIR}/scripts/check_keywords.py <case>
python3 ${CLAUDE_SKILL_DIR}/scripts/check_evidence.py <case>
```
*(When diagnosing BeatAPI itself, `check_client_html.py` auto-detects the subject brand from `<h1>`/`<title>` — or pass `--subject-brand BeatAPI` — allowing product name mentions while still blocking internal gateway endpoints and vendor disclosures.)*

All three checks MUST exit `0` before review. Record exact exit codes and outputs in
`case-log.md`.

## Step 8: Three-Role Review & Brand Memory Sync

Load `references/review-and-logging.md`. Review the actual rendered HTML from three
independent lenses:
1. **Founder / CEO:** Is the business model accurate? Are the top 1–3 bets clear and worth doing?
2. **Growth Strategist:** Does every claim trace to raw evidence? Are any metrics conflated or misread?
3. **Editorial Reviewer:** Is every heading a conclusion? Zero jargon, zero tool/cost leaks, zero fluff?

Revise and re-check any failing lens until clean.

**Sync back to BeatCMO (`./brand/` & Local Engineering Handoff):**
- When diagnosing the user's own business (not an external prospect), offer to sync verified findings into `./brand/brand.yaml` (`source_refreshed_at` + `source_fingerprint`), the **5-doc shared strategy base** (`product-information.md`, `marketing-strategy.md`, `competitor-analysis.md`, `content-strategy.md`), `positioning.md`, `competitors.md`, and `keyword-plan.md`, and append the HTML path to `./brand/assets.md`.
- **Local PR / Patch Handoff (Safe Engineering Execution):** when run inside or beside the company's website repo, offer to stage quick technical/AEO wins (`llms.txt`, `robots.txt` AI crawler rules, `Organization` + `SoftwareApplication` JSON-LD, `<meta>`/canonical fixes, or a starter `/vs/` table) on a **local git branch** (`fix/beatcmo-growth-<date>`) or as Unified Diff patches in `<case>/patches/` — **never push to `main` or merge automatically; human reviews diff and merges**.

## Output

1. `## GROWTH DIAGNOSIS: <Company>` + date and target market
2. Executive summary (5–8 lines: Central Entity, executive verdict, top 1–3 priorities + Retest Contract, deferral)
3. Short **Sources and assumptions** note (sample window, public vs. first-party limits)
4. `**Files saved:**` `<case>/<id>.html (new)`, `evidence.json`, `render-data.json`, `case-log.md`
5. `**What's next:**`
   - `/comparison-pages`, `/seo-content`, or `/lead-magnet`: ship the highest-leverage comparison, search, or free-tool asset from Priority #1
   - `/landing-page`, `/pricing-strategy`, or `/plg-activation-and-paywall`: fix conversion, pricing, and activation gaps surfaced in the diagnosis
   - `/creative` or `/social-content`: execute the social distribution gaps with BeatAPI media models
   - `/performance-review`: verify the 30-day Retest Contract once Priority #1 ships
