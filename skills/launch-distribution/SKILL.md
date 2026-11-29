---
name: launch-distribution
description: Plan and execute a coordinated T-21 to T+14 online product launch across Product Hunt, Show HN (Hacker News), Reddit, X, LinkedIn, partner newsletters, and curated AI/SaaS directories — with live BeatAPI community recon, platform-native copy-paste assets, anti-ban guardrails, and UTM signup attribution. Use when launching a new SaaS, AI product, developer tool, major v2 feature, or open-source release.
when_to_use: launch distribution, product hunt launch, hacker news launch, directory submissions, launch checklist, launch day playbook, community launch, show hn
argument-hint: "[product URL, launch tier/date, and primary conversion goal]"
metadata:
  beatapi:
    version: 1.0.1
    layer: distribution
    reads: [product-information, brand-manifest, positioning#chosen-angle, voice-profile#voice-summary, audience, voc, creative-kit, learnings]
    writes: [assets]
    optional-keys: [BEATAPI_API_KEY, ZERNIO_API_KEY, BUFFER_ACCESS_TOKEN]
    enhances_with:
      - toolset: social-data
        gains: "studies recent winning launches on X, Reddit, and YouTube and verifies active subreddit norms via BeatAPI Social Data"
      - toolset: web-search
        gains: "verifies live AI/SaaS directory submission URLs, pricing/dofollow status, and recent Show HN / Product Hunt winners"
      - toolset: creative
        gains: "renders 60s silent-legible product demo videos, Product Hunt gallery slides, and OG cards via /creative"
---

# Online Launch Distribution (`launch-distribution`)

Most SaaS and AI launches flop for one of two reasons: treating launch as a single Tuesday morning link-drop with identical corporate copy pasted across six platforms, or getting banned on Hacker News and Reddit in the first 20 minutes via upvote solicitation and salesy throat-clearing. A compounding online launch is a **synchronized T-21 to T+14 sequence** where each channel gets a **native artifact matched to its culture**, every link carries clean **UTM attribution**, and post-click onboarding (`/plg-activation-and-paywall`) is verified before traffic spikes.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for launch-distribution`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If unavailable, read `reads:` directly. Ask only for the product URL, launch tier—**Tier 1 Flagship**, **Tier 2 Major Feature/v2**, or **Tier 3 Changelog Drop**—target window, and whether an interactive demo/free tier is live without a sales call.)

If `/launch-stress-test` hasn't run on the launch hero and offer yet, flag any obvious positioning or gating blocker upfront (e.g., **never launch a `"Book a Demo"` wall on Show HN or Reddit**—ship an ungated sandbox, open repo, or free calculator first).

---

## Phase 1: Channel-to-ICP Selection & Live Community Recon

Pick **3–5 primary launch surfaces** matched strictly to how the buyer discovers tools (skip channels your ICP mocks):

| Buyer / Product Archetype | Tier-1 Launch Surfaces | Secondary / Compounding Surfaces | Skip / Trap |
|---|---|---|---|
| **Developer Tools, Infra, Open-Source, Technical AI** | **Show HN**, GitHub README + release notes, X founder technical demo video, targeted engineering subreddits (`r/devops`, `r/LocalLLaMA`, `r/selfhosted`) | Lobsters (invite/domain standing only), Dev.to technical post, curated dev newsletters | Generic AI hype directories; marketing-speak on HN |
| **B2B PLG SaaS, RevOps, Design, Productivity** | **Product Hunt**, LinkedIn founder narrative + native video/carousel, X launch artifact + reply link, G2 / AlternativeTo / SaaSHub | Partner/integration co-marketing swaps, niche Slack/Discord `#tools` channels, customer newsletter | Show HN if non-technical wrapper with gated trial |
| **AI Prosumer Apps, Creator Tools, Digital Products** | X + YouTube Shorts / Reels 45s workflow demo, Product Hunt, Reddit workflow showcases, curated AI directories | Affiliate/creator early-access seeds, Substack/Beehiiv cross-promotions | Enterprise LinkedIn whitepapers |

### Live Community Recon (`BEATAPI_API_KEY` or Web Search)
- Query BeatAPI Social Data (`reddit`, `twitter`, `youtube`) and `data:web.search` to inspect **3 recent high-performing launches** in the exact category and verify **current self-promotion rules** on the 3–5 target subreddits (many require `10:1` comment history, `[Showoff Saturday]` flair, or ban direct pricing links in the body). Record exact subreddit rules in `./campaigns/launch-<slug>/notes.md`.

---

## Phase 2: T-21 to T+14 Sequenced Runbook & Ready-to-Post Assets

### Window 1: Pre-Launch Readiness (`T-21` to `T-1`)
1. **Landing & Activation Stress-Check:** confirm `/landing-page` hero matches launch tagline, mobile 375px works, rate limits / Hug-of-Death caching hold on free sandboxes, and `/plg-activation-and-paywall` hits Aha in `< 2 minutes`.
2. **Visual Launch Pack (`-> /creative`):**
   - **60-second silent-legible product demo video** (`16:9` for X/PH/HN, `1:1` or `4:5` for LinkedIn): seconds `0–3` show the real UI solving the problem (zero logo splash screen!), burned-in clean captions for muted autoplay.
   - **5 Product Hunt gallery cards** (`1270x760`): Card 1 outcome + UI, Card 2 before/after mechanism, Card 3 live workflow trace, Card 4 pricing/free-tier transparency, Card 5 architecture/integrations.
3. **UTM & Attribution Contract:** lock exact parameters per channel (`?utm_source=producthunt|hackernews|reddit-<subname>|x-founder|linkedin-founder&utm_medium=launch&utm_campaign=<launch-slug>`)—**exception:** Show HN often prefers clean root or `/playground` URLs without long UTM tails (measure HN via `Referer: news.ycombinator.com` + direct spike window in GA4/PostHog).

### Window 2: Launch Day Copy-Paste Kit (`T-0` — All Assets Written Finished)

Write every asset in full inside `./campaigns/launch-<slug>/launch-kit.md` (never leave `[insert story]` blanks where brand context already supplies facts):

1. **Product Hunt Kit (00:01 PT publish window):**
   - **Tagline (`<= 60 chars`):** concrete mechanism + audience (`"Per-run workflow automation — zero step multipliers"`), never `"The #1 AI platform for everything"`.
   - **Short Description (`<= 260 chars`)** + **5 Gallery Slide Headlines**.
   - **Maker First Comment (`180–280 words`):** honest problem origin, what existing tools get wrong, how it works under the hood, transparent pricing + launch perk (e.g., bonus credits, never fake countdowns), and **one genuine product question** inviting critique.
   - **Anti-Penalty Rule (Hard):** never buy upvotes, never paste direct `"Please upvote us!"` links in public Slack/Discord blasts, and never use newly created sockpuppet accounts. Share the discussion context with real users/peers and ask for honest feedback—PH's anomaly detector strips coordinated vote rings and buries the listing.
2. **Show HN Kit (`Show HN: <Product> – <Plain 50-char technical description>`):**
   - **Strict HN Rules:** link directly to something people can **try immediately without signing up or entering a card** (interactive sandbox, live repo, runnable demo). Zero exclamation marks, zero buzzwords (`revolutionary`, `supercharge`, `AI-powered`).
   - **Founder Technical Comment:** stack & architecture trade-offs, where the system still breaks or has limits today, how pricing/sustainability works, and invitation for technical edge cases. Answer every critical comment within minutes with engineering candor, never defensiveness.
3. **Reddit Community Posts (2–3 tailored drafts, 1 per target subreddit):**
   - Built as standalone practitioner write-ups (benchmark lessons, architecture teardown, or free open utility) that deliver full value even if no link existed; disclose `"I'm one of the builders of <Name>"` in plain first-person; put the product link only where the subreddit's exact rules permit.
4. **X & LinkedIn Launch Arc (`T-0` + `T+2` follow-through):**
   - **X:** native 60s demo video + punchy plain-spoken hook on the main post; external link + documentation in **Reply 1** (avoids X's body-link reach penalty); `T+2` follow-up sharing real launch-day telemetry/questions learned.
   - **LinkedIn:** founder build lesson + carousel/video + first-hour comment plan (`2` technical deep-dive comments posted immediately by founder).

### Window 3: Compounding Tail & Curated Directories (`T+1` to `T+14`)
- Ship `./campaigns/launch-<slug>/directories.csv` with **15–20 vetted, high-signal listings** matched to category (e.g., *B2B/SaaS:* `G2`, `Capterra`, `AlternativeTo`, `SaaSHub`, `Product Hunt Ship/Launch`, `BetaList`, `Indie Hackers`; *AI/Dev:* `There's An AI For That`, `Futurepedia`, `Toolify`, `DevHunt`, `Console.dev`, relevant GitHub `awesome-*` PRs where genuinely eligible) including `Directory | URL | Category Fit | Cost (Free vs Paid) | Link Type (dofollow/nofollow) | 50-char / 160-char / 300-char Copy`. Flag pay-to-list directories transparently; **never** recommend automated 500-directory spam blasts (toxic link farms).
- **Publish & Safety Gate:** all posts, submissions, and emails are delivered as **local files/drafts**—a human posts each live and replies personally in community threads.

---

## Phase 3: Internal Calibration Rubric (Silent 1–10 Gate)

Verify `>= 8/10` across all five dimensions before saving:
- **Channel-ICP Fit & Tryability:** zero gated `"Book a Demo"` links sent to Show HN or developer Reddit; target subreddits checked against real self-promo norms.
- **Anti-Slop Native Voice:** PH, Show HN, Reddit, X, and LinkedIn drafts read like distinct native pieces—zero copy-pasted press-release paragraphs.
- **Platform Safety & Ethics:** explicit ban on upvote rings, astroturfing, and spam directory blasts; X reply-link and HN direct-sandbox rules enforced.
- **Attribution Hygiene:** complete UTM table + HN referrer tracking + directory tracker CSV written.
- **T+14 Retest Contract:** defines channel-level **`Visitors -> Activated Signups (aha_reached) -> Paid Upgrades`** review for `/performance-review` (vanity upvotes don't pay server bills).

## Worked SaaS Example (Illustrative — Sample Company `Northpeak AI`)

- **Launch scope:** Tier-1 launch of `Northpeak AI` (`https://northpeak.example`) + open-source webhook retry benchmarker.
- **Sequencing:** `T-7` ran `/launch-stress-test` and shipped ungated `/tools/automation-cost-calculator` + 60s trace demo video; `T-0 Tuesday` launched on **Product Hunt** + **X/LinkedIn** (`utm_campaign=northpeak-v1-launch`); `T+2 Thursday` ran **Show HN** pointing directly to the zero-login live webhook sandbox (`Show HN: Northpeak – Idempotent webhook workflows billed per completed run, not per step`); `T+3..T+10` submitted 16 vetted SaaS/DevTools directories (`AlternativeTo` under Zapier/Make, `DevHunt`, `SaaSHub`, `G2`).

## Output

Write files before summarizing (`start-here/references/output-format.md`):
- `./campaigns/launch-<slug>/launch-kit.md` (runbook, UTM contract, finished PH / Show HN / Reddit / X / LinkedIn drafts, T+14 retest contract)
- `./campaigns/launch-<slug>/directories.csv` (15–20 vetted directory rows + tailored blurbs)
- `./campaigns/launch-<slug>/notes.md` (community rules checked, reference launches, calibration check)
- Append one line to `./brand/assets.md`

**What's next:**
- `/creative`: render the 60-second silent-legible demo video and 5 Product Hunt gallery cards (~20 min)
- `/plg-activation-and-paywall`: verify the zero-friction sandbox and Day-1 activation checklist before launch traffic lands (~20 min)
- `/email-sequences`: stage the warm-list launch announcement and launch-week trial onboarding sequence (~15 min)
- `/performance-review`: run T+14 attribution review comparing channel signups against `aha_reached` and paid upgrades (~15 min)

## When the user edits your work

Apply the edit, save a gold case to `./brand/gold/<this skill>/` and 1–3 checks to `./brand/checks.md`, and confirm in one line (`${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`).
