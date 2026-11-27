# Worked example: from a keyword brief to a saved article

This is an illustrative workflow, not a completed research run. Bracketed values are placeholders. Do not publish them, and do not say the piece rests on live research unless Phase 1 and Phase 1.5 actually gathered live evidence. Phases 1 and 1.5 below show working notes (they go in the notes file). Only the last section shows what the client sees.

## Starting context

```text
Target keyword: "[target keyword]"
Search intent: [informational / commercial / other]
Content type: [guide / comparison / how-to / other]
Audience: [specific reader]
Unique angle: [real experience, original research, or a specific point of view]
Real experience available: [what the user can substantiate]
```

Sample context, for the sample SaaS Northpeak AI (`https://northpeak.example`, illustrative, not a real research run):

```text
Target keyword: "workflow automation pricing 2026"
Search intent: commercial, pricing model evaluation
Content type: pricing breakdown guide
Audience: a RevOps or engineering lead comparing per-seat vs per-execution automation tools
Unique angle: real monthly bill distributions across 15-person ops teams, showing how polling loops and failed retries change total cost
Real experience available: anonymized workspace usage bands supplied by the founder (never invented)
```

## Phase 1: SERP Reality

Run the target keyword and its useful variations. Fan out one evidence pack for each selected result. The sample below is a working note, not client text, and shows the shape of the evidence, not actual findings.

```text
SERP REALITY: "[target keyword]"

[URL]
- H2/H3 map: [captured headings]
- Schema: [types found]
- Dates shown: [publish / update dates shown]
- Answer blocks: [what the page answers directly]
- Evidence it uses: [attributed facts or examples]
- Gap: [what the page misses, gets wrong, or cannot say]

Classic SERP gap: [evidence-backed gap the article can address]
```

If live scraping is unavailable, say so plainly. A fallback is described in the Sources and assumptions note as resting on general knowledge, to verify before publishing, and is never presented as live research.

## Phase 1.5: AI Surface Analysis

Capture the answer surface and citations for the target query, then compare useful conversational phrasings. Keep the classic SERP gap and AI citation gap separate.

```text
AI SURFACE: "[target keyword]"
AIO present: [yes / no]
Cited: [domain → claim supported → why it appears useful]
Variant phrasings cited: [differences observed]
Citation gap: [what no cited source supplies yet, grounded in the evidence]
```

## Phase 2: Brief and structure

Turn the evidence into a brief (working notes, saved with the notes file). Every promise in the outline needs a source, a user-provided fact, or a clearly marked question to resolve.

```text
Working title: [direct answer plus distinct angle]
Primary keyword: [target keyword]
Secondary concepts: [terms that belong naturally]
Reader: [specific audience]
Unique edge: [real experience or original evidence]
Questions to answer: [captured questions]
Classic SERP gap to address: [gap]
AI citation gap to address: [gap]
Internal links: [real URLs from a sitemap or local site materials]
CTA: [one appropriate next step]
```

Sample coverage map for the sample pricing guide (illustrative, not a real research run):

```text
Angle: the cited answers quote sticker prices ($20/mo starter tiers) without modeling multi-step execution multipliers. Northpeak AI can publish how 5-step webhook workflows actually bill across per-task vs per-workflow pricing models.
Where the answer comes from today: two generic SaaS directories and one 2024 roundup. A side-by-side execution math table wins the citation lift.

Questions, grouped by the job they do
  Budgeting ("what will our real monthly bill be?")
    "workflow automation pricing per task vs per execution"    Search Console  table       GAP: cited pages list base tier prices only, omitting step multipliers
    "zapier vs make vs n8n total cost at 100k runs"            People Also Ask comparison  covered partially, outdated 2024 tier caps
  Avoiding bill shock
    "do failed webhook retries count toward automation quota"  AI-native       direct      GAP: brand absent from 3 of 3 observed answers
  Self-hosting vs cloud
    "when is self-hosting workflow automation cheaper"         derived         direct      not checked; engineering maintenance hours need founder input

Depth benchmark: the two cited comparison guides carry 7 and 9 standalone answers and one tier table each, around 1,600 words. Match the standalone answers and add the worked 50k/250k execution bill table.

Claim contract
  May say: "Northpeak AI bills per completed workflow run rather than per internal step, and failed retries are excluded from quota."
  Must not say: "Cheapest workflow platform on the market"; any SLA uptime credit not published in `/security` or terms.
  Needs checking first: anonymized median monthly bill across Pro teams (needs founder export), current competitor free-tier task caps (verify live on competitor `/pricing` pages before publishing).
Open items: anonymized usage export; one customer migration bill-comparison quote, with permission.
```

Example outline:

```text
H1: [clear answer-oriented title]
Opening: [direct answer in the first paragraph]
H2: [first reader question]
  Answer block: [self-contained answer]
  Evidence: [user-supplied fact or attributed source]
H2: [second reader question]
  Answer block: [self-contained answer]
  Evidence: [user-supplied fact or attributed source]
H2: [the unique angle only this brand can support]
FAQ: [remaining relevant questions]
CTA: [next step]
```

## Phase 3: Draft

Draft from the brief and the loaded voice profile. The opening answers the query before expanding it:

> [Target keyword] means [plain-language answer]. For [specific reader], it matters because [user-supported consequence]. This article explains [what the reader will be able to decide or do].

Under each major heading, write an answer-first block that can stand alone. Add examples, experience, and numbers only when the user supplied them or a source supports them. Use a placeholder rather than manufacturing proof:

```text
[Real example or attributed fact needed here before publication.]
```

## Phase 4: Humanize

Load `references/humanize.md`, then make the draft sound like the actual author: remove generic phrasing, vary the rhythm, and add only real experience. Keep answer blocks direct; let the surrounding prose carry the voice.

## Phase 5: Optimize

Check the two tracks silently before saving (an internal pass, never shown to the client):

```text
Classic on-page
- [Primary keyword appears naturally in the required places]
- [Headings match intent and the captured questions]
- [Internal and external links are real]

Citation engineering
- [Each major section has a self-contained answer block]
- [Every original fact is user-supplied or attributed]
- [Names are consistent and unambiguous]
- [Freshness claims are verified]
```

## Phase 6: Schema

Add only the schema the finished article supports:

```yaml
schema:
  Article: [headline, description, dates, main page]
  Person: [real author name and profiles]
  Organization: [real publisher name, URL, and logo]
  FAQPage: [only when the article has a real FAQ]
```

## Save paths and what the client sees

On a real run, save the finished draft and the working notes to:

```text
./campaigns/content/{keyword-slug}.md
./campaigns/content/{keyword-slug}.notes.md   # Phase 1 and 1.5 evidence packs
./brand/assets.md                              # append the saved asset entry
```

The chat output is the passing work, one short note and the next steps. No data tag, gate score, tool names or evidence packs (sample, illustrative):

```markdown
## SEO ARTICLE: Workflow Automation Pricing in 2026: Per-Step vs Per-Run Costs
Nov 16, 2026 · for the Northpeak AI pricing content cluster (sample SaaS)

**The piece:** a commercial pricing breakdown comparing per-step vs per-execution billing at 10k, 50k, and 250k monthly runs. Ranking pages currently quote starter-tier sticker prices without step multipliers, so worked multi-step execution math is the citation edge.

**Before you publish:**
- Confirm the anonymized Pro workspace bill range against your last 90 days of billing data (holds a placeholder until confirmed).
- Add one approved customer migration quote showing before/after monthly execution spend.
- Ping IndexNow on publish and verify `OAI-SearchBot`, `GPTBot`, and `PerplexityBot` are allowed in `robots.txt`.

**Sources and assumptions:**
- Built from 6 ranking pages read in full and AI answers across 3 buyer-intent phrasings, Nov 16.
- Internal cohort billing figures are placeholders until your billing export is supplied; competitor tier prices reflect live `/pricing` pages checked Nov 16.
- Not checked: enterprise custom-contract discounts (unlisted publicly).

**Files saved:**
- ./campaigns/content/workflow-automation-pricing-2026.md (new)
- ./campaigns/content/workflow-automation-pricing-2026.notes.md (new)
- ./brand/assets.md (1 entry appended)

**What's next:**
- /comparison-pages: build dedicated `/vs/` tables for the top two competitors evaluated (~20 min)
- /content-atomizer: turn the execution-math table into LinkedIn carousel + X artifact posts (~10 min)
- /ai-search: re-test buyer pricing prompts 14-30 days post-publish (~20 min)
```

This example creates no actual article or research result.
