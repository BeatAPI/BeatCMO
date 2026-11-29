---
name: lead-magnet
description: Plan, search-validate, and build high-converting free interactive tools (engineering-as-marketing calculators, graders, generators, checkers, playgrounds) and gated lead magnets (quizzes, AI-graded audits, benchmarks, workflow packs, guides) grounded in live BeatAPI SEO and competitor research. Use when brainstorming engineering-as-marketing tools, validating tool search demand, growing an email list, or shipping a working interactive acquisition asset.
when_to_use: lead magnet ideas for X, grow my email list, what freebie should I create, top of funnel for X, opt-in ideas, create a lead magnet, build my quiz, build a calculator, interactive pricing calculator, free website report, build an audit tool, write a guide, build my checklist, free tool strategy, engineering as marketing, build a free tool, ROI calculator idea, website grader idea, interactive tool for SEO, free generator ideas, tool moat
argument-hint: "[offer, product URL, or tool/magnet concept to validate or build]"
metadata:
  beatapi:
    version: 1.0.1
    layer: strategy
    reads: [product-information, voice-profile#tone-spectrum, positioning#chosen-angle, audience#pain-language, voc, keyword-plan, competitors]
    writes: [assets]
    optional-keys: [BEATAPI_API_KEY]
    enhances_with:
      - toolset: seo-data
        gains: "validates search volume, keyword difficulty, and long-tail tool queries via BeatAPI SEO Data"
      - toolset: web-scrape
        gains: "reads competitors' free tools, opt-in pages, and resource hubs in full via BeatAPI Web Read"
      - toolset: web-search
        gains: "inspects live SERPs to check whether incumbent calculators or graders are dated, gated, or beatable"
---

# Lead Magnet & Free-Tool Strategy

The highest-converting acquisition asset solves an immediate upstream problem your buyer hits right before they need your paid product—and delivers real utility before asking for anything. This skill unifies **Engineering-as-Marketing (ungated SEO free tools)** and **Interactive & Editorial Lead Magnets** into one research-to-build workflow: validate Central-Entity alignment, check live search demand and competitor ads, pick the right gating boundary, and ship a working browser app or finished asset.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for lead-magnet`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If unavailable, read the files in `reads:` directly. If none exist, ask only for the product URL/offer, target buyer, and whether the goal is organic tool traffic, email capture, or self-serve signups.)

If `voc.md` exists, mine it first: the highest-intensity problem-aware pain is usually the magnet/tool concept, and its verbatim phrasing is the H1 hook. If `./brand/assets.md` already lists a magnet or free tool, ask whether to iterate it, target a new segment, or validate a fresh concept.

## Modes

| Trigger | Mode | Path |
|---|---|---|
| "free tool strategy", "engineering as marketing", "what tool should we build for SEO" | **FREE-TOOL STRATEGY (Track A)** | Central-Entity filter → 6 tool archetypes → BeatAPI `data:seo.*` demand validation → 1-page MVP spec + optional build |
| Default: "lead magnet ideas", "grow my list", "top of funnel for X" | **FULL MAGNET RUN (Track B)** | Offer & VoC → Competitor & Ad-Library recon → 3-5 concepts → BUILD MODE |
| "build me a calculator/quiz/grader for X" | **BUILD-DIRECT** | Confirm 3-4 formula/rubric inputs → Phase 4 working HTML/Next.js build + QA |

---

## Phase 1. Central-Entity Alignment & Gating Decision

Before brainstorming, lock two strategic boundaries:

1. **Central-Entity Alignment Filter (anti-vanity-traffic rule):**
   - **Keep:** tools and assets solving the exact task a buyer performs 10 minutes before needing your paid workflow (e.g., a `"Webhook Retry & Cost Estimator"` for a workflow SaaS, `"SPF/DKIM/DMARC Record Checker"` for an email tool, `"LLM Token & Latency Calculator"` for an AI gateway).
   - **Reject:** high-volume generic utilities unrelated to your product (`"JSON pretty printer"` or `"PDF merger"` for a CRM). They inflate bounce traffic, dilute topical authority, and convert at 0%.
2. **Ungated SEO Tool vs. Gated Lead Magnet:**
   - **Ungated Core Output (Engineering-as-Marketing default):** when targeting search demand (`"<task> calculator"`, `"<task> checker"`, `"free <task> generator"`), render the headline score/output **ungated**. Search visitors bounce immediately from upfront email walls, killing dwell time and backlinks. Gate only *save/share report*, *PDF/CSV export*, *scheduled monitoring*, or bridge straight into a free product workspace.
   - **Email-Before-Full-Breakdown (Paid Social / Quiz / Audit default):** when paying for clicks or running a multi-question diagnostic quiz (`references/interactive-build.md`), capture work email *after* inputs are completed and right before the segmented breakdown so ESP tags trigger tailored `/email-sequences` follow-up.

Load the business-specific reference that matches the offer: SaaS (`references/saas-magnets.md`), info product/creator (`references/info-product-magnets.md`), B2B agency/consultancy (`references/services-magnets.md`), or AI-fluent builders (`references/ai-era-magnets.md`).

---

## Phase 2. Live Demand & Competitive Validation

Never pick a tool or magnet from memory. Run both legs in parallel when web/API access exists:

### 2a. Search Demand & SERP Winnability (for Free Tools & SEO Calculators)
- **With `BEATAPI_API_KEY` (or BeatAPI MCP):**
  1. Call `data:seo.keyword_overview` and `data:seo.keyword_difficulty` (`POST https://api.beatapi.io/v1/capabilities/run`) across 8–12 candidate tool queries (`"<task> calculator"`, `"<task> grader"`, `"free <task> generator"`, `"<task> checker"`).
  2. Call `data:seo.keyword_ideas` on the top 3 stems to uncover long-tail modifier demand.
  3. Call `data:web.search` + `data:web.read` (`$0.002`/page) on the top 3 SERPs to inspect incumbent tools: are they gated behind 6-field forms, broken on mobile, outdated, or buried in ad clutter?
- **Without `BEATAPI_API_KEY`:** run `python3 ${CLAUDE_SKILL_DIR}/../keyword-research/scripts/suggest.py "<stem>"` for free Google Autocomplete verification, inspect SERPs with WebSearch/WebFetch, and mark volume estimates unverified (`~`).

### 2b. Competitor Opt-Ins & Paid Ad Recon (for Gated Lead Magnets)
- **3–5 competitor subagents:** read homepage, `/tools`, `/resources`, `/free*`, blog CTAs, and footer links via BeatAPI `data:web.read` (if keyed) or `WebFetch`. Extract every free tool and opt-in verbatim (hook, format, gating point, URL).
- **Ad-library subagent:** check `facebook.com/ads/library` and `adstransparency.google.com` for competitor ads promoting free tools, benchmarks, or guides. An opt-in promoted with paid spend for 60+ days is a proven converter.

Save raw packs to `./campaigns/{name}/notes.md`.

---

## Phase 3. Concept Generation & Scoring

Generate across **6 interactive tool archetypes** and **4 editorial/AI formats**, then filter down to the **3–5 strongest concepts** (one ★ starred):

- **Interactive Tool Archetypes:** (1) Calculators (ROI, unit-cost, pricing comparison), (2) Graders / Auditors (URL, schema, copy, or config scorer), (3) Generators (policies, JSON-LD schemas, prompts, configs), (4) Testers / Validators (DNS, webhook, meta previewers), (5) Filterable Benchmarks / Directories, (6) Live Sandboxes (zero-signup sample run of the core product).
- **Editorial & AI-Era Formats:** (7) Segmented Diagnostic Quiz, (8) Automated Email Report (`references/report-zap.md`), (9) Tested Prompt / Workflow / Skill Pack (`references/ai-era-magnets.md`), (10) Original Data Benchmark / Annotated Swipe File.

Score every candidate silently on five gates before presenting:
1. **Central-Entity Bridge:** does finishing the tool/magnet make our paid product the obvious next click?
2. **60-Second Time-to-Value:** does the user get a concrete number, score, or working output in session one?
3. **AI-Summary Defensibility:** can a generic chatbot summarize this away? (Interactive calculators, live URL graders, and proprietary datasets pass; generic "10 tips" PDFs fail.)
4. **Search or Paid Viability:** verified tool search demand (`KD` winnable for domain stage) OR proven paid-social curiosity hook (`references/psychology.md`).
5. **1–3 Day Build Scope:** shippable cleanly as single-file HTML, Next.js route, or tested pack.

Present the ★ Quick Pick first, followed by the scored comparison matrix (`Concept · Format · Gating · Search Demand / Hook · Bridge to Paid Offer · MVP Effort`). If running `FREE-TOOL STRATEGY` mode, deliver the full **1-Page Tool Spec** (target `/tools/<slug>` URL, exact title/H1, ungated input→output state machine, context-aware product bridge CTA, JSON-LD `WebApplication` schema, and Product Hunt / Reddit / internal-link launch plan) and ask whether to build the working app immediately.

---

## Phase 4. BUILD MODE (Working App or Finished Asset)

Build the actual deliverable—never hand back a wireframe when code or copy was asked for.

### Interactive Apps: Calculators, Quizzes, Graders & Generators
Load **`references/interactive-build.md`** and follow its engineering contract:
- **Default build:** self-contained `./campaigns/{name}/app/index.html` (responsive 375px-first CSS, vanilla JS, zero external build step) or a Next.js component + `app/api/.../route.ts` when inside a Next.js repo.
- **Server-side keys only:** for AI-graded URL audits, keep `BEATAPI_API_KEY` (`POST https://api.beatapi.io/v1/web/read` + `/v1/chat/completions`) and ESP keys strictly inside the serverless route—never in client JS—and include per-IP rate limiting.
- **Honest math & gating:** document every formula constant in plain English; show headline calculator/tool results ungated when built for SEO; never block result rendering if an ESP webhook (`Kit`, `Beehiiv`, `Loops`, `Resend`) errors.
- **Mandatory Pre-Ship QA:** verify every quiz profile is mathematically reachable, hand-check formulas against normal and zero/max edge inputs, test 375px layout, and log QA results in `notes.md`.

### Automated Email Teardowns & Written / AI Packs
- **Automated URL-to-Email Report:** load `references/report-zap.md`, write the HTML-locked prompt + BeatAPI `/v1/web/read` workflow to `./campaigns/{name}/prompt.md`, and test on one live URL.
- **AI Packs & Editorial Guides:** load `references/ai-era-magnets.md`; execute every prompt/workflow once before saving and strip any generic filler that lacks first-party data or practitioner opinion.

### Worked SaaS Example (Illustrative — Sample Company `Northpeak AI`)
- **Context:** `Northpeak AI` (`https://northpeak.example`) sells per-run workflow automation. Competitor research shows 3 rivals gating generic "Automation Maturity PDFs", while `workflow automation cost calculator` + `zapier task calculator` carry commercial search intent with dated incumbents.
- **★ Shipped Asset:** `Automation Step-Multiplier Calculator` (`/tools/automation-cost-calculator`) — user enters monthly webhook volume, steps per workflow, and retry rate; tool renders an **ungated** side-by-side monthly bill comparison (per-step vs per-completed-run) and bridges high-step users directly to `"Import your JSON workflow free — 1,000 completed runs included"` (plus optional email capture to send a shareable CFO breakdown PDF).

## Output

Write files before summarizing (`start-here/references/output-format.md`):
- `./campaigns/{magnet-name}/lead-magnet.md` (or `free-tool-strategy.md`), `brief.md`, `notes.md`, plus `app/` or `prompt.md` when built
- Append one line to `./brand/assets.md`

**What's next:**
- `/landing-page`: ship the surrounding SEO copy or dedicated paid opt-in page (~20 min)
- `/email-sequences`: build the segmented welcome or tool-user follow-up sequence (~15 min)
- `/plg-activation-and-paywall`: connect free-tool inputs directly into pre-seeded product onboarding (~20 min)
- `/launch-distribution` or `/content-atomizer`: distribute the free tool across Reddit, Product Hunt, X, and LinkedIn (~15 min)

## When the user edits your work

Apply the edit, save a gold case to `./brand/gold/<this skill>/` and 1–3 checks to `./brand/checks.md`, and confirm in one line (`${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`).
