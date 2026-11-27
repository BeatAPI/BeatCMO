---
name: ai-search
description: Audits whether ChatGPT, Perplexity, Gemini, and Google AI Overviews cite and accurately describe a SaaS, AI product, developer tool, or online brand across 10-20 buyer-intent prompts — checks AI readiness (/llms.txt, robots.txt AI crawlers, JSON-LD entity graph) and AI misrepresentation (stale pricing or wrong limits), ships high-leverage GEO fixes and local repo patches, and monitors citation movement over time.
when_to_use: ai search audit, am I cited by ChatGPT, does ChatGPT recommend my business, AI Overviews visibility, share of model, AEO, GEO, generative engine optimization, why does Perplexity recommend my competitor, AI recommends my competitor instead of me, AI misrepresentation check, llms.txt, get cited by AI, AI citation monitoring, answer engine optimization
argument-hint: "[brand/domain or nothing] | optimize | monitor"
metadata:
  beatapi:
    version: 1.0.0
    layer: growth
    reads: [product-information, positioning, keyword-plan, competitors#competitor-profiles, voc, brand-manifest]
    writes: [assets]
    optional-keys: [BEATAPI_API_KEY]
    enhances_with:
      - toolset: web-scrape
        gains: "fetches winning cited pages, /llms.txt, and /robots.txt in full to inspect answer blocks, dates, and schema"
      - toolset: web-search
        gains: "captures live Google SERPs and conversational buyer-prompt retrieval sets via BeatAPI Web Search"
      - toolset: seo-data
        gains: "checks organic ranking positions and domain authority upstream of AI Overview citations"
---

# AI Search & Readiness (`ai-search` — AEO / GEO)

A growing share of software and online buyers shortlist vendors inside ChatGPT, Perplexity, Gemini, or Google AI Overviews before opening a single homepage. Worse than being absent is **AI misrepresentation**: an assistant quoting your deprecated 2024 tier price, claiming you lack an integration you shipped six months ago, or confusing your brand with an unrelated tool. This skill runs a reproducible **10–20 buyer-prompt Share-of-Model + AI Readiness + Misrepresentation Audit**, diagnoses why cited winners win, ships surgical on-site and repo-level fixes, and locks a **Retest Contract** (`MONITOR` mode).

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for ai-search`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code use the folder this file was read from, e.g. `.agents/skills/ai-search`. If the script or python3 is unavailable, read the brand folder directly: `./brands/<slug>/` when `./brands/active` names one, else `./brand/`; then `MARKETING.md`, `preferences.md` and the files in `reads:`. If none exist, proceed standalone and ask only for the domain and one sentence on what it sells.)


## Modes

| Trigger | Mode |
|---|---|
| Default: a domain, a brand name, or nothing | **AUDIT** |
| "optimize", "fix", "llms.txt", "make us citable" | **OPTIMIZE** |
| "monitor", "what changed", or any scheduled or non-interactive run | **MONITOR** |

MONITOR asks zero questions. OPTIMIZE without a prior audit runs a compressed AUDIT first. Quick Mode: a narrow ask ("are we cited for this one question?") gets a single capture and a one-paragraph answer, no files unless asked.

## Measurement rules (all modes)

These are what make an audit worth re-running:
- **Sample, don't sweep.** 10 to 15 questions is the useful range. Freeze them verbatim in the audit; MONITOR repeats exactly that list.
- **Count over what you observed.** Report "named in 7 of 12 observed answers", never "58% visible" over questions you attempted. A question whose answer you couldn't capture is NOT OBSERVED, never ABSENT.
- **Four states per answer and entity:** CITED (its own site is a source), MENTIONED (named, but its site isn't a source, so others tell its story), ABSENT (the answer was observed and it isn't there), NOT OBSERVED.
- **Answers vary run to run.** Repeated runs of the same prompt share only a minority of their sources (figures in `references/aeo-facts.md`). Run the top questions twice or across engines, and treat one run as a sample.
- **Claims are about the answers collected,** not about "what ChatGPT thinks". Say which engine, which date, which location.
- **A failed capture is never a finding.** A timeout, an out-of-credit error or a page that wouldn't load is NOT OBSERVED. One audit tool once counted errors as gaps and told well-known brands they were missing from answers they were in. Never write "you're invisible" over a run with failed or unobserved captures, and never claim a site is blocked or unreadable because your own fetch failed.

## Mode 1: AUDIT

### Phase 1. Build the question set

**If `keyword-plan.md` exists,** start from its commercial and comparison families. Rewrite each keyword as the question a buyer would type into an assistant, because the phrasing changes which sources get retrieved. "crm for freelancers" and "what's the best CRM for a solo freelancer?" pull different citation sets; keep both when they plausibly diverge.

Keep the set on one topic when you can. Fifteen questions on the topic the business is committing to beat fifteen spread across everything it sells, because the result has to pick a fix. Include the AI-native forms: the long, conversational questions with near-zero Google volume (from `keyword-plan.md`, `voc.md`, call notes, reviews and forums). They often decide who gets recommended.

**If not,** derive from `positioning.md` across four kinds, skewed toward where the money is:
1. **Category:** "best <category> for <buyer>" (3 to 5)
2. **Comparison:** "<brand> vs <competitor>", "<leader> alternatives" (2 to 4)
3. **Problem:** the pain in the buyer's words before they know the category exists (3 to 4)
4. **Brand:** "what is <brand>", "is <brand> worth it", "<brand> alternatives" (2 to 3)

**Run the entity probe first.** Before the set, ask each engine "what is <brand>?" and "what is <domain>?". If the answer describes a different company, a product with a similar name, or something unrelated, that's the first finding: until the engines tie the name to the site, no content fix compounds. The alternatives question shows who the engines think the brand competes with, which is sometimes not who the brand thinks.

Example, a proposal tool for freelancers: "best proposal software for freelance designers", "<competitor> vs <brand>", "how do I stop clients ghosting after I send a quote", "is <brand> worth it for a solo freelancer".


**Competitor set:** 2 or 3 names from `competitors#competitor-profiles`, the true category peers rather than an unrelated giant. If there's no competitors file, ask once which 2 or 3 peers to score against. That's the only question AUDIT asks.

**AI Technical Readiness Check (run once per domain before Phase 2):**
Fetch `/robots.txt`, `/llms.txt`, `/sitemap.xml`, homepage HTML, and `/pricing` HTML:
1. Check `robots.txt` per-bot status for `OAI-SearchBot`, `GPTBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, and `ClaudeBot`.
2. Check `/llms.txt`: present as clean plain text/Markdown (`200 OK` `text/plain` or `text/markdown`), missing (`404`), or broken SPA fallback returning an HTML `<div id="root">` shell (`200 OK` `text/html`—worse than 404).
3. Check initial server-rendered HTML on `/` and `/pricing`: are product definition, tier prices, and `Organization` + `SoftwareApplication` JSON-LD (`sameAs`) present without executing client JS?

### Phase 2. Capture the answers

Ask the user once, before capture: "If you can paste real ChatGPT, Perplexity and Gemini answers for your top 3 to 5 questions, I'll score those as ground truth." Pasted answers override the proxy layers for those questions. Don't block on it.

Dispatch one subagent per question kind, in parallel (Task tool, `general-purpose` when the plugin's research type is unavailable), each returning an evidence pack, not analysis. Per question, three layers, each labeled in the notes file (never as tags in the report):

1. **Google AI Overview.** Search the question (BeatAPI `data:web.search` if keyed, else WebSearch). Record the overview text and every cited URL when it appears. When your tools can't show it, record the top organic results and mark `AIO: not captured, organic proxy`.
2. **Retrieval landscape** (the ChatGPT and Perplexity proxy). Run the conversational phrasing through web search and record which sources dominate. Fetch the top 2 or 3 enough to see whether they name the brand and competitors. Label `RETRIEVAL PROXY`.
3. **Model knowledge.** Answer from your own knowledge and record which brands you'd name unprompted, in what order. Label `MODEL KNOWLEDGE`.

We use BeatAPI Web Search (`data:web.search` / `data:web.research`) for the retrieval layer: it matches on meaning, so a question phrased the way a buyer asks an assistant finds the pages that answer it, not only the pages that share its keywords (free tier, then pay as you go). We use BeatAPI Web Read (`data:web.read`) to fetch the winning pages in full for Phase 4, with their answer blocks, dates and schema (pay-per-call via `BEATAPI_API_KEY` — `$0.002`/page). Without them, WebSearch and WebFetch do both jobs, and a page read as a summary is labelled that way. Either way the retrieval layer stays labelled `RETRIEVAL PROXY` in the notes, and the report's note says once, in plain words, which engines' rows are web-search retrieval rather than their live answers.


Evidence line per question, written to `./campaigns/ai-search/notes-<YYYY-MM-DD>.md` and never pasted into the report:

```
Q: "<exact question>" [kind] [engine or layer] [location if local] [date]
AIO: captured/proxy, cites <urls>, names <brands>
Retrieval: dominated by <domains>; brand named/absent in top pages; competitors <...>
Model knowledge: would name <brands, in order>; describes brand as "<...>" or ABSENT
Wrong facts (local): <field: what the answer said vs the truth> or none
```

### Phase 3. Score

Before scoring a gap, check what the engine thought the question meant. A brand absent from "best <term>" may be absent because the engine read <term> as a different product category. That's a query-sense finding, not a visibility gap. An answer that names no business at all is an empty slot: nobody to displace, and often the cheapest win in the set.

Per question and entity (the brand and each competitor), assign CITED, MENTIONED, ABSENT or NOT OBSERVED. Count a brand as named only when its distinctive product/company name appears (e.g., `"Northpeak AI"` counts, generic category words `"workflow automation"` don't), and match its site across subdomains/TLDs. Also compare every factual statement about our brand against `product-information.md` and live `/pricing` to flag **AI Misrepresentations** (outdated tier prices, deprecated usage caps, wrong compliance/feature claims, or entity confusion with a similarly named product). Share of model is the share of observed answers where the entity is CITED, with MENTIONED counting half. Report it per question kind too. Brands are often cited on brand questions and absent on category/comparison questions—name who is recommended instead wherever the brand is absent.

### Phase 4. Diagnose why the winners win

Load `references/aeo-judgment.md` first. Read every gap through three layers, in order, because a fix at the wrong layer does nothing:

1. **Found.** Can the engines reach and rank the brand's best page for this question? AI crawlers allowed in robots.txt, the content in server-rendered HTML, and where the page ranks organically for the search version of the question (one batch rank check from the right location). On Google's AI surfaces, organic rank sits upstream of most citations, so a page outside the top results rarely gets lifted however well it's formatted.
2. **Worth citing.** Does the page give an answer worth lifting? The checks below.
3. **Cited elsewhere.** Do the answers lean on outside sources the brand isn't in? Classify every cited source by kind: roundup or list, community thread, reference (Wikipedia, government, standards), comparison or review site, product or brand page, local listing or directory, video. Count the kinds per question kind. The dominant kind sets the fix lane: lists and threads mean citation earning, reference sources mean entity work, generic copyable content means original data, and product pages mean the page itself can win. "Absent from the roundups that win this topic" is a finding; "absent" alone isn't.

For layer 2, fetch the 3 to 5 pages that win citations where the brand is ABSENT (schema, answer format and dates are facts from the page source, never guesses) and check, in this order:

- **Answer format:** a self-contained 40 to 80 word answer right under the heading that matches the question.
- **Original data:** a number the author generated rather than collected.
- **Quotes and sources:** a quotable line from a named person and the sources behind its numbers. In the one controlled experiment on generated answers, these lifted visibility; stuffing in keywords didn't.
- **Entity clarity:** products, companies and people named consistently.
- **Freshness:** a visible updated date and current facts.
- **Community presence:** a Reddit or forum thread among the citations (a beatable source).
- **Schema:** record it, but it's the weakest driver (see the judgment file).

One diagnosis line per gap question: what the winner has that the brand's best candidate page lacks. No candidate page at all is a `/seo-content` or `/comparison-pages` job, not a retrofit. Say so. Don't claim why a competitor wins unless you read its page; until then the reason is a hypothesis, labeled that way.

### Audit output

Write `./campaigns/ai-search/audit-<YYYY-MM-DD>.md`, about 1,200 to 2,500 words. The captures behind it go to `./campaigns/ai-search/notes-<YYYY-MM-DD>.md`: the evidence lines, the three layers per question and the monitor baseline, saved and never pasted.

```markdown
## AI SEARCH AUDIT: <brand>
<date> · <what it is for, e.g. "how AI assistants answer buyer questions in <category>">

### The read
**What I found:** <one finding over the observed denominator, naming who is recommended instead>
**Why it matters:** <the buyer consequence, in the buyer's words>
**Why now:** <the observed urgency, or "This does not look urgent yet.">
**What I recommend:** <one move, and the Retest Contract check that proves it worked>

### AI Technical Readiness
| Surface | Status | Finding & Fix |
| robots.txt AI crawlers | ... | ... |
| /llms.txt | ... | ... |
| SSR HTML & JSON-LD entity graph | ... | ... |

### Share of model (over observed answers)
| Entity | Overall | Category | Comparison | Problem | Brand |

### Per-question scoreboard
| Question | Engine | <brand> | <comp A> | <comp B> | Who wins and why (one line) |

### AI Misrepresentations & Stale Facts Found
| Engine / Cited Source | Question | Field | Answer Said | Verified Truth | Source Causing Drift & Fix |

### Findings (typed, costliest first)
1. [<type>] "<question>": winner <page>, they have <driver>, the brand lacks <...>, fix <retrofit / comparison page / new content / third-party roundup>.

### Where the answers come from
One line per question kind that changes the fix: what the answers lean on (roundups, Reddit/HN threads, G2/AlternativeTo, reference sites, vendor pages) and what that means for the lane.

### Fix plan & Retest Contract (14d / 30d / 60d)
1 to 5 items, in leverage order: action, the gap questions or misrepresentations it addresses, the skill or repo patch that ships it, and the exact Retest check + date window (`MONITOR` mode + `/performance-review` AI-referrer check).

### Sources and assumptions
10 lines at most: what was captured, when, on which engines, and how many of the attempted answers were observed; which rows are web-search retrieval rather than live answers; what to confirm. The gap-aware receipt is at most 3 of those lines: what was checked, what could not be (a named diagnosis such as "live Gemini answers were not pasted, scored via retrieval proxy", never a vague caveat), and one offer to fill it. Last line: citations churn month to month, so this is a snapshot; trends across 3 or more monthly runs are signal (figures in `references/aeo-facts.md`).
```

Rows from a retrieval proxy are the default and need no tag. Mark only the exceptions, such as "pasted by the user". The scoreboard's questions are the monitor baseline: MONITOR repeats them verbatim, and the notes file holds the engines, per-question state per entity and capture date for it.

**Writing the read.** Lead with who wins instead, in the buyer's words and backed by the captures: `"When RevOps buyers ask ChatGPT to compare workflow tools without step multipliers, it recommends Make and n8n and omits Northpeak AI in 0 of 6 observed answers."` Never lead with a score. Call it urgent only when at least two observed money questions show the same gap, or an AI misrepresentation quotes wrong pricing/capabilities to buyers; otherwise write `"This does not look urgent yet."` and recommend the smallest useful next check. Load `references/audit-examples.md` for a strong and a weak read of the same audit.

Append one line to `./brand/assets.md`. In chat: the read, the share-of-model table, the top 3 findings (and any wrong facts), the Sources and assumptions note, **Files saved**, **What's next**. No capture lines, tool names or layer labels.

## Mode 2: OPTIMIZE

Run the audit's fix plan in leverage order. Load `references/aeo-judgment.md` before recommending anything. If no audit exists, run Phases 1 to 3 compressed (about 10 questions, no competitor diagnosis) first.

Fix before you build: improving two pages that already rank is often the whole month's recommendation, and it's a real deliverable. When the findings cluster on one topic, the fixes below are one play, not separate tasks: citation earning aimed at the sources the answers use, the page or pages, and the structural work, sequenced by leverage (/keyword-research's `references/topic-plays.md` has the composition rules).

### Fix 1. A citable asset (highest leverage per piece)

Original first-party data is the strongest citation driver: every AI answer needs a number, and almost nobody owns one. Propose 2 or 3 assets the business could publish from data it already has (anonymized usage telemetry, a customer benchmark, a unit-cost index, a latency study). Each must pass: an **answerable stat** reducible to one sentence an AI can lift; **query-adjacent**, answering or sitting beside a money question; **repeatable** each quarter/year, so freshness compounds. Output a one-page brief per asset. The page itself goes to `/seo-content` or `/comparison-pages`.

### Fix 2. Answer-block retrofits (existing pages only)

New content is /seo-content's job. From the findings typed "page not liftable", take the questions where the brand has a candidate page that ranks but isn't citable. Per page: a self-contained 40 to 80 word answer directly under the heading that matches the question. The first sentence answers. Entities are named in full (no "it", no "our tool"). One concrete number with its date if there is one, and its source named. Where a real person at the business can say it, one quotable line attributed by name. No warm-up. If the heading doesn't match the question's phrasing, fix the heading too. Deliver as a per-page diff (heading before and after, the block, where it goes) in `./campaigns/ai-search/retrofits-<date>.md`.

### Fix 3. Entity and schema consistency

Ambiguity disqualifies; schema itself barely moves citations. Fetch the homepage and 2 or 3 key pages, then fix: Organization (or LocalBusiness) JSON-LD with legal name, URL, logo and `sameAs` to every official profile; Person markup for named authors; one spelling of the brand name everywhere; and dead schema removed (no HowTo, FAQ markup only where the questions are visible, with its limited value stated honestly, no Article `keywords`).

### Fix 4. llms.txt

Honest framing, verbatim in the deliverable: *"llms.txt is an emerging convention. Some AI crawlers read it, none are confirmed to reward it, and Google says it doesn't need it. Cost is near zero and payoff is uncertain. Worth shipping at this price, not worth re-architecting anything for."* Build it from the real site structure (`web_map` (BeatAPI MCP / `data:web.map`) if available, else `/sitemap.xml`): an H1 with the site name, a one-paragraph summary, then sections listing 10 to 30 key pages as `- [Title](url): one line`. Deliver the file and "place at `<domain>/llms.txt`".

### Fix 5. Crawler access and IndexNow

ChatGPT retrieves from OpenAI's own index, so the prerequisites are OAI-SearchBot and GPTBot allowed in robots.txt and the core content in server-rendered HTML. Check both. IndexNow reaches Bing and Copilot and is near free: host a key file at `<domain>/<key>.txt` and ping on every publish or update (`https://api.indexnow.org/indexnow?url=<page-url>&key=<key>`). Google ignores IndexNow. Prefer a CMS plugin where one exists.

### Fix 6. Community presence (judgment, not tactics)

Reddit and forums carry a real share of citations, and the temptation is astroturfing. Take part only where the brand has genuine expert standing, and never fake grassroots. Standing means someone at the business can answer the thread's actual question from real expertise, with the affiliation disclosed when the brand comes up. Never fake accounts, seeded questions, vote manipulation or undisclosed staff recommending the product. It risks bans, public exposure and endorsement-rule trouble, and the cited thread outlives the campaign. If no one has genuine standing, skip this fix and say so.

### Fix 7. Fixing AI Misrepresentations & Third-Party Sources + Local Repo PR Handoff

- **Correct stale facts at the root:** trace each misrepresentation to the exact URL the engine cited (an outdated `/docs/pricing` page on your own domain, a stale G2/AlternativeTo/Crunchbase profile, or an old changelog). Update your own pages + `/llms.txt` + `SoftwareApplication` `Offer` JSON-LD first, and list the exact third-party directory fields the team should update.
- **Third-party roundups & directories:** when category prompts cite independent comparison lists (`G2`, `AlternativeTo`, `SaaSHub`, niche engineering blogs), build a transparent placement checklist naming the exact cited URLs, qualification criteria, and verified product proof—flagging any pay-to-play list honestly and never fabricating reviews or astroturfing Reddit.
- **Local Repo Branch / Patch Handoff:** when run inside a website repository, offer to stage `public/llms.txt`, `public/robots.txt`, JSON-LD entity markup, and answer-block retrofits on a **local git branch** (`fix/beatcmo-aeo-<date>`) or save Unified Diff patches under `./campaigns/ai-search/patches/` — **never push to `main` or merge automatically; human reviews diff and merges**.

### Optimize output

Write `./campaigns/ai-search/optimize-<YYYY-MM-DD>.md` with each fix's deliverable (asset briefs, retrofit diffs, schema blocks, llms.txt, crawler and IndexNow setup, community judgment, local fixes), about 1,200 to 2,500 words, finished pieces first. Append to `./brand/assets.md`. In chat: what shipped, what was skipped and why, a short Sources and assumptions note (gap-aware receipt at most 3 lines), **Files saved**, **What's next**.

## Mode 3: MONITOR (non-interactive)

Zero questions, ever.

1. **Baseline:** read the newest `./campaigns/ai-search/notes-*.md` and its `Monitor baseline` section (the verbatim question list, engines, location, per-question state per entity, capture date). If no notes file exists, use the scoreboard of the newest `audit-*.md` or `monitor-*.md`. If neither exists, write a one-paragraph report saying AUDIT must run first, then stop. Never invent a question set here.
2. **Re-capture** with the same fan-out, the same questions verbatim, the same engines, and the same market/language parameters. A changed market parameter breaks the comparison; note it instead of diffing.
3. **Diff** per question and entity: GAINED (absent or mentioned to cited), LOST (cited to absent or mentioned), HELD, NO CHANGE (absent both runs), INDETERMINATE (either side not observed; a failed re-check is never LOST), NEWLY OBSERVED (not observed last run, present now, which is not a gain), **new entrants** (domains or products now winning that weren't before), and **AI misrepresentations** fixed, still wrong, or newly introduced. Before calling anything an improvement, look for one untouched repeat (the same question re-asked with nothing changed) to see how much moves on its own. Monitoring detects change; it doesn't prove a fix caused it, so say "after the fix shipped", never "because of the fix".
4. **Report** to `./campaigns/ai-search/monitor-<YYYY-MM-DD>.md`, in this order: **last decision** (what the previous run recommended and what happened to it: shipped, declined, still open), **one decision now** or the words "Nothing needs your decision this month.", **what changed** (only what changed: gains, losses, new entrants, wrong facts fixed or new), the held count against the base churn rate in `references/aeo-facts.md`, and proposed learnings. A quiet month is a complete report, but only when the re-capture actually succeeded; a run with failed captures says which ones in the report's note and never calls itself quiet. Losing 1 or 2 citations in a month is weather. Flag a pattern only when the same question is lost two runs in a row, or losses cluster in one question kind. Track each fix from the audit on one line: planned, shipped, watching, then won or missed, read at 2, 4 and 8 weeks after it shipped. `references/audit-examples.md` has a strong and a weak update.
   The question set improves by proposal, never by silent edit, and only after two complete runs: a business newly named in two runs earns a proposed comparison question; three runs with no movement earn a proposed slower cadence. The user approves; then the new set becomes a new baseline, labelled as such, because an edited question set compared with the old one is a new baseline pretending to be a trend.
5. **Memory:** write this run's `./campaigns/ai-search/notes-<YYYY-MM-DD>.md` with its `Monitor baseline` section (a new baseline only after an approved question change) and append one line to `./brand/assets.md`. Draft learnings entries only for movements with a traceable cause, for example `- [YYYY-MM-DD] [ai-search] answer-block retrofit on /pricing-guide, CITED on "how much does <category> cost" within 3 weeks (n=1, source: monitor diff)`, under `### Proposed learnings` in the report file (not in chat), and route them to /performance-review, which owns `learnings.md`. Append directly only if the user explicitly says to.

## Output

All modes follow the four-section output contract: header (`## AI SEARCH AUDIT: <brand>`, `## AI SEARCH FIXES: <brand>` or `## AI SEARCH MONITOR: <brand>`, then one line of date and purpose, with no data tag), content ending in one short Sources and assumptions note, **Files saved**, **What's next**. Capture lines, layer labels and tool names stay in the notes file.

| Mode | Writes |
|---|---|
| AUDIT | `./campaigns/ai-search/audit-<date>.md`, `notes-<date>.md`, an `assets.md` line |
| OPTIMIZE | `./campaigns/ai-search/optimize-<date>.md` (plus retrofit and llms.txt files), an `assets.md` line |
| MONITOR | `./campaigns/ai-search/monitor-<date>.md` (with proposed learnings), `notes-<date>.md`, an `assets.md` line |

**The offer line.** In chat, after the What's next list, add one optional line matched to `role` in `./brand/preferences.md` (`role: owner | agency | builder`):

- builder, or no role recorded: nothing.

It appears at most once per run, never inside a saved file, never when the user asked for no extras, and not for someone who is clearly already a client of the author's team.

## When the user edits your work

Apply the edit, then make it stick: save a gold case to `./brand/gold/<this skill>/` and
one to three yes/no checks to `./brand/checks.md`, and confirm in one line. Before handing
over any work, answer the checks the context block loaded, silently, and fix every no.
How: `${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`.

## What's next

- Schedule MONITOR monthly (a scheduled routine or a calendar reminder). Citations churn, so the audit decays in weeks (~5 min).
- `/seo-content` for every gap question with no candidate page (~30 min per piece).
- `/competitive-intel` if one competitor dominates the citation table (~20 min).
- `/keyword-research` if the question set came from positioning alone (~20 min).
