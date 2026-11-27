# Report Structure & Writing Standards

## Executive Structure

Every diagnosis follows seven clean sections (`00` through `06`):

- **00 Business Context (`business`):** Plain-language breakdown of what the product does (`Central Entity`), who uses vs. pays, pricing/access model, current acquisition channels, discovery-to-paid path, and the single growth question guiding the report.
- **01 Executive Verdict (`verdict`, `verdict_action`, `summary`):** One decisive thesis headline + concrete action line + 2–4 summary cards (strengths vs. priority gaps).
- **02 Search & AI Visibility (`seo`):** Headline conclusion + optional keyword/traffic table (preserving exact target query strings) + AI readiness & buyer-prompt accuracy check (`/llms.txt`, `robots.txt` AI crawlers, JSON-LD, misrepresentation flags) + 1–3 structured findings (`What Works | Gap | Business Impact | Recommended Fix`).
- **03 Social & Off-Site Distribution (`social`):** Headline conclusion + official channel, founder account, and third-party mention findings.
- **04 Competitors & Benchmarks (`peers`):** 2–3 cards explicitly labeled by role (`Direct Peer`, `SERP Rival`, `GTM Reference`), each split into `What We Observed`, `Playbook`, `Takeaway for <Company>`, and `Where It Does Not Apply`.
- **05 Growth Priorities (`actions`, `defer`):** 1–3 ordered actions (why now + concrete 14d/30d Retest Contract signal to double down) plus one explicit deferral block.
- **06 Data Notes & Public Sources (`limits`, `sources`):** Collapsible disclosure of sample dates, public-data boundaries, and verifiable URLs.

## Editorial Rules

1. **Every heading is a conclusion**, not a topic label (write "Comparison queries convert fastest, yet no comparison pages exist", not "SEO Analysis").
2. **No internal mechanics in the client HTML:** never disclose internal API endpoints (`api.beatapi.io`, `capabilities/run`), credits, per-call costs, third-party SEO vendor names, skill versions, or review rounds (when diagnosing BeatAPI itself, the subject brand name may appear normally while internal vendor-disclosure phrases and API endpoints stay strictly banned). Put public-data boundaries cleanly in Section 06.
3. **One recommendation lives in one place:** state each action completely once in Section 05; earlier sections keep fixes to 1–2 sentences pointing forward.
4. **Exact numbers with context:** every metric carries its geography, date/window, and plain-language meaning right beside it.
5. **Length budget:** English reports target **1,800–3,200 words** (hard cap 4,200); Chinese reports target **4,500–6,000 Han characters** (hard cap 7,200).
