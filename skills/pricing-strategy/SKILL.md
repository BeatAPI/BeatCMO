---
name: pricing-strategy
description: Design, model, and restructure SaaS, AI, and digital-product pricing — value metrics, Good/Better/Best tier packaging, AI compute margin guardrails, willingness-to-pay validation, `/pricing` page architecture, and legacy-customer price-increase migrations grounded in live BeatAPI competitor reads. Use when setting initial pricing, fixing a low-converting pricing page, switching per-seat to usage/credits, or raising prices safely.
when_to_use: pricing strategy, set pricing, SaaS pricing, pricing tiers, value metric, raise prices, freemium vs trial, pricing page audit, packaging strategy, willingness to pay
argument-hint: "[product URL, current pricing, or packaging question]"
metadata:
  beatapi:
    version: 1.0.1
    layer: strategy
    reads: [product-information, brand-manifest, positioning#chosen-angle, audience, voc, competitors, learnings]
    writes: [assets]
    optional-keys: [BEATAPI_API_KEY]
    enhances_with:
      - toolset: web-scrape
        gains: "reads live competitor /pricing pages in full—including JS toggles and footnote overage rules—via BeatAPI Web Read"
      - toolset: social-data
        gains: "mines G2, Reddit, and X threads for competitor bill-shock complaints and real willingness-to-pay anchors"
      - toolset: seo-data
        gains: "sizes '<competitor> pricing' search demand to capture high-intent commercial traffic"
---

# Pricing & Packaging Strategy (`pricing-strategy`)

Pricing is the exchange rate on every marketing dollar you spend: pick the wrong value metric and product adoption stalls; underprice B2B utility at `$9/mo` and CAC unit economics break; hide overage math and churn spikes in month two. This skill grounds **value metric, tier fences, unit-margin floors, and `/pricing` page UX** in live competitor pricing pages and verifiable unit economics—never guesswork or cost-plus spreadsheets alone.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for pricing-strategy`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If unavailable, read `reads:` directly. Ask only for the product URL/description, current tiers and COGS/compute drivers if AI/API-backed, target ICP, and ACV/GTM motion.)

## Modes

| Trigger | Mode | Output |
|---|---|---|
| Default: new or restructuring SaaS/AI pricing | **FULL PACKAGING & PRICING MODEL** | Phases 1–6 saved to `./campaigns/pricing-<date>/pricing-strategy.md` |
| Live `/pricing` URL that gets traffic but few signups/upgrades | **PRICING PAGE TEARDOWN** | Live page capture → clarity, anchor, toggle, & FAQ rewrite plan |
| "raise prices", "migrate legacy plans", "grandfathering" | **PRICE-INCREASE MIGRATION PLAN** | Cohort segmentation, margin impact, 60-day notice emails, & save rules |

---

## Phase 1: Live Competitive Pricing & VoC Audit

Never compare against remembered competitor prices—SaaS and AI tiers shift quarterly:
1. **Read 3–5 live competitor `/pricing` pages:** with `BEATAPI_API_KEY` (or BeatAPI MCP), run `data:web.read` (`POST https://api.beatapi.io/v1/web/read`, `$0.002`/page) on each rival's pricing and billing-FAQ URLs (else `WebFetch`). Capture verbatim: tier names, monthly vs annual prices, primary value metric, overage/rate-limit rules, free tier vs trial terms, and where SSO/SOC 2 sits.
2. **Mine real buyer price resistance:** when `BEATAPI_API_KEY` is set, query BeatAPI Social Data (`reddit`, `twitter`) and `data:web.search` for `"<competitor> pricing"`, `"<competitor> bill shock"`, and `"<competitor> expensive"`. Note the exact billing mechanic buyers resent (e.g., charging full seats for read-only viewers, counting failed retries against task quotas, locking SSO behind a 5x enterprise jump).

Save raw competitor tier tables and URLs with verification dates in `./campaigns/pricing-<date>/notes.md`.

---

## Phase 2: Value-Metric Selection & AI Margin Guardrails

### 1. Choose the Primary Value Metric
Test candidate metrics against three criteria: **(a) aligns with perceived customer ROI, (b) grows naturally as customer usage expands (NDR engine), and (c) is predictable before the buyer clicks Subscribe**.

| Product Archetype | Strong Value Metric | Anti-Pattern Metric (Avoid) |
|---|---|---|
| Workflow / Automation / API | Completed end-to-end runs, successful API events, active pipelines | Charging per internal filter/step or billing failed retries |
| AI Generation / Agent SaaS | Hybrid base platform tier + included outcome credits + transparent top-up packs | Raw LLM input/output tokens exposed to non-technical business buyers |
| System-of-Record Collaboration | Active builder/editor seats (with **free unlimited viewers/commenters**) | Charging full seat price to occasional executives opening a shared link |
| FinTech / E-Com / Revenue Tools | GMV band, tracked monthly orders, or recovered revenue share with cap | Flat unlimited plan where whale accounts destroy gross margin |

### 2. AI & Variable-Compute Gross-Margin Floor
If the product calls LLMs, media models, scraping, or telephony APIs, model worst-case P95 usage per tier before publishing a price:
- **Hard rule:** never ship an *"Unlimited AI"* flat-rate tier on variable compute COGS. Power-user tail cohorts (`top 5%`) routinely consume 15–40x median compute and invert gross margin negative.
- Target **>= 75–80% gross margin** on software/data tiers and **>= 65–70% gross margin** at 100% credit consumption on AI-heavy tiers.
- Pair included monthly credits with **auto-top-up packs** (opt-in with user-configurable monthly spend ceiling) so heavy users become your most profitable accounts rather than margin leaks.

---

## Phase 3: Tier Architecture & Willingness-to-Pay Sizing

### 1. Clean 3-Tier (+ Enterprise) Fence Design
Limit each tier card to **5–7 decision-driving differences** (move the 35-row spec matrix below the fold):
- **Free / Sandbox (or 14-Day Reverse Trial):** proves the core Aha moment (`/plg-activation-and-paywall`) with zero human support cost and natural viral attribution (`"Powered by..."` or shareable read-only outputs) or clean volume cap.
- **Starter / Indie (`$19–$49/mo` typical prosumer/small-team anchor):** removes watermarks, lifts core usage quota for one operator/project. Avoid `$5–$9/mo` B2B tiers—they attract high-support, high-churn buyers and starve paid acquisition.
- **Pro / Team ★ (Highlighted Primary ICP Tier, `$79–$299/mo` typical SMB/mid-market):** 2.5x–4x Starter price; unlocks multi-user collaboration, production webhooks/integrations, priority queue, and higher volume with lower unit overage cost.
- **Business / Enterprise (`$500–$2,000+/mo` or custom annual):** fences **organizational governance & procurement**—SAML SSO/SCIM, audit logs, custom data retention, VPC/region residency, contractual uptime SLA, and security review—never basic product usability.

### 2. Willingness-to-Pay (WTP) Validation Protocol
Combine **Economic Value Estimation (EVE)** (`Next-Best Alternative Cost + Quantified Time/Error Savings × 10–25% value-capture share`) with a lightweight **Van Westendorp 4-question buyer check** for 10–20 target interviews:
1. *At what monthly price would this be so cheap you'd question its reliability?* (Too cheap)
2. *At what price is it a clear bargain for your team?* (Bargain)
3. *At what price does it start feeling expensive, requiring budget approval?* (Getting expensive)
4. *At what price would you walk away and keep your current workaround?* (Too expensive)

For fast pre-launch directional signal before interviews finish, pass candidate price points (`$49` vs `$79` vs `$129`) to `/launch-stress-test` (`jev_buyer_panel.py`).

---

## Phase 4: High-Converting `/pricing` Page Architecture

1. **Above-the-fold clarity:** 1-sentence value-metric subhead (`"Pay per completed workflow run. Unlimited teammates and viewers included."`), currency/billing interval toggle (**show exact dollar or months-free savings**, e.g., `"Annual (2 months free)"`, never vague `"Save up to 20%"` if tiers differ).
2. **Interactive Usage Slider (when metered):** let visitors drag their monthly volume (`10k → 50k → 250k runs`) and see the exact monthly total live—eliminates procurement fear of hidden overages.
3. **Persona qualifier line under every tier name** (`"Best for solo builders shipping 1–3 workflows"` vs `"Best for RevOps teams automating production CRM pipelines"`).
4. **Objection-killing Pricing FAQ (6–8 items):** what counts as a billable unit, what happens at 100% quota (grace buffer, never dropped data), failed-run/retry billing policy, monthly-to-annual switching, prorated seat/plan changes, refund/cancellation policy, and SOC 2 / DPA availability.

---

## Phase 5: Price-Increase & Legacy Migration Playbook

When raising prices on an existing SaaS:
1. **New signups first:** roll out the new `/pricing` page to new cohorts for 14–30 days and measure `pricing_viewed → upgrade_completed` multiplied by new ARPU (**Net New ARR per 1,000 pricing visitors** is the truth metric, not raw conversion rate alone—a 15% conversion dip on a 50% price lift is a +27.5% revenue win).
2. **Existing customer segmentation:**
   - *High-usage champions paying `< 50%` of new list:* offer **12-month legacy lock on an annual switch** (`"Lock your current $49/mo rate for the next 12 months by switching to annual before <date>, or move to the new $79/mo plan on <date + 60d>"`). Pulls forward cash and slashes churn.
   - *Early-believer tiny accounts where goodwill > ARR delta:* grandfather cleanly for 12–24 months and tell them explicitly why.
3. **Minimum 45–60 days written notice** naming every product improvement shipped since they joined and giving a 1-click self-serve path to lock annual, adjust tier, or export/cancel cleanly.

---

## Phase 6: Internal Calibration Rubric (Silent 1–10 Gate)

Verify every dimension clears `>= 8/10` before saving:
- **Competitive Grounding:** 3–5 live competitor `/pricing` URLs read and dated (or explicitly flagged `MODEL KNOWLEDGE` if offline).
- **Metric Alignment & Margin Safety:** value metric scales with customer ROI, imposes zero collaboration tax, and protects `>= 70%` gross margin at P95 AI/compute usage.
- **Fence Discipline:** core Aha workflow works in Free/Trial; Pro unlocks scale/automation; Enterprise fences governance/security.
- **Page & Overage Transparency:** zero hidden multipliers; exact 100%-quota behavior and FAQ drafted.
- **Measurement Contract:** 30-day retest metrics defined (`Net New ARR / 1k pricing views`, tier mix, payback, 30d refund/cancel rate).

## Worked SaaS Example (Illustrative — Sample Company `Northpeak AI`)

- **Problem:** `Northpeak AI` (`https://northpeak.example`) charged `$29/seat/mo` across ops teams, so RevOps leads shared a single login instead of inviting finance and engineering (`1.2 seats/account`, flat NDR), while heavy webhook workspaces consumed `$18/mo` in worker/enrichment COGS on a `$29` bill.
- **New Packaging:** Switched value metric to **completed workflow runs** with **unlimited seats**:
  - **Free:** `1,000 completed runs/mo`, 3 active workflows, unlimited teammates, 7-day log retention (`$0`).
  - **Pro ★:** `25,000 completed runs/mo`, unlimited workflows, idempotent retry guard, 30-day traces, `$89/mo` (`$74/mo` billed annually — save `$180/yr`), `+$20` per additional `10k` run pack.
  - **Scale / Enterprise:** `250,000+ completed runs/mo`, SAML SSO, 1-year audit logs, dedicated worker queue, SOC 2 report & DPA, from `$499/mo`.
- **30-Day Retest Contract (`/performance-review`):** track `Net New MRR per 1,000 /pricing visitors`, median invited teammates per Pro workspace (`1.2 -> >= 3.0`), and gross margin floor (`>= 78%`).

## Output

Write `./campaigns/pricing-<date>/pricing-strategy.md` + `notes.md` before summarizing (`start-here/references/output-format.md`), and append one line to `./brand/assets.md`.

**What's next:**
- `/plg-activation-and-paywall`: wire the new tier fences and 85%/100% usage-meter prompts into the product (~25 min)
- `/launch-stress-test`: test willingness to pay across 6–8 skeptical buyer personas with `jev_buyer_panel.py` (~15 min)
- `/landing-page` or `/comparison-pages`: ship the updated `/pricing` page and side-by-side competitor cost tables (~20 min)
- `/performance-review`: evaluate 30-day `ARR per 1,000 pricing views` and tier mix (~15 min)

## When the user edits your work

Apply the edit, save a gold case to `./brand/gold/<this skill>/` and 1–3 checks to `./brand/checks.md`, and confirm in one line (`${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`).
