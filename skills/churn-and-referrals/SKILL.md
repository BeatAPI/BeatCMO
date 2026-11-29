---
name: churn-and-referrals
description: Reduce SaaS and subscription churn while building post-Aha double-sided referral loops — FTC click-to-cancel compliant save flows, Stripe/Paddle decline-code smart dunning, proactive health-drop interventions, and anti-abuse credit referral mechanics. Use when voluntary or failed-payment churn is eroding MRR, designing a cancellation flow, or turning activated users into a compounding word-of-mouth channel.
when_to_use: churn prevention, reduce churn, cancel flow, cancellation survey, dunning emails, referral program, viral loop, customer retention strategy, save offers
argument-hint: "[product URL, monthly churn breakdown, or cancel/referral goal]"
metadata:
  beatapi:
    version: 1.0.1
    layer: execution
    reads: [product-information, brand-manifest, positioning#chosen-angle, voice-profile#voice-summary, audience, voc, learnings]
    writes: [assets]
    optional-keys: [BEATAPI_API_KEY, POSTHOG_API_KEY, POSTHOG_PROJECT_ID]
    enhances_with:
      - toolset: analytics
        gains: "queries cohort retention, pre-churn usage drops, and cancel-reason conversion in PostHog"
      - toolset: social-data
        gains: "mines public cancellation, billing, and churn complaints in your category via BeatAPI Social Data"
      - toolset: esp
        gains: "aligns dunning, pause-wakeup, and referral-milestone emails with existing ESP templates"
---

# Churn Prevention & Referral Loops (`churn-and-referrals`)

Every percentage point of monthly logo or revenue churn silently taxes every upstream acquisition skill—at 8% monthly churn, you replace more than half your customer base twice a year just to stay flat. Retention compounds from two ethical, high-leverage mechanisms: **removing involuntary & preventable voluntary churn without dark patterns**, and **triggering double-sided referrals at the exact moment a customer experiences verified product value**.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for churn-and-referrals`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If unavailable, read `reads:` directly. Ask only for the pricing model/ACV, approximate split between voluntary vs failed-payment churn if known, and current cancel/referral setup.)

## Modes

| Trigger | Mode | Output |
|---|---|---|
| Default: "reduce churn and add referrals", Stage 4 `retain` goal | **FULL RETENTION & REFERRAL BLUEPRINT** | Parts 1–5 saved to `./campaigns/retention-<date>/churn-and-referrals.md` |
| "cancel flow", "save offers", "dunning / failed payments" | **CHURN & DUNNING SYSTEM** | Parts 1–3 + exit-survey schema + dunning email copy |
| "referral program", "viral loop", "word of mouth" | **REFERRAL & VIRAL LOOP SPEC** | Part 4 + reward economics + anti-abuse state machine |

---

## Part 1: Voluntary Churn — Compliant 2-Click Cancel Flow & Reason-Routed Saves

### Hard Compliance & Trust Rule (FTC Click-to-Cancel Standard)
Canceling a self-serve subscription **must be at least as fast and accessible as signing up**:
- **Zero dark patterns:** never hide the Cancel button, never force a self-serve subscriber onto a mandatory phone/Zoom call or live-chat queue to cancel, and keep the entire flow to **at most 2 screens** (`1. Reason + tailored optional save -> 2. One-click Confirm Cancel with clear billing-end date`).
- Hostile cancel walls generate 1-star G2/Reddit posts, chargebacks (which threaten Stripe processing standing), and permanent zero-reactivation customers. Respectful exits bring seasonal and budget-constrained users back.

### Structured Exit-Reason Taxonomy & Tailored Save Matrix
Present **6 mutually exclusive radio options** (randomized order except `"Other"`, plus one optional plain-text box) and route each reason to **one specific remedy**—never offer a blanket 50% discount to everyone (word spreads fast and trains happy customers to click Cancel for a coupon):

| Exit Reason Selected (`cancel_reason`) | Tailored 1-Click Save Option | If Declined (Clean Exit + Downstream Action) |
|---|---|---|
| `temporary_pause` (*Project ended / seasonal pause*) | **Pause subscription for 1, 2, or 3 months** (`$0/mo`, workflows/data preserved intact, reminder 7 days before resume) | Cancel cleanly at period end; downgrade to read-only Free state so data stays safe |
| `too_expensive` (*Budget cut / cost too high for current volume*) | Right-size to **Starter / lighter usage tier** OR **switch to flexible credit pack** (reserve 1-time 25–30% x 2-month bridge discount strictly for tenure `>= 3 months`) | Cancel cleanly; enroll in 60-day major-feature win-back only if opted in |
| `low_usage` (*Didn't have time to set up / not using enough*) | **14-day free billing extension + 1-click starter template** (or 15-min async Loom teardown for plans `>= $99/mo`) | Downgrade to Free tier (`plg-activation-and-paywall`) rather than deleting workspace |
| `missing_feature` (*Missing a specific integration or capability*) | Capture exact missing feature tag + show documented webhook/API workaround if one exists + opt-in alert when shipped | Log `cancel_reason_detail` with `mrr_lost_cents` for product roadmap prioritization |
| `reliability_or_bug` (*Hit errors or performance issues*) | Immediate escalation flag to engineering with trace ID + 1-month service credit if SLA/bug confirmed | Cancel + pro-rata refund offer when a verified product defect caused the exit |
| `switched_competitor` (*Moving to another tool*) | Ask optional 1-line `"Which tool won you over, and what was the deciding factor?"` (zero friction) | Pipe verbatim answers straight into `./brand/voc.md` and `/comparison-pages` |

**Measure Save Durability, Not Vanity "Save Rate":** track **`90-Day Retained Save Rate`**—a customer who accepts a 50% coupon and cancels 31 days later is delayed churn, not a save.

---

## Part 2: Involuntary Churn — Decline-Code Smart Dunning

Failed cards account for **20–40% of gross B2B/prosumer SaaS churn**, and naive dunning blasts trigger voluntary cancellations from customers who didn't realize a card expired. Split recovery by issuer decline reason:

1. **Silent Smart Retries First (`Soft Declines`: `insufficient_funds`, `processing_error`, `generic_decline`):**
   - Suppress scary emails for the first **72–96 hours** while Stripe/Paddle Smart Retries attempt recovery across optimal clearing windows (e.g., 1st/15th payroll cycles, local daytime hours). Enable automatic card-network account updaters (`Visa/Mastercard Account Updater`).
2. **Immediate Action Path (`Hard Declines`: `expired_card`, `lost_card`, `stolen_card`, `invalid_account`):**
   - Retrying an expired or canceled card never succeeds and hurts merchant auth rates. Trigger the **pre-authenticated 1-click billing-update link** (no login wall required to update payment method!) + non-blocking in-app banner on **Day 0**.
3. **14-Day Respectful Dunning Cadence (Plain Text From a Real Person, Zero Red "FINAL WARNING" Spam):**
   - **Day 0 (Hard decline) / Day 4 (Unresolved soft decline):** plain-text heads-up naming the product, last 4 digits + card brand, active workspace assets (`"keeping your 6 active workflows running"`), and 1-click update URL.
   - **Day 8:** short reminder stating the exact grace-period end date (`Day 14`) and confirming zero data has been dropped.
   - **Day 12:** final 48-hour notice from founder/billing support (`"Need an invoice for finance or switching cards? Just reply"`).
   - **Day 14 (Grace End):** **pause active paid automations / downgrade to read-only Free state**—never purge customer projects or historical logs on day 14.

---

## Part 3: Pre-Churn Health Signals (Save 21 Days Before Cancel Click)

By the time a user opens `/settings/billing`, the decision is 80% made. Define 3 automated product-health triggers (`PostHog` / backend cron → `/email-sequences`):
- **Activation stall (Days 1–7):** `signup_completed` without `aha_reached` → route to `/plg-activation-and-paywall`.
- **Habit drop (Tenure >= 30d):** active workspace's core weekly metric (`completed_runs` or `exports`) drops **`>= 60%` for 2 consecutive weeks** → trigger a helpful, non-salesy check-in (`"Noticed your HubSpot sync hasn't fired since Tuesday—did an OAuth token expire?"`).
- **Champion departure / seat contraction:** admin email bounces or seats drop → prompt workspace ownership transfer + architecture check.

---

## Part 4: Post-Aha Double-Sided Referral & Viral Loops

 Distinguish two compounding mechanisms and ship whichever fits the product's physics (or both):

1. **Inherent Product Virality (Zero-Incentive Loop — Highest Leverage):**
   - Every shared report, public status page, interactive calculator output, or read-only workspace link carries a subtle, high-craft badge (`"Built with Northpeak AI — clone this workflow template in 1 click"`). Optimize the **recipient landing experience** so clicking a shared artifact opens a runnable template, not a generic homepage.
2. **Double-Sided Customer Referral Program (`Give X, Get X`):**
   - **Trigger strictly post-Aha:** prompt referrals **only** after a verified value milestone (e.g., 3rd successful weekly run, 90%+ CSAT/NPS click, or 2nd paid renewal)—never on Day 1 signup.
   - **Reward in your Value Metric, not Amazon gift cards:** grant **usage credits, bonus completed runs, or free Pro months** (`"Give a peer $50 in workflow credits (5,000 runs), get $50 applied to your next invoice when they run their first production workflow"`). Cash/gift cards attract coupon farms; product credits attract real ICP operators at `< 20%` marginal COGS.
   - **Anti-Abuse & Unlock Guardrails:** block same-domain self-referrals on solo tiers, block disposable email domains, require unique Stripe payment fingerprint or verified `aha_reached` + first paid invoice before releasing referrer credit, and cap monthly referral payouts only at enterprise anomalies.

---

## Part 5: Internal Calibration Rubric (Silent 1–10 Gate)

Check silently before presenting (`>= 8/10` across all 5):
- **FTC / Trust Compliance:** 2-screen max cancel flow, zero forced calls/chats, exact pause + Free-downgrade preservation specified.
- **Reason-to-Remedy Fit:** discounts restricted to qualified price-sensitive cohorts; competitor exits piped into `voc.md`.
- **Dunning Precision:** separates soft vs hard decline codes, uses no-login card-update links, and preserves data at grace expiry.
- **Referral Economics & Anti-Abuse:** post-Aha trigger, value-metric double-sided reward, unit-COGS math checked, and self-referral abuse blocked.
- **Retest Metrics:** defines **`90d Retained Save Rate`**, **`Involuntary Recovery %`** (target `55–75%`), **`Net Dollar Retention (NDR)`**, and **`Referred Activated Signups %`**.

## Worked SaaS Example (Illustrative — Sample Company `Northpeak AI`)

- **Churn diagnosis:** `Northpeak AI` (`https://northpeak.example`) saw `5.8%` monthly gross churn (`2.1%` failed Stripe cards where immediate Day-0 alarm emails triggered cancellations, `3.7%` voluntary split between agency project pauses and low-volume months).
- **Shipped system:** Added 2-click cancel flow with **1–3 month `$0` Workspace Pause** + **1-click Free-tier downgrade (1,000 runs/mo kept)**; split Stripe dunning into 96h silent retries on soft declines + instant pre-authed card link on expired cards; launched post-10k-run referral toast (`"Give 10,000 free runs, get $50 invoice credit"` unlocked after referee completes 500 live runs on a separate company domain).

## Output

Write `./campaigns/retention-<date>/churn-and-referrals.md` + `notes.md` before summarizing (`start-here/references/output-format.md`), and append one line to `./brand/assets.md`.

**What's next:**
- `/email-sequences`: write the exact Day 0/4/8/12 dunning emails, pause-resume notice, and post-win referral invite (~15 min)
- `/plg-activation-and-paywall`: wire the Free-tier downgrade state and upgrade re-entry triggers (~20 min)
- `/comparison-pages`: turn `switched_competitor` exit-survey insights into honest `/vs/` pages (~20 min)
- `/performance-review`: review 30/90-day retained save rate, dunning recovery %, and referral K-factor (~15 min)

## When the user edits your work

Apply the edit, save a gold case to `./brand/gold/<this skill>/` and 1–3 checks to `./brand/checks.md`, and confirm in one line (`${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`).
