---
name: launch-stress-test
description: Stress-test a product positioning, offer, pricing page, or launch narrative before spending ad budget — runs a 3-lens devil's-advocate executive board and a segmented simulated buyer panel via scripts/jev_buyer_panel.py (BeatAPI model:jev-1.14 calibrated noul/choice/score/box scoring). Use before a launch, rebrand, pricing change, or paid campaign to expose fatal objections early.
when_to_use: launch stress test, stress test my idea, test my offer, buyer panel simulation, pre-launch validation, test willingness to pay, devil's advocate review, validate positioning before launch
argument-hint: "[offer, landing page URL, or positioning draft to stress-test]"
metadata:
  beatapi:
    version: 1.0.1
    layer: strategy
    reads: [product-information, brand-manifest, positioning, audience, voc, competitors, learnings]
    writes: [assets]
    optional-keys: [BEATAPI_API_KEY]
    enhances_with:
      - toolset: creative
        gains: "evaluates segmented buyer personas in ~200ms per call via BeatAPI model:jev-1.14 structured probability and choice distributions"
      - toolset: web-scrape
        gains: "reads the live landing or pricing page via BeatAPI Web Read so the panel scores what visitors actually see"
---

# Launch Stress Test (`launch-stress-test`)

Founders and marketers read their own landing pages knowing the backstory. Strangers read the hero for four seconds with three competitor tabs open and a budget freeze in mind. Before spending paid-ad budget, shipping a pricing overhaul, or posting on Show HN / Product Hunt, this skill runs your exact stimulus through a **hostile 3-lens executive board** and a **segmented buyer-panel simulation** (`scripts/jev_buyer_panel.py` powered by BeatAPI `model:jev-1.14`), then pairs every fatal flaw with an exact rewrite and a 5-buyer human verification script.

> **IMPORTANT EPISTEMIC BOUNDARY (MANDATORY IN EVERY REPORT — KEYED OR KEYLESS):**
> **`SIMULATED BUYER-PANEL SIGNALS`** — Whether scored via BeatAPI `model:jev-1.14` or local model estimation, synthetic persona distributions measure **message clarity, positioning contrast, and relative objection risk** across buyer archetypes. They are **NOT ground-truth human market research** and never replace real customer interviews, live checkout tests, or `/performance-review` cohort data. Never cite simulated panel probabilities in public marketing copy.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for launch-stress-test`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If unavailable, read `reads:` directly. If the user supplies a live URL, fetch the rendered page first via BeatAPI `data:web.read` (`$0.002`/page) or `WebFetch` so you test the actual live copy—never an idealized summary.)

---

## Phase 1: Lock the Exact Test Stimulus

Extract or write the stimulus verbatim into `./campaigns/stress-test-<date>/stimulus.md` (`<= 20 lines`, zero charitable paraphrasing—if the headline on the page is vague, keep it vague in the stimulus so the test catches it):
1. **Above-the-fold Hero:** exact eyebrow, `H1`, subheadline, primary CTA button text, and friction line under the button.
2. **Offer & Pricing:** exact tiers, value metric, free tier/trial terms, overage rules, and guarantee (or `"none stated on page"`).
3. **Proof Shown:** exact customer counts, named metrics, security badges, or UI visuals actually present on the draft/page.
4. **Target ICP & Default Status Quo:** who the page wants to convert and what they do today instead (competitor X, spreadsheets, homegrown script, do nothing).

If comparing two variants (e.g., `Angle A: Speed` vs `Angle B: Zero Step Multipliers`, or `$49/mo` vs `$89/mo`), lock both stimuli identically except for the variable under test.

---

## Phase 2: Three-Lens Hostile Executive Board

Attack the stimulus independently from three non-sycophantic operator chairs. Each lens must name **the #1 failure mechanism**, quote the exact line in `stimulus.md` that triggers it, and state **one concrete rewrite**:

1. **The Skeptical Budget Holder / CFO:**
   - *Questions:* Why switch off our working status quo this week? What hidden migration, training, or overage cost is buried behind this price? Would I approve this expense from the page alone?
2. **The Category & Positioning Critic:**
   - *Questions:* Cover the logo—could three incumbents in `competitors.md` publish this hero unchanged? Is the mechanism named and falsifiable, or is it `"AI-powered seamless workflows"` wallpaper?
3. **The Funnel & Unit-Economics Operator:**
   - *Questions:* Does the CTA match the buyer's awareness and ACV (`Book a Demo` blocking a `$39/mo` PLG tool, or `Start Free` with zero enterprise path on a `$25k` security sale)? Where will 80% of clicks leak in the first 60 seconds?

---

## Phase 3: Segmented Buyer Panel Scoring (`scripts/jev_buyer_panel.py` + `model:jev-1.14`)

Build **6–8 distinct buyer personas** grounded in `audience.md` and `voc.md`. **Mandatory composition rule:** at least **3 personas must be skeptical, budget-constrained, security-conscious, or happy with an incumbent**—an all-enthusiast panel produces useless flattery.

### Valid `model:jev-1.14` Question Schema (Enforced by `jev_buyer_panel.py`)
BeatAPI `model:jev-1.14` accepts **only four structured question types** (`noul`, `choice`, `score`, `box`—never `likelihood`). Always validate your JSON spec with `--dry-run` before making live calls:

- **`noul`** — calibrated `[0, 1]` probability returned under the `"noul"` key for a binary action (`instructions` required; optional `criteria: {"true": "...", "false": "..."}`). Example: `"Would this persona click the primary CTA within 15 seconds?"`.
- **`choice`** — categorical pick over `2+` mutually exclusive options defined in an object `criteria: {"option_key": "definition", ...}` (e.g., `unclear_value`, `price_friction`, `missing_proof`, `switching_cost`, `wrong_fit`, `none_ready`).
- **`score`** — ordinal position (`0`-indexed across ordered labels) defined in an ordered list `criteria` of `1..10` label strings (e.g., `["1 - indistinguishable", "2 - vague", "3 - clear fit", "4 - strong edge", "5 - unmistakable"]`).
- **`box`** — image bounding-box localization (`instructions` required, paired with optional `assets` map of Base64 image objects `{"type": "image", "format": "png"|"jpg"|"jpeg", "data_base64": "<base64 without data: prefix>"}` — e.g., locating the hero CTA or pricing anchor on a landing-page screenshot).

### Execution Commands (`BEATAPI_API_KEY` auto-resolved from env / active brand `.env` / root `.env`)

Write `./campaigns/stress-test-<date>/panel-input.json`, validate schema, and execute:

```bash
# 1. Validate persona & question schema locally (zero network calls)
python3 ${CLAUDE_SKILL_DIR}/scripts/jev_buyer_panel.py \
  ./campaigns/stress-test-<date>/panel-input.json \
  --dry-run \
  --out ./campaigns/stress-test-<date>/

# 2. Run live calibrated scoring on https://api.beatapi.io/v1/capabilities/run (model:jev-1.14)
python3 ${CLAUDE_SKILL_DIR}/scripts/jev_buyer_panel.py \
  ./campaigns/stress-test-<date>/panel-input.json \
  --out ./campaigns/stress-test-<date>/
```

*(Aliases `--input <spec.json>` and `--output <dir-or-file.json>` are also accepted. Outputs are written to `buyer-panel.json` and `buyer-panel.md` inside `--out`.)*

**Fallback when `BEATAPI_API_KEY` is absent:** run `--dry-run` to validate the persona & question JSON structure, score the exact same 6–8 personas and `noul`/`choice`/`score` dimensions transparently in-model, and label the table `SIMULATED BUYER-PANEL SIGNALS (LOCAL MODEL ESTIMATE — set BEATAPI_API_KEY for calibrated model:jev-1.14 distributions)`.

---

## Phase 4: Fix-Before-Launch Verdict & Human Validation Script

Synthesize Board + Buyer Panel outputs into four actionable deliverables:
1. **Decisive Gate Verdict:** **`GO`** (clear differentiation, `>= 0.45` target-ICP CTA probability, zero fatal trust gaps), **`FIX-FIRST`** (strong core offer blocked by 1–3 fixable headline, proof, or pricing-clarity flaws), or **`RETHINK`** (saturated angle or broken willingness-to-pay across core ICP personas).
2. **Persona Scorecard Table** (explicitly headed **`SIMULATED BUYER-PANEL SIGNALS`**): persona role & status quo · CTA `noul` · Self-Serve Pay `noul` · Differentiation `score` (`0`-indexed position across the configured `criteria` labels, e.g. `0–4` for the 5-label default) · Top `choice` Objection.
3. **Top 3 Fatal Objections → Side-by-Side Fixes:** quote the failing stimulus element, explain why skeptical personas rejected it, and write the **exact replacement headline, pricing fence, proof block, or FAQ** ready to paste into `/landing-page` or `/direct-response-copy`.
4. **5-Buyer Real-World Validation Script:** 4 non-leading questions to run in 15-minute live user calls or DM teardowns (5-second screen share test, status-quo switching trigger, price-anchor reaction, "what almost stopped you from clicking?") plus a **14-day Retest Contract** for `/performance-review` once real traffic hits the page.

---

## Phase 5: Internal Calibration Rubric (Silent 1–10 Gate)

Check silently before presenting (`>= 8/10` on all 5):
- **Stimulus Fidelity:** quotes exact live/draft text rather than improved paraphrases.
- **Persona Realism:** includes `>= 3` skeptical/incumbent-loyal personas grounded in `voc.md`.
- **Schema Accuracy:** `panel-input.json` passes `jev_buyer_panel.py --dry-run` using valid `noul`/`choice`/`score`/`box` definitions.
- **Simulation Honesty:** prominent `SIMULATED BUYER-PANEL SIGNALS` disclaimer appears in both saved report and chat summary; zero synthetic numbers framed as empirical survey data.
- **Actionable Rewrites:** every flagged objection carries finished replacement copy or packaging adjustments.

## Worked SaaS Example (Illustrative — Sample Company `Northpeak AI`)

- **Stimulus tested:** Draft launch hero `"The AI-Native Orchestration Layer for Modern Revenue Teams — Start Free Trial"` at `$99/mo` with no free run count or retry policy shown on screen 1.
- **Panel run (`6 personas` via `jev_buyer_panel.py`):** Mean differentiation `score` landed at `1.6` (0-indexed on the 5-label scale `0..4`); `choice` top objection was `unclear_value` (`0.54`) for RevOps leads and `price_friction` (`0.61`) for current Zapier users burned by step multipliers.
- **Verdict (`FIX-FIRST`) & Rewrite:** Replaced vague category hero with `"Build a 12-Step Webhook Workflow. Pay for 1 Completed Run — Failed Retries Free"`, surfaced `"1,000 completed runs/mo free · No card"` under CTA, and re-ran panel (`differentiation score: 1.6 -> 3.4` on `0..4` scale, RevOps ICP CTA `noul: 0.28 -> 0.64` — *simulated pre-launch signal, scheduled for live A/B verification in `/landing-page`*).

## Output

Write files before summarizing (`start-here/references/output-format.md`):
- `./campaigns/stress-test-<date>/stress-test-report.md`
- `./campaigns/stress-test-<date>/stimulus.md`, `panel-input.json`, `buyer-panel.json`, and `buyer-panel.md` (when `jev_buyer_panel.py` ran)
- Append one line to `./brand/assets.md`

**What's next:**
- `/direct-response-copy` or `/landing-page`: apply the Top 3 objection-killing rewrites and ship the A/B variant (~20 min)
- `/pricing-strategy`: adjust value metric or tier fences if `price_or_overage_fear` dominated (~20 min)
- `/launch-distribution` or `/paid-ads`: proceed to launch once `FIX-FIRST` rewrites are live (~20 min)
- `/performance-review`: compare real landing-page conversion against pre-launch predictions after 500+ sessions (~15 min)

## When the user edits your work

Apply the edit, save a gold case to `./brand/gold/<this skill>/` and 1–3 checks to `./brand/checks.md`, and confirm in one line (`${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`).
