# AEO judgment: what moves citations and what's cargo cult

Load before AUDIT Phase 4 (diagnosis) and before recommending anything in OPTIMIZE. This file is the calibration layer: where the leverage is, how to spot snake oil, and when to tell a client not to bother. Current figures live in `aeo-facts.md`.

---

## The leverage hierarchy (where an hour of work goes furthest)

1. **Content format dominates.** AI answers are assembled from extractable passages. A page whose heading matches the question and whose first 40 to 80 words answer it on their own gets cited. A better-researched page that buries the answer in paragraph six doesn't. Most visibility gaps close with editing, not new technology.
2. **Original data is the only durable moat.** Format can be copied in an afternoon; a number only you generated can't. Citations to a proprietary number survive churn far better than citations to a well-formatted summary, because the number has exactly one source. If a brand can do one thing this quarter, it's publishing one real stat.
3. **Entity clarity is a disqualifier, not a booster.** Fixing an ambiguous identity (inconsistent names, no Organization markup, anonymous authors) removes a reason not to be cited. It won't earn citations a page hasn't earned on format and substance.
4. **Schema helps at the margin, if at all.** About half of cited pages carry structured data, but so do most professionally built pages, and a matched-control test found no citation lift from adding it. Treat it as cheap attribution hygiene. Anyone selling schema as the AI-search strategy has the hierarchy upside down.
5. **Technical prerequisites (IndexNow, `/llms.txt`, AI crawler access) are worth their exact setup cost.** Crawler access (`OAI-SearchBot`, `PerplexityBot`, `Claude-SearchBot`, `Googlebot`) is a hard prerequisite; `/llms.txt` and clean `SoftwareApplication` / `Organization` JSON-LD take minutes to ship and reduce pricing/capability hallucinations when an assistant reads the domain directly. Ship them cleanly via a local branch patch, then focus on substance and third-party citations.

The diagnostic consequence: when a competitor wins a citation, check format first, data second, entity third, schema last. An audit that concludes "add more schema" without checking the winner's answer blocks has diagnosed in the wrong order.

Three things sit around that hierarchy:

- **On Google's AI surfaces, organic rank comes first.** The most careful study so far held organic rank constant and found most of the apparent effect of schema and entity richness disappeared, while the top organic results got the bulk of the citations (figures in `aeo-facts.md`). So before diagnosing format on a Google question, check where the brand's best page ranks for the search version of it. A page on page three needs ranking work, not answer blocks. ChatGPT and Perplexity retrieve more widely, so rank matters less there.
- **Where the answer comes from sets the lane.** If the answers lean on roundups, threads or reference sites, on-site edits can't close the gap: the work is getting into those sources. If they lean on brand and product pages, the page itself can win. Read the source kinds before choosing between a retrofit and an outreach plan.
- **What the one controlled experiment found.** Adding quotations from named people, original statistics and cited sources lifted a page's visibility in generated answers; keyword stuffing and an "authoritative" tone did nothing or hurt. That's the craft side of formats and data, and it's cheap.

## Snake-oil detection (tools, agencies, guides)

The AI-visibility vendor market is where the SEO vendor market was in 2005. Tells that a tool, agency or guide is selling cargo cult:

- **Recommends HowTo schema** (removed in 2023) or promises FAQ rich results (removed for every site in May 2026). Their facts are years old.
- **Sells a one-time "AI visibility score" with no monitoring.** Most cited URLs don't survive a month. A single score is a photograph of the weather sold as a climate report.
- **Promises guaranteed citations or "rankings" in ChatGPT.** Nobody controls a probabilistic retrieval and generation pipeline. Honest vendors talk odds and drivers.
- **"Proprietary AI-optimization markup" or secret tags.** There is no secret channel. The levers are public: format, data, entities, freshness, distribution.
- **Reports mentions as wins without separating CITED from MENTIONED.** Being described by sources you don't control is exposure, not authority, and it can be negative exposure.
- **Reports a percentage without a denominator.** "You're 40% visible" over which questions, which engines, which city, observed how many times? No denominator, no finding.
- **Topic-level share of voice for a niche or local topic.** Check what the tool resolved the topic to. At that granularity, corpus tools often match the wrong thing (a mobile repair trade read as a consumer product), and the share is about something else.
- **Volume promises** ("500 AI-optimized pages"). Cited pages are dense, sourced and current. Thin programmatic pages without per-row data fail both Google spam classifiers and LLM retrieval quality filters.

## Why SaaS & AI products with original data win out of proportion

AI assistants answer comparison and workflow questions with sources that supply specifics: benchmarks, latency numbers, pricing tables, and named trade-offs. SaaS, developer tools, and online platforms sit on exactly that raw material (anonymized product telemetry, benchmark harnesses, migration timings), and their buyers ask specific, high-intent questions ("best SOC 2 workflow tool for 50-person Linear teams") where a single citation drives high-intent trials. A 30-person SaaS company that publishes one credible, reproducible benchmark can out-cite a giant incumbent publishing generic thought leadership, because the assistant needs the concrete number and only one domain has it.

## The traffic-quality reframe (set expectations before the audit lands)

Clients anchor on raw sessions, and AI search won't bring old top-of-funnel click volume back. Most informational searches resolve without a click, and pages under an AI Overview lose a large share of clicks even when cited (current figures in `aeo-facts.md`). Reframe upfront: the AI answer is the shortlist gatekeeper, the click that survives arrives pre-qualified, and AI-referred visitors convert materially higher than generic organic traffic. Measure **share of model on buyer-intent prompts**, **zero pricing/feature misrepresentation**, and **AI-referred trial/signup conversion**, not raw blog sessions.

## Global & multi-language SaaS: run per market and language

Global web products selling into non-English markets (e.g., Japan, Germany, LATAM, Simplified/Traditional Chinese) cannot extrapolate US English AI answers to other locales:

- **Query in the buyer's native language and country.** Perplexity and ChatGPT retrieve completely different regional media, developer communities (e.g., Qiita/Zenn in Japan, Habr, Reddit), and directories per language.
- **Misrepresentation is highest on translated pricing/docs.** Stale localized docs or cross-language canonical bugs (`crawl_audit.py` `hreflang_issues`) frequently cause assistants to tell Japanese or European buyers that a feature or currency isn't supported.
- **Wrong pricing or capability facts are ALWAYS Priority 1.** When an assistant tells buyers your self-serve $49/mo product "requires an enterprise quote" or "lacks API access", fixing the stale source page and shipping explicit pricing/feature facts in HTML + JSON-LD + `/llms.txt` pays back faster than any net-new blog post.

## Where the click lands

When an assistant sends a high-intent visitor, it usually links straight to a `/pricing`, `/vs/<competitor>`, `/integrations/<tool>`, or documentation page rather than the homepage. Ensure those deep pages carry transparent pricing units, compatibility facts, security posture, and a frictionless self-serve CTA.

## When NOT to bother (say so, save their budget)

- **Commodity SKU catalogs with zero original testing.** Pure shopping queries resolve through merchant feeds; invest in feed hygiene, reviews, and original comparison testing guides instead.
- **Pre-PMF products with no differentiated mechanism or proof.** If there is no concrete reason an assistant should recommend the product over established category leaders, sharpen positioning (`/positioning-angles`) and ship a real benchmark or free tool (`/lead-magnet`) first.
- **Teams needing pipeline inside 14 days from zero.** Citation gains follow crawl, index, and third-party publication cycles measured in 4–8 weeks; pair GEO fixes with `/paid-ads` or `/launch-distribution` when immediate volume is required.

## Reading churn without panicking (MONITOR calibration)

- Losing 1 or 2 citations between monthly runs is base-rate weather. Flag a pattern only when the same question is lost two runs in a row, or losses cluster in one question kind.
- A citation lost to a fresher page is a freshness problem (cheap fix: update the page, re-ping). One lost to a page with original data is a substance problem (expensive fix: build the asset). Diagnose before reacting.
- New entrants in the citation table are the earliest competitor signal you'll get. They appear here before they show up in ad libraries or pricing pages. Route real ones to /competitive-intel.
