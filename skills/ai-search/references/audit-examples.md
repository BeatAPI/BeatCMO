# Audit examples: what a strong read looks like

Load before writing the audit's read and before writing a MONITOR update. Northpeak AI (workflow and shift scheduling SaaS for multi-location teams) and TracePulse (an illustrative AI API observability tool) are sample businesses, and every number, competitor slot and finding below is illustrative.

## What separates a read that gets acted on

1. **It leads with who wins instead,** in the buyer's words, over an observed denominator. Never a vanity score.
2. **Three findings at most in the read, costliest first,** each naming the fact, why it costs pipeline in one sentence, and the competitor who wins it.
3. **Explicit AI Misrepresentation Check:** flags wherever ChatGPT, Perplexity, Claude, or Gemini states outdated pricing, deprecated limits, or missing features.
4. **One recommended move + Retest Contract,** with what it involves, local engineering handoff patch if applicable, and the exact 30-day retest window.
5. **Every claim points at a capture** in the notes file: prompt, engine, date, market.
6. **What wasn't measured is said out loud,** in plain words, once, in the Sources and assumptions note.

## Example 1 — AI Misrepresentation + Comparison Gap: TracePulse (sample AI DevTool)

**Strong read.**

> **What I found:** When backend engineers ask ChatGPT or Perplexity for low-overhead LLM tracing tools, they recommend `<Competitor A>` and `<Competitor B>` in 8 of 10 observed answers, and mention TracePulse in only 1. Worse, Perplexity states TracePulse has "no self-hosted Docker option and starts at $299/month" — quoting a 2024 pricing blog post that is still indexed.
> **Why it matters:** self-serve engineers evaluating tracing tools disqualify $299/mo enterprise-only tools immediately, even though TracePulse now ships an Apache-2.0 self-hosted tier and a $49/mo Pro plan.
> **Why now:** two high-intent comparison prompts repeat the wrong $299 price every day.
> **What I recommend:** 301-redirect the stale 2024 pricing post to `/pricing`, add `SoftwareApplication` Offer JSON-LD + `/llms.txt` stating the $0 self-hosted and $49 Pro tiers plainly, and request updates on the two GitHub/Dev.to comparison lists that Perplexity cited. **Retest Contract:** re-run the same 12 buyer prompts in 30 days; target 0/12 price misrepresentations and >=3/10 category citations.

**Weak read of the same evidence.**

> Your AI visibility score is 31/100. You have 17 issues across schema, content, and authority. We recommend adding FAQ schema, publishing 20 blog posts, and building backlinks.

Why it fails: a fabricated score with no denominator, generic advice that ignores the active $299 pricing hallucination costing signups today, and zero named competitors or cited sources.

**Findings, typed (strong).**

| Type | Buyer Prompt | What we saw | Fix |
|---|---|---|---|
| AI misrepresentation | "does TracePulse have a free self-hosted tier or cheap starter plan" | Perplexity & ChatGPT cited a 2024 blog URL claiming $299/mo minimum | L1: redirect stale post, ship `SoftwareApplication` Offer schema + `/llms.txt` |
| Outside-source gap | "best open-source LLM observability tools 2026" | 7 of 10 observed answers cite the same two GitHub awesome-lists and one benchmark blog; TracePulse is absent from two | L3: submit PR/update with reproducible latency benchmark to those exact sources |
| Crawling / entity | `/docs/self-hosting` | `Claude-SearchBot` blocked by legacy wildcard rule in `robots.txt` | L1: allow `OAI-SearchBot`, `PerplexityBot`, `Claude-SearchBot` on `/docs/` and `/pricing` |

## Example 2 — Multi-Location SaaS Shortlist Gap: Northpeak AI (sample B2B SaaS)

**Strong read.**

> **What I found:** When operations directors ask assistants how to automate shift handoffs across 10+ locations, the answers recommend two single-site schedulers and cite roundups that never test cross-branch handoffs. Northpeak AI was named in 1 of 12 observed answers and its own site was never cited.
> **Why it matters:** comparison and shortlist prompts are where ops buyers pick the 2–3 trials they test, and Northpeak AI is invisible there.
> **What I recommend:** publish one original benchmark number only Northpeak AI has (anonymized median missed handoffs per branch per week across 140 teams) inside an honest `/vs/` comparison hub, and pitch the 4 cited SaaS roundups with that dataset. **Retest Contract:** re-check all 12 prompts at day 30 and day 60; target >=1 roundup inclusion and >=3/12 category citations.

## MONITOR update (sample)

> **Last decision:** redirected stale 2024 pricing URL, shipped `SoftwareApplication` JSON-LD + `/llms.txt` (5 weeks ago), and opened benchmark PRs on the two cited lists (one merged).
> **Needs your decision:** add `"TracePulse vs <Competitor C>"` to the standing prompt set? `<Competitor C>` appeared in two consecutive monthly runs.
> **What changed:** ChatGPT and Perplexity now state the $49/mo Pro tier accurately (4 of 4 pricing prompts). Category citation rose from 1/10 to 3/10 after the list PR merged.
> **Sources and assumptions:** 12 buyer prompts across ChatGPT, Perplexity, and Google AI Overviews, US English, 34 of 36 answers observed. AI citations churn monthly; track 3-run trends rather than single-run noise.
