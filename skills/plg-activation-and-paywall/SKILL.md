---
name: plg-activation-and-paywall
description: Design and audit the end-to-end product-led growth (PLG) signup-to-Aha-to-paid funnel — cut signup friction, replace blank states with seeded sandboxes and checklists, architect contextual in-app paywalls and reverse-trial upgrades, and instrument PostHog/GA4 telemetry. Use when signups stall before activation, free users fail to convert to paid, or designing onboarding flows, usage meters, feature gates, and trial expiration modals.
when_to_use: onboarding CRO, user activation, signup to aha moment, trial activation, empty state design, onboarding checklist, reduce signup drop-off, first-run experience, product-led onboarding, paywall CRO, upgrade flow, free to paid conversion, usage limit prompt, feature gate design, trial expiration prompt, upgrade modal, SaaS paywall, reverse trial upgrade, plg activation
argument-hint: "[product URL, signup/upgrade flow description, or PostHog/GA4 funnel drop-off]"
metadata:
  beatapi:
    version: 1.0.1
    layer: execution
    reads: [product-information, positioning#chosen-angle, voice-profile#voice-summary, audience, voc, competitors, learnings]
    writes: [assets]
    optional-keys: [BEATAPI_API_KEY, POSTHOG_API_KEY, POSTHOG_PROJECT_ID, GOOGLE_APPLICATION_CREDENTIALS, GA4_PROPERTY_ID]
    enhances_with:
      - toolset: analytics
        gains: "queries real signup-to-Aha-to-upgrade step conversion and time-to-value distributions in PostHog or GA4"
      - toolset: web-scrape
        gains: "reads live signup, pricing, and public demo pages via BeatAPI Web Read to audit promise-to-product continuity"
      - toolset: social-data
        gains: "mines G2, Reddit, and X complaints about setup friction and surprise paywalls via BeatAPI Social Data"
---

# PLG Activation & Paywall CRO (`plg-activation-and-paywall`)

Acquisition and pricing mean nothing if new signups hit a 7-field intake wall, land on a blank dashboard, or meet a hostile paywall before experiencing a single product win. Onboarding and paywall conversion are **one continuous state machine**: `Promise on Landing Page → First Core Action → Aha Moment → Habit / Usage Limit → State-Preserving Upgrade`. This skill audits and builds that entire loop with concrete UI copy, state transitions, and PostHog/GA4 event schemas.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for plg-activation-and-paywall`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If unavailable, read `reads:` directly. Ask only for the product URL/category, free-tier or trial model, and where users currently stall if known.)

When `POSTHOG_API_KEY` + `POSTHOG_PROJECT_ID` are present in `.env`, run a read-only HogQL funnel query first to measure real step-by-step drop-off before proposing UI changes. When `BEATAPI_API_KEY` is set, read the live `/signup`, `/pricing`, and docs quickstart pages via `data:web.read` (`$0.002`/page) to verify whether the first-run screen actually delivers what the marketing hero promised.

## Modes

| Trigger | Mode | Output |
|---|---|---|
| Default: product URL, flow description, "improve onboarding and free-to-paid" | **FULL PLG FUNNEL BLUEPRINT** | Phases 1–5 saved to `./campaigns/plg-<slug>/plg-blueprint.md` + `events-schema.json` |
| "audit our signup / empty state" | **ACTIVATION TEARDOWN** | Phases 1–2 + telemetry spec |
| "design our paywall / usage limit / reverse trial" | **PAYWALL & UPGRADE SPEC** | Phases 3–5 + copy/modal states |

---

## Phase 1: Aha-Moment Definition & Signup Friction Audit

### 1. Define the Behavioral Aha Moment (Never "Completed Profile")
An Aha moment is the earliest repeatable product event where **the user receives visible output on real or realistic input** and Day-30 retention inflects sharply upward:
- **Workflow / API SaaS:** first webhook or multi-step run executes end-to-end and logs a trace (`< 5 minutes`).
- **AI Generation / Editor:** first usable asset exported or shared (`< 90 seconds`).
- **Analytics / Monitoring:** first live event ingested OR interactive exploration of a realistic pre-loaded dataset (`< 3 minutes`).
- **Collaboration SaaS:** first artifact created + shared link opened by one teammate.

Never define Aha as *"verified email"*, *"completed 5-slide tour"*, or *"invited 3 colleagues on step 2"*. Those are vendor wishes, not user value.

### 2. Every-Step Signup Audit (`Required` / `Deferrable` / `Cut`)
List every click, field, and page load between clicking the landing-page CTA and seeing the workspace. Classify each step ruthlessly:

| Current Step | Classification | Rule |
|---|---|---|
| Google / GitHub SSO or single work-email magic link | **Required** | 1-click OAuth first; never require password rules + confirm-password |
| Blocking "Check your inbox to verify email" wall | **Deferrable** | Let users enter the sandbox immediately; require verification only before public publishing, outbound sending, or API key export |
| Role / company-size / "how did you hear about us?" survey | **Deferrable / Cut** | Keep at most **1 routing question** if and only if the answer changes the starter template loaded on screen 1; enrich company size asynchronously from domain or ask after Aha |
| Upfront credit card on self-serve PLG | **Deferrable** | Unless variable compute abuse is severe and uncapturable by rate limits, card-upfront cuts signup-to-Aha volume by 50–70%; use Reverse Trial or metered starter credits instead |
| Teammate invite modal before workspace opens | **Deferrable** |Nobody invites colleagues to an empty room they haven't tested yet; trigger invite prompts after the first artifact exists |

---

## Phase 2: First-Session Activation Architecture

Design the exact first 5 minutes inside the product:

1. **Kill the Blank Canvas (Pre-Seeded Sandbox First):**
   - Never drop a new user onto `"0 projects found — Click + New to begin"`.
   - Ship a **1-click runnable sample** alongside the user's own import path (e.g., `"Run sample Stripe -> Slack enrichment flow (15s)"` right next to `"Paste your webhook URL"`). Seeing a live run teaches the mental model 5x faster than tooltip tours.
2. **Endowed-Progress Checklist (3–5 Items Max):**
   - Persistent, collapsible corner or header checklist (never a blocking 8-step modal carousel users mash *Skip* through).
   - **Item 1 is pre-checked** (`[x] Workspace created — 1 of 4 complete`) to trigger endowed progress.
   - Items 2–4 are **outcome actions**, ending strictly at the Aha moment (e.g., `[ ] Run sample or live webhook`, `[ ] Add filter or enrichment step`, `[ ] Turn workflow live`).
3. **Behavioral Rescue Handshake (`-> /email-sequences`):**
   - Specify exact stalled states:
     - `signup_completed` + no `first_core_action` at **+2 hours** → plain-text unblocker email with a 45s GIF and direct deep-link back to the half-finished step.
     - `first_core_action` error (`401`/`500` connector failure) → in-app inline diagnostic + optional 1-click "Copy sanitized error for support".

---

## Phase 3: Contextual Paywall & Upgrade Trigger Matrix

Users upgrade happily when a paywall meets them **at a moment of earned momentum**, shows them what they already built, and preserves their state across checkout. Users churn in anger when a blind wall ambush-deletes 20 minutes of work.

Design across the four canonical PLG upgrade surfaces (aligned with `/pricing-strategy` value metrics):

| Trigger Surface | When to Fire | UX Mechanics & State Preservation | Copy Rule |
|---|---|---|---|
| **1. Soft Feature Gate (Capability Unlock)** | User clicks a Pro/Team control (e.g., custom webhook retries, SSO, brand kit, CSV export) | Show a **real preview on their own data** (blurred export rows, simulated trace, or interactive preview) + inline drawer checkout. Never hide Pro features completely from the UI | Lead with outcome unlocked (`"Replay failed webhooks automatically"`), never tier jargon (`"Upgrade to Pro Plan"`) |
| **2. Metered Usage / Credit Threshold** | `75%` (quiet banner), `90%` (dismissible toast + usage breakdown), `100%` (grace-buffered modal) | At `100%`, **queue or hold incoming jobs in a 24–48h grace buffer** rather than silently dropping customer data; preserve exact in-progress draft state through Stripe Checkout return URL (`?upgraded=1&resume=<state_id>`) | State exact usage achieved (`"Your 3 workflows processed 1,000 completed runs this month"`) + transparent next tier cost |
| **3. Reverse-Trial Expiration** | Day 1 signup gets 14 days of full Pro; Day 10 & Day 14 recap | Show personalized **Workspace Value Recap** (`N runs completed · M hours saved · K Pro features active`). On expiry without card, **downgrade cleanly to Free** keeping all data intact (Pro-only automations paused, never deleted) | Zero loss-aversion dark patterns; honest table of `"Stays active on Free"` vs `"Pauses until Pro"` |
| **4. Collaborative / Seat Expansion** | User shares a report link, @mentions a colleague, or hits workspace member cap | Allow **free read-only / viewer links** (viral loop!) and charge only when a second builder/editor edits or deploys | Frame around team speed (`"Let Maya edit and deploy workflows with you"`), with prorated monthly/annual math visible upfront |

### Checkout Friction Rules
- **Inline modal or pre-filled Stripe Checkout** (email + workspace ID already bound; Apple Pay / Google Pay / Link enabled; tax/VAT ID field collapsible for B2B).
- **Annual vs Monthly toggle inside the upgrade modal** showing exact dollar savings (`"Save $240/yr"`), defaulting to Monthly on low-ACV impulse upgrades unless annual conversion is proven in `learnings.md`.
- **1-line risk reversal** directly below the pay button (`"Cancel or downgrade to Free in 2 clicks from Billing — your workflows stay saved"`).

---

## Phase 4: PostHog & GA4 Funnel Event Schema

Every PLG blueprint ships a concrete, copy-paste event contract (`./campaigns/plg-<slug>/events-schema.json`) so engineering instruments the exact same funnel `/performance-review` reads:

| Event Name | Fires When | Required Properties |
|---|---|---|
| `signup_completed` | Account created (OAuth or email) | `auth_method`, `landing_path`, `utm_campaign`, `template_selected` |
| `workspace_seeded` | Sample project loaded or user data imported | `seed_type` (`sample` \| `import` \| `blank`), `time_since_signup_sec` |
| `first_core_action` | First meaningful action attempted | `action_type`, `succeeded` (`bool`), `error_code`, `time_since_signup_sec` |
| `aha_reached` | Verified Aha threshold crossed | `aha_metric`, `time_since_signup_sec`, `runs_count` |
| `paywall_viewed` | Any gate, usage banner (90%+), or trial recap shown | `trigger_source` (`feature_gate` \| `usage_75` \| `usage_90` \| `usage_100` \| `reverse_trial_day12`), `feature_key`, `usage_pct`, `plan_tier` |
| `upgrade_started` | User clicks primary CTA inside paywall/pricing | `trigger_source`, `target_tier`, `billing_interval` (`monthly` \| `annual`), `usage_pct` |
| `upgrade_completed` | Webhook-verified Stripe/billing payment succeeded | `target_tier`, `billing_interval`, `mrr_cents`, `trigger_source`, `days_since_signup` |
| `day7_retained` | Core action repeated in days 2–7 | `plan_tier`, `core_actions_7d` |

Include a ready-to-run **PostHog HogQL query** in `notes.md` computing `signup_completed → first_core_action → aha_reached → paywall_viewed → upgrade_completed` conversion rates and median `time_since_signup_sec`.

---

## Phase 5: Internal Calibration Rubric (Silent 1–10 Gate)

Score the blueprint privately across five dimensions before presenting (rewrite any dimension `< 8`):

| Dimension | 3/10 (Reject) | 7/10 (Acceptable) | 10/10 (Ship Bar) |
|---|---|---|---|
| **Time-to-Aha** | 6-field form + email verification wall + blank dashboard | OAuth signup + 4-step tooltip tour | 1-click OAuth → pre-seeded runnable sample hitting Aha in `< 120s` |
| **Promise Continuity** | Landing page promises calculator/import; app opens generic settings | Generic welcome banner naming product | Screen 1 pre-loads the exact template/input promised in the ad or landing hero |
| **Paywall Timing & State** | Hard paywall before first output or modal loses unsaved work | Usage wall at 100% with generic pricing link | Preview-on-own-data + 24h grace buffer + `?resume=<state_id>` post-checkout restoration |
| **Copy Specificity** | `"Unlock Pro superpowers!"` | `"Upgrade to Pro for $49/mo"` |Verifiable workspace value recap + exact feature/quota unlocked + 2-click cancel reassurance |
| **Telemetry Completeness** | `"Track signups and upgrades in GA4"` | Named events without properties | Exact 8-event schema + `trigger_source` attribution + HogQL verification query |

---

## Worked SaaS Example (Illustrative — Sample Company `Northpeak AI`)

- **Bottleneck diagnosed:** `Northpeak AI` (`https://northpeak.example`) converted 6.2% of `/pricing` visitors to signup, but only 21% executed a workflow in session one (8-field intake + blank canvas + webhook URL required upfront), and free-to-paid sat at 1.4%.
- **Activation ship:** Cut signup to Google/GitHub OAuth + 1 optional stack chip (`Stripe` / `HubSpot` / `Webhook`); auto-seeded a clickable `"Replay sample Stripe -> Slack webhook"` run on screen 1 so users inspect a live execution trace in 25 seconds; added a 4-item checklist (`[x] Workspace ready`, `[ ] Run sample trace`, `[ ] Swap in your endpoint or import Zapier JSON`, `[ ] Enable zero-cost retry guard`).
- **Paywall ship:** Replaced hard 1,000-run cutoff with a 850-run (`85%`) inline heads-up, a 1,000-run **48-hour buffered queue** ("0 webhooks dropped — upgrade within 48h to flush 42 queued runs"), and a `?resume=flush_queue` Stripe return handler.
- **Retest contract (30 days via `/performance-review`):** `signup_completed -> aha_reached` target `21% -> >=38%`; median `time_since_signup_sec` to Aha `< 180s`; `paywall_viewed -> upgrade_completed` by `trigger_source`.

## Output

Write files first (`start-here/references/output-format.md`):
- `./campaigns/plg-<slug>/plg-blueprint.md` (friction table, screen-1 wireframe + microcopy, paywall states + copy, 30-day retest contract)
- `./campaigns/plg-<slug>/events-schema.json` (8-event PostHog/GA4 spec)
- `./campaigns/plg-<slug>/notes.md` (calibration scores, live page captures, HogQL query)
- Append one line to `./brand/assets.md`

**What's next:**
- `/email-sequences`: write the behavioral stalled-signup and reverse-trial day-10/14 emails keyed to `aha_reached` (~15 min)
- `/pricing-strategy`: re-check tier limits or value metrics if `paywall_viewed` is high but `upgrade_completed` lags (~20 min)
- `/churn-and-referrals`: pair clean Free-tier downgrades with cancel-save flows and post-Aha referral credits (~20 min)
- `/performance-review`: review 14-day and 30-day cohort conversion by `trigger_source` and log winners to `learnings.md` (~15 min)

## When the user edits your work

Apply the edit, save a gold case to `./brand/gold/<this skill>/` and 1–3 checks to `./brand/checks.md`, and confirm in one line (`${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`).
