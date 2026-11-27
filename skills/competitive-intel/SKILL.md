---
name: competitive-intel
description: Tear down 3-6 competitors with parallel research agents (homepage messaging, pricing, ads they pay to run, lead magnets and free tools, recent launches, AI-citation presence) and synthesize the exploitable gaps into ./brand/competitors.md. Use when you need to know what SaaS, AI, digital-product, or e-commerce competitors actually say and sell before positioning, pricing, or writing copy; also runs a non-interactive diff mode for scheduled competitor watching and an ad-recon mode for paid-ads counter-positioning.
when_to_use: competitor analysis, tear down my competitors, who am I up against, what are competitors charging, competitor watch, what changed with competitors, spy on competitor ads, ad recon, competitive landscape, why is competitor X winning, competitor teardown, rival SaaS pricing teardown, competitor changelog watch, what do my competitors' customers complain about
argument-hint: "[competitor names/URLs or a category] | watch | ads <category>"
metadata:
  beatapi:
    version: 1.0.0
    layer: foundation
    reads: [positioning#market-assessment, competitors, competitor-analysis, brand-manifest]
    writes: [competitors, competitor-analysis, assets, brand-manifest]
    optional-keys: [BEATAPI_API_KEY]
    enhances_with:
      - toolset: web-scrape
        gains: "reads JavaScript-rendered competitor pricing and changelog pages in full via BeatAPI Web Read"
      - toolset: web-search
        gains: "discovers emerging peers, comparison roundups, and category alternatives via BeatAPI Web Search"
      - toolset: social-data
        gains: "adds documented creator, social, and ad-library recon to public-page teardowns"
---

# Competitive Intel

Competitor pages tell you what they claim; their ads tell you what they'll pay to claim; their pricing tells you who they're built for; their reviews tell you where they break. This skill collects all four in parallel, with verbatim evidence, and turns them into the three gaps you can actually exploit. Done means: a competitors.md another skill can act on without re-researching, where every claim traces to a quote or URL. The method is a floor, not a ceiling. When the category in front of you argues for a better path, take it and say why.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for competitive-intel`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code use the folder this
file was read from, e.g. `.agents/skills/competitive-intel`. If the script or python3 is
unavailable, read the brand folder directly: `./brands/<slug>/` when `./brands/active`
names one, else `./brand/`; then `MARKETING.md`, `preferences.md` and the files in
`reads:`. If none exist, proceed standalone and ask only for the category or
competitor names.)

## Modes

| Trigger | Mode |
|---|---|
| Default: names, URLs, a category, or nothing | **TEARDOWN** |
| "watch", "diff", "what changed", or any non-interactive/scheduled invocation | **WATCH** |
| "ads", "ad recon", "what ads are they running" | **AD RECON** |

WATCH and AD RECON are below the teardown sections. WATCH asks zero questions. It is what the weekly competitor-watch routine calls.

---

## Mode 1: TEARDOWN (default)

### Phase 1: Build the roster

Target 3-6 competitors. Resolve in this order:

1. **User named them** → use those, but sanity-check each is a real alternative for the brand's buyer, not just a famous name in the space.
2. **competitors.md exists** → confirm the roster in one question ("Re-tear these five, or change the list?"). This is the only question the mode asks.
3. **Neither** → discover from the `Category:` line in `positioning#market-assessment`: search `"best <category> tools"`, `"<category> alternatives"`, and the G2/Capterra/GitHub category listings. Pick by ICP overlap, not company size.

We use BeatAPI Web Search (`data:web.search` / `data:web.research`) for the discovery searches: it finds the pages a keyword search misses, such as a smaller peer or an up-and-comer (free tier, then pay as you go). Without it, the same searches in WebSearch work.

Roster judgment: one aspirational leader (sets the category's vocabulary), two or three true peers (fight for the same buyer this quarter), one up-and-comer (shows where the category is moving). A roster of five peers tells you nothing about trajectory; a roster of five giants tells you nothing actionable. More than six competitors dilutes the synthesis. Depth beats coverage.

### Phase 2: Parallel evidence collection

**Check the web first.** Phase 1's discovery search counts; otherwise run one WebSearch yourself before dispatching. If it is denied or errors, the subagents will be blocked too: don't dispatch. Write `competitors.md` from model knowledge instead (roster and known positioning, every price and count `UNVERIFIED`), labeled `Data: MODEL KNOWLEDGE (not checked live)` in the file, and say in one line in chat that allowing WebSearch and WebFetch (`/permissions`) and re-running makes it live.

Dispatch **one subagent per competitor, all in parallel** (Task tool, `general-purpose`). Budget per subagent: ≤ 40 fetches, ≤ 8 minutes, no sub-agents. Six surfaces is ~6-12 fetches, not a crawl. Each subagent gets the brief below plus the competitor's name and domain, and returns the evidence pack: facts, verbatim quotes, URLs. **No analysis in the packs**; synthesis happens centrally so claims can be compared across competitors. The packs are working data: save them to `./campaigns/competitive-intel/<date>-evidence.md` and never paste them into chat.

Scraping rules for every subagent:
- We use BeatAPI Web Read (`data:web.read`) for the page reads (`web_read`, `web_search` (BeatAPI MCP / `data:web.read`, `data:web.search`)): full-page reads, including the JavaScript-rendered pricing pages that a plain fetch returns as a shell (pay-per-call via `BEATAPI_API_KEY` — `$0.002`/page). Without it, use WebFetch + WebSearch, and if a fetch returns a shell, pull the page from a search cache and say so.
- Enhanced (`BEATAPI_API_KEY` set): for creator, social, and ad-library recon,
  use BeatAPI Social Data capabilities discovered via `POST https://api.beatapi.io/v1/capabilities/search` + `inspect` + `run` (pay per call);
  baseline: use WebFetch/WebSearch on public pages and report any gaps.
- Quotes are **verbatim**: exact headline text, exact price strings ("$49/mo billed annually"), exact CTA labels. Paraphrase destroys the synthesis (you can't cluster claims you've already rewritten).
- A number you can't confirm is marked `UNVERIFIED`, never estimated. An unreachable surface is reported as `NOT FOUND (checked: <urls>)`. Absence of ads or a changelog is itself a finding.

**Subagent brief: six surfaces per competitor** (the default set; drop or add a surface when the category argues for it, saying which and why):

1. **Homepage messaging.** H1 headline, subhead, primary CTA, verbatim. Above-the-fold proof elements (logos, counts, testimonials, review badges). Who the page addresses (role/segment named or implied). Secondary nav items that reveal strategy (e.g., "Enterprise", "vs. <competitor>" pages).
2. **Pricing + packaging.** Every tier: name, price, billing toggle, the 2-3 features that gate it. Free tier or trial, and trial length. "Contact sales" present and at what point. Annual-only pricing, seat minimums, usage meters. If pricing is hidden, say so. Hidden pricing is data.
3. **Lead magnets / conversion offers.** What they trade for an email: guides, templates, free tools/calculators, webinars, newsletters, demos. Note gating depth (email-only vs full form) and where the offers sit (nav, blog footers, exit intent).
4. **Paid ads.** Meta Ad Library (`facebook.com/ads/library`: search the advertiser, filter to their selling countries) and Google Ads Transparency Center (`adstransparency.google.com`). If those pages won't render in your tools, search for the advertiser's ad-library page and pull cached copies. Report: running ads at all (yes/no per platform), approximate active count, formats (static/video/carousel), hooks **verbatim from 3-5 ads**, the offers/destinations ads point to, and any ads that have run for months (longevity = the ad works).
5. **Recent launches.** Changelog, /whats-new, blog, release notes, last 90 days. Latest ship date, cadence, and what the launches cluster around. A changelog that died eight months ago is a finding.
6. **AI-citation presence.** Run 3-4 buyer-style queries ("best `<category>` tools", "`<category>` for `<ICP>`", "`<leader>` alternatives") through web search and note which roundups/comparison pages cite this competitor; separately note whether the model's own knowledge surfaces them for those queries (label that part MODEL KNOWLEDGE). Cited everywhere vs invisible is a positioning fact.

**Evidence pack format (returned by each subagent):**

```markdown
## <Competitor>: evidence pack (<date>)
**Homepage:** H1: "..." / Sub: "..." / CTA: "..." / Proof: ... / Talks to: ... [url]
**Pricing:** <tier>: <price>, gates: ... | Free/trial: ... | Contact-sales: ... [url]
**Lead magnets:** ... [urls]
**Ads:** Meta: <yes/no, ~count, formats>, hooks: "..." / "..." | Google: ... [library urls]
**Launches (90d):** <date>: ... | cadence: ... [url]
**AI citations:** cited in <n>/<m> roundups checked: <which> | model-knowledge: <present/absent>
**Flags:** UNVERIFIED/NOT FOUND items
```

### Phase 3: Synthesis

**Load `references/teardown-judgment.md` before synthesizing.** It carries the read-between-the-lines layer: what packaging reveals about ICP and margin anxiety, why paid claims outrank homepage claims, struggling-vs-scaling signals, and how to weight review complaints.

Build four artifacts from the packs:

1. **Positioning map.** Cluster every homepage claim and ad hook across competitors into: **saturated** (3+ competitors say it: dead territory), **contested** (2 say it: fight or flank), **white space** (no one says it: verify it's unclaimed because it's hard, not because it's worthless). This triage is the exact input `/positioning-angles` consumes. Write it so that skill can act on it without re-reading the packs.
2. **Pricing-power read.** Lay the tiers side by side: where the category's price floor and ceiling sit, who's anchoring high, who's discounting (a struggling signal), where the brand's offer fits or breaks the pattern.
3. **Weakness audit, per competitor.** Concrete and evidenced only: generic claims with no proof, stale changelog, no ads (or ads pointing at a weak offer), pricing that mismatches their stated ICP, complaint patterns. Each weakness names its evidence line.
4. **The 3 most exploitable gaps.** Not ten observations: the three a small team can act on this quarter, each with: the evidence, why competitors can't easily close it, and the move in plain words. The What's next list names the skill that runs each move.

What a good gap looks like vs a mediocre one (illustrative category: project-management tools):

> **Mediocre:** "Competitors have weak content marketing." (No evidence, no mechanism, nothing to do Monday.)
>
> **Good:** "All four competitors gate every lead magnet behind a 6-field form, and three of the four have G2 complaint clusters about 'sales calls after downloading a template' (12 reviews across them, past year). An ungated template library is a wedge none of them can copy without breaking their SDR pipeline. The move: an ungated template library, promoted with the unbought 'no sales call' ad angle."

The difference: a quote-traceable evidence chain, a reason the gap is *structural* for them, and a named next move.

**Quality gate before writing (silent):** walk the synthesis claim by claim: every assertion must trace to a quote or URL in an evidence pack. Anything resting on model knowledge gets labeled or cut. Cut or fix what fails; show only what passes. If `learnings.md` holds a relevant prior (e.g., a past angle that beat a saturated claim) and it changed a gap recommendation, say so in one line of the note. The data quality goes in the Sources and assumptions note in plain words ("Based on 5 competitors, 31 pages read live on Nov 13"); the `Data: LIVE` line stays in competitors.md only.

### Teardown output

Write `./brand/competitors.md`:

```markdown
## Last updated
<date> by /competitive-intel. Data: LIVE (<n> competitors, <m> sources)

## Category
<category as researched>

## Positioning map
Saturated: "<claim>" (<who>) ... | Contested: ... | White space: ...

## Pricing landscape
Floor $X, ceiling $Y. <pattern read>. Table: competitor × entry/mid/top tier.

## Competitor profiles
### <Name> (<domain>)
Position: <their claim, verbatim H1> | Pricing: <tiers one-line> | Ads: <status + dominant hook>
Lead magnets: ... | Momentum: <launch cadence read> | AI citations: <read>
Weak where: <evidenced weaknesses>
[Link to the evidence pack in ./campaigns/competitive-intel/<date>-evidence.md]

## The 3 exploitable gaps
1. <gap> | evidence: ... | why they can't close it: ... | the move: ...
...

## Watch baseline
Per-competitor: pricing snapshot, H1, active-ads status, last launch date. (WATCH mode diffs against this.)
```

If competitors.md existed, version it to `./brand/.history/competitors.<date>.md` first and show a 3-line summary of what changed, with no y/n interrogation. Update `brand.yaml` (file entry + timestamp). Then the chat summary per the output contract: deliverable header, the positioning map + 3 gaps (not the full packs, and not the profiles again), the Sources and assumptions note, **Files saved**, **What's next**.

---

## Mode 2: WATCH (diff), non-interactive safe

Budget: re-check the recorded roster only: one agent per competitor, ≤ 12 fetches each, no discovery of new competitors (that is TEARDOWN's job), no sub-agents; the whole watch finishes in ≤ 10 minutes per client.

Called by the weekly competitor-watch routine. **Zero questions, ever.** Every decision below has a default.

1. **Baseline:** read `./brand/competitors.md` → the `Watch baseline` section. If the file is missing, run a TEARDOWN non-interactively (discover roster from the `Category:` line in `positioning#market-assessment`; if no category is recoverable from brand memory either, write a one-paragraph report stating the baseline is missing and how to create it, and stop).
2. **Re-collect:** same parallel fan-out as Phase 2, but each subagent also receives its competitor's baseline snapshot and returns **deltas only**: changed/new/removed per surface, plus `confirmed unchanged` lines. Diff what matters: price or tier changes, new H1/subhead/CTA, ads started or stopped, new hooks in rotation, new lead magnets, launches since the baseline date, AI-citation appearances/disappearances.
3. **Report:** write `./campaigns/competitor-watch/<YYYY-MM-DD>.md`:

```markdown
## Competitor watch: <date>
Checked <n> competitors against the baseline from <baseline date>.

### Changes
- **<Competitor>**, <surface>: <was> → <now> (<evidence url>). *Why it matters: <one line>*
...

### No movement
<Competitors with zero deltas, one line>

### Recommended reactions
<0-3 items, only if a change genuinely warrants one, e.g., "X dropped entry price 30%:
re-check the value framing">
```

"No changes detected across all N competitors" is a valid, complete, short report. Never pad it.

4. **Update memory:** refresh the changed fields and the `Watch baseline` section in competitors.md in place (version the old file to `.history/` first), bump brand.yaml, append one line to `./brand/assets.md` for the report.

---

## Mode 3: AD RECON

Deep-dive the paid layer only: what a category **pays** to say is its revealed conviction: hooks survive in rotation because they convert, and money spent saying something is the strongest signal it works (or that everyone is copying it). Output is a counter-positioning brief for `/paid-ads` and `/positioning-angles`.

1. **Roster:** can run wider than a teardown: 5-8 advertisers in the category, including adjacent players who buy the same audience. Discover via Meta Ad Library category/keyword search plus the teardown roster if competitors.md exists.
2. **Collection:** parallel subagents, ads surfaces only (surface 4 brief, expanded): per advertiser: active-ad count per platform, longevity standouts (ads live 90+ days are proven), formats split (static/video/carousel), offers and landing destinations, and **every distinct hook verbatim**, classified into the shared ad-matrix taxonomy: **direct / question / proof / contrarian** (`start-here/references/schemas/ad-matrix.schema.json`; keep the labels exact so /paid-ads can map cells).
3. **Synthesis** (load `references/teardown-judgment.md` first; the paid-vs-organic and longevity sections apply directly):
   - **What the category pays to say:** hook clusters by taxonomy and theme, with spend-conviction signals (count × longevity).
   - **Over-bought territory:** hooks every advertiser runs: entering here means paying a premium to be ignored.
   - **Unbought territory:** angles present in organic/reviews but absent from anyone's paid rotation. These are the counter-positioning candidates.
   - **Format and offer norms:** what creative formats and offers (trial/demo/lead magnet/direct purchase) dominate, and where the deviation opportunity is.
4. **Output:** write `./campaigns/ad-recon/<YYYY-MM-DD>-<category>.md` with the brief above, evidence-linked; run the quality gate silently as in Phase 3 and put the data quality in the closing Sources and assumptions note. If competitors.md exists, refresh each profile's ads line and bump brand.yaml; append the report to assets.md.

---

## Output

All modes follow the four-section contract (`start-here/references/output-format.md`): deliverable header with date and what the work is for, the synthesis content (never raw packs in chat), one **Sources and assumptions** note (plain words: what was read and when, anything marked unverified or not found, what to confirm; 10 lines at most), **Files saved** with exact paths and (new)/(updated) markers, **What's next**. Length: a teardown or ad recon report runs about 1,200 to 2,500 words; a watch report is as long as its changes.

| Mode | Writes |
|---|---|
| TEARDOWN | `./brand/competitors.md` (+ `competitor-analysis.md` sync & `.history` version), `./campaigns/competitive-intel/<date>-evidence.md`, `brand.yaml` |
| WATCH | `./campaigns/competitor-watch/<date>.md`, `competitors.md` refresh, `brand.yaml`, `assets.md` |
| AD RECON | `./campaigns/ad-recon/<date>-<category>.md`, `competitors.md` ads-lines refresh, `assets.md` |

Quick Mode: a narrow ask ("what does X charge?", "is Y running ads?") gets a single-competitor, single-surface answer: one subagent, no roster ceremony, no file rewrite unless the user asks. Deliver, then a one-line what's-next.

## When the user edits your work

Apply the edit, then make it stick: save a gold case to `./brand/gold/<this skill>/` and
one to three yes/no checks to `./brand/checks.md`, and confirm in one line. Before handing
over any work, answer the checks the context block loaded, silently, and fix every no.
How: `${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`.

## What's next

- `/positioning-angles`: the positioning map's saturated/contested/white-space triage is its direct input; pick the angle the category left open (~15 min)
- `/comparison-pages`: turn verified competitor pricing and feature gaps into high-converting `/vs/` and `/alternatives` pages (~20 min)
- `/paid-ads`: counter-position against the over-bought hooks from ad recon (~20 min)
- `/audience-research`: competitor review complaints found here become VoC mining targets (~20 min)
- Schedule the watch: run `/schedule` with the weekly competitor-watch prompt (`automations/routines/weekly-competitor-watch.md` in the library repo) so WATCH mode runs without you (~5 min)
