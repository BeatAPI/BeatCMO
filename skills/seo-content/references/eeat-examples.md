# E-E-A-T Content Examples

How content shows Experience, Expertise, Authoritativeness and Trust on the page. Every author and passage below is **fictional and written for this library** to show a pattern. None of them is a real quote, a real business or a real result, and the numbers are illustrative. Do not copy the wording or the numbers. Copy the pattern, then fill it with your own real experience.

---

## What makes content "human"

Before the examples, what separates great human content from AI slop:

1. **A specific person with a specific viewpoint.** Not a committee, not "balanced coverage".
2. **Real experience showing through.** Stories, mistakes, specific numbers from actual work.
3. **Opinions defended with reasoning.** Not hedged, not "some say X, others say Y".
4. **Unique insight or data.** Something you can't find by aggregating other sources.
5. **A voice that could only be this person.** Recognizable even without a byline.

---

## Example 1: An infrastructure founder explains a production failure (fictional)

**Author:** Marisol Vega, founder of a fictional webhook-delivery SaaS. **Format:** how-to article, "Why webhook retries take down healthy APIs".

**Why it works:** she answers the question in the first line, then shows she has debugged the failure across real production queues.

**E-E-A-T signals:**
- **Experience:** her own incident postmortems, named retry headers, a mistake she made early on
- **Expertise:** says which causes are common and which are rare
- **Authority:** engineering credentials and years running event pipelines sit in the byline
- **Trust:** says when you do not need a third-party webhook gateway at all

**Illustrative passage (invented):**

> "Retry storms almost always trace to one of three things: fixed-interval retries with no jitter, a 5-second timeout in front of a 12-second database write, or retrying 4xx validation errors that can never succeed. Across our incident logs, missing jitter causes more outages than the other two combined. It is a twenty-line fix. I once over-provisioned an entire worker cluster for a customer who only needed exponential backoff with random jitter. If your volume is under 50,000 events a day, add jitter to your own queue before you pay us or anyone else."

**What to steal:**
- The answer first, the story second
- A named, specific mechanism instead of "a configuration issue"
- One honest admission of her own mistake
- A line that sends the reader away from the expensive answer when they don't need it

---

## Example 2: A compliance SaaS lead states the limits (fictional)

**Author:** Anika Rao, head of security compliance at a fictional SOC 2 automation platform. **Format:** cost guide, "What SOC 2 Type II actually costs, line by line".

**E-E-A-T signals:**
- **Experience:** describes what she sees in real enterprise audits
- **Expertise:** separates compliance software, the CPA audit firm fee, and penetration testing, which most vendor pages blur together
- **Trust:** says who should delay SOC 2 and why

**Illustrative passage (invented):**

> "The price on a compliance platform's page is only the software license. The independent CPA firm bills separately, and if an enterprise buyer asks for a manual penetration test, that is a third invoice. We will not quote an all-in timeline until we see how many cloud accounts and contractors are in scope. If you are pre-revenue with zero enterprise procurement blockers, close your first five design partners with a clean security overview page first. Buying an audit nobody has asked to read yet burns runway and engineering weeks you cannot get back."

**What to steal:**
- Break a total cost into every line item the buyer will actually pay
- Say what your software does not include
- Give the reason behind a "not yet" so it reads as candor, not posturing

---

## Example 3: The sample SaaS shows its real usage pricing (fictional)

**Author:** Dana, co-founder of Northpeak AI (`https://northpeak.example`, a sample SaaS). **Format:** pricing guide, "Workflow automation pricing in 2026: per-seat vs per-execution".

**E-E-A-T signals:**
- **Experience:** breaks usage down by workflow pattern, not abstract averages
- **Expertise:** explains polling triggers versus webhook events in terms of billable runs
- **Trust:** shows a real monthly cost range with what moves a team's bill up or down

**Illustrative passage (invented):**

> "Most 15-person ops teams on our Pro tier spend between the base plan and one extra execution pack a month. What pushes a workspace to 5x that bill is almost never headcount. It is a 60-second polling loop checking an unindexed CRM table, or an unbatched enrichment step firing on every bot signup. Our usage estimator flags both before you turn a workflow live, and failed retries never count against your quota. If a vendor charges per task step without showing how polling and retries are metered, ask before migrating."

**What to steal:**
- A real cost band with the exact mechanics that move it
- Hidden billing traps named in advance
- Concrete metering rules as a proof point

---

## Example 4: A deliverability specialist refuses a false guarantee (fictional)

**Author:** Luis Ferreira, founder of a fictional email-infrastructure consultancy. **Format:** explainer, "Domain warm-up after a blocklist hit: what to expect".

**E-E-A-T signals:**
- **Experience:** has worked postmaster escalations across major inbox providers
- **Expertise:** separates DNS authentication bugs from list-hygiene damage
- **Trust:** says plainly what no deliverability tool can guarantee

**Illustrative passage (invented):**

> "I cannot promise Primary tab placement in fourteen days, and any warm-up tool that guarantees inbox placement is selling superstition. What we can do is fix broken DMARC alignment, strip unengaged cohorts older than ninety days, and ramp volume against engaged clickers first. About half the domains we audit recover within three weeks. Some need a fresh subdomain for transactional mail. A few are burned because the list was scraped, and no DNS tweak will save them. I will tell you which bucket your domain is in before we start."

**What to steal:**
- Refusing the promise a competitor makes
- A rough, honest outcome split instead of "we get results"
- Diagnostic candor before asking for money

---

## Example 5: A billing engineer explains the order of operations (fictional)

**Author:** lead engineer at a fictional subscription-recovery SaaS. **Format:** article, "Why we classify decline codes before sending dunning emails".

**E-E-A-T signals:**
- **Experience:** describes live issuer decline behavior, not generic churn slides
- **Expertise:** explains what a `generic_decline` vs `insufficient_funds` code tells you
- **Trust:** names the one case where emailing immediately is the right move

**Illustrative passage (invented):**

> "A failed Stripe charge is a signal, not a single problem. Soft declines like insufficient funds often clear on a silent retry timed to payday without ever bothering the customer. We have seen SaaS teams fire three urgent emails in 48 hours and trigger voluntary cancellations from customers who didn't even know a card failed. We run silent smart retries on soft codes first and hold email until day four. The one exception is an expired card or `lost_card` hard decline: no silent retry will ever clear it, so the card-update link goes out immediately."

**What to steal:**
- A short rule of thumb the reader can repeat
- An exception that proves the rule is thought through
- Describing the operational order, not just the result

---

## Example 6: A practitioner measures instead of assuming (fictional)

**Author:** Priya Nandakumar, a fictional web performance engineer. **Format:** analysis post, "How slow is a typical B2B SaaS pricing page on mobile?"

**E-E-A-T signals:**
- **Experience:** ran the benchmark herself and says how
- **Expertise:** picks a measurement anyone can reproduce
- **Trust:** lists the limits of the sample

**Illustrative passage (invented):**

> "I loaded fifty Series A SaaS pricing pages on a mid-range Android phone over throttled 4G and recorded when the monthly/annual toggle became interactive. The median was 4.8 seconds, and the four slowest pages all shipped full-resolution autoplay product demos above the plan cards. This is a 50-site hand-picked sample, so treat it as a failure mode to check on your own `/pricing` route rather than an industry census. The Lighthouse config and URL list are linked below so you can rerun it."

**What to steal:**
- State the method in one sentence
- Admit the sample's weakness before the reader does
- Share the method so it can be checked

---

## Example 7: A newsletter writer uses primary research (fictional)

**Author:** Ben Okafor, a fictional writer covering B2B SaaS monetization. **Format:** newsletter issue, "How PLG founders actually price enterprise security add-ons".

**E-E-A-T signals:**
- **Experience:** talked directly to founders running the motion
- **Expertise:** groups answers into clear packaging patterns
- **Trust:** reports the answers that surprised him

**Illustrative passage (invented):**

> "I asked thirty DevTools founders one question: how did you decide whether SSO belongs in Pro or Enterprise? I expected most to cite willingness-to-pay surveys. Only four did. The rest gated SSO the week a Fortune 500 security team sent a 200-question vendor questionnaire on a $49 self-serve seat. One founder told me, 'The SSO price isn't for SAML; it pays for the forty hours legal and security spend closing the deal.' That sentence changed how I read every pricing page in the sample."

**What to steal:**
- The question you asked, stated exactly
- A named kind of source ("thirty DevTools founders") instead of "experts"
- One short quote that carries the finding

---

## Example 8: A growth engineer tests every variant (fictional)

**Author:** Camille Duret, a fictional PLG activation lead. **Format:** experiment write-up, "Six ways we tested our empty-state workspace".

**E-E-A-T signals:**
- **Experience:** shipped six variants and logged cohort retention
- **Expertise:** explains why each variant moved activation or failed
- **Trust:** reports the variant that hurt conversion

**Illustrative passage (invented):**

> "We tested six first-run screens over eight weeks: blank canvas, 5-step modal tour, video walkthrough, pre-loaded sample project, AI prompt generator, and a 3-item checklist. Pre-loading a clickable sample project lifted first-session completion more than the modal tour and video combined, which surprised us after spending two weeks recording the video. The 5-step modal tour actually lowered day-7 retention because users clicked 'Skip' four times and landed on an empty screen anyway. Screenshots of all six variants—including the modal flop—are below."

**What to steal:**
- Name every variable you tested
- Report the result that contradicted your expectation
- Show the failure, not only the winner

---

## Example 9: An investigator shows how she verified it (fictional)

**Author:** Noor Haddad, a fictional security reporter. **Format:** report, "A vendor's breach notice does not add up".

**E-E-A-T signals:**
- **Experience:** original reporting, not aggregation
- **Expertise:** knows what to check and in what order
- **Trust:** separates what she confirmed from what she was told

**Illustrative passage (invented):**

> "A source sent me a sample of the data. Before writing anything I checked whether the records were real: I matched a dozen entries against public workspace subdomains and asked two engineering leads on the list to confirm theirs. Ten matched. The company's statement says no production metadata was exposed. The sample suggests otherwise, and I have asked the company to explain the difference. I will update this post when they answer."

**What to steal:**
- Describe the verification steps
- Say what is confirmed and what is not
- Promise an update, then make the update

---

## Example 10: A writer teaches with two contrasting stories (fictional)

**Author:** Elliot Marsh, a fictional bootstrapped-SaaS finance writer. **Format:** essay, "Two ways a $40K MRR SaaS compounds".

**E-E-A-T signals:**
- **Experience:** describes situations he has advised and labels the two cases as composites
- **Expertise:** reduces capital allocation to one clear mechanism
- **Trust:** labels composites as composites

**Illustrative passage (invented, a labeled composite):**

> "Take two bootstrapped SaaS founders who each reach $40K MRR in the same niche. One hires two generalist marketers and rebuilds the brand identity every time growth slows. The other puts a fixed slice of monthly profit into fixing the top churn reason and refreshing the five comparison pages that bring 70% of trials. Three years later the first is still at $45K MRR with thrice the burn, and the second clears $140K MRR with 1.4% monthly churn. Neither is smarter. One of them just picked a compounding loop and stopped redecorating."

**What to steal:**
- Two contrasting cases, one idea
- A plain-language conclusion with no jargon
- An honest label when a story is a composite

---

## Example 11: A practitioner calls out industry boilerplate (fictional)

**Author:** Tessa Lindgren, a fictional technical recruiter. **Format:** article, "Why every engineering job post sounds the same".

**E-E-A-T signals:**
- **Experience:** reviews engineering job posts for a living
- **Expertise:** knows what senior engineers skip
- **Trust:** admits her own old posts were bad

**Illustrative passage (invented):**

> "'Fast-paced environment' and 'competitive equity' tell a senior engineer nothing. I wrote posts like that for years and they performed like it. The ones that worked named the actual stack debt, what the first thirty days ship, and the exact base-plus-equity band. If the role carries primary on-call rotation once every four weeks, say so in paragraph two. Strong engineers apply for a specific problem faster than a vague perk."

**What to steal:**
- Name the exact clichés
- Admit your own past mistakes
- Replace the vague line with the specific one

---

## Example 12: An engineering team shows the approach that failed (fictional)

**Author:** the platform team at a fictional multi-tenant SaaS company. **Format:** engineering post, "What we got wrong about job queues".

**E-E-A-T signals:**
- **Experience:** describes a real system they ran
- **Expertise:** explains the trade-off, not only the fix
- **Trust:** shows the failed first attempt

**Illustrative passage (invented):**

> "Our first design assigned each workspace to a single shared worker pool with FIFO ordering. It was simple and it worked until one enterprise workspace queued 200,000 batch exports and starved interactive jobs for everyone else. We spent two months tuning concurrency caps before accepting that single-queue FIFO was the problem. Here is the fair-share per-tenant queue we shipped instead, and the one operational trade-off it makes harder."

**What to steal:**
- The failed attempt, told plainly
- The cost of the final choice, not only its benefits
- Time spent, stated as a fact

---

## The pattern across all examples

### 1. First-person experience
Not "studies show" but "I found" or "we measured". The writer is present in the work.

### 2. Specific details
Not "many" or "significant" but a named header, a method, a count you can check.

### 3. Named kinds of sources
"Thirty DevTools founders I asked", "two engineering leads on the list", "our Stripe retry logs". Not "experts say".

### 4. Positions you can disagree with
A claim with a reason, not clickbait contrarianism.

### 5. Admitted limits
"This will not work under 50,000 events", "this is a 50-site sample", "I was wrong about this".

### 6. A clear voice
You could guess the author without a byline.

### 7. Original insight
Something you could not get by aggregating other pages.

---

## How to apply these examples

When writing SEO content, ask:

1. **What is my specific experience with this topic?** (If none, maybe do not write it.)
2. **What numbers can I cite from actual work?** (Not made up, not "research suggests".)
3. **What is my actual opinion here?** (Not both sides, your side.)
4. **What would I tell a smart peer who asked about this?** (That is your voice.)
5. **What can only we say about this?** (That is your unique value.)

If you cannot answer these questions, you are probably writing AI-style content even if AI did not write it. Never invent a quote, a customer or a number to fill a gap. Use a placeholder and ask the user.

---

## Red flags to avoid

Even human writers fall into these traps:

- **Aggregation without insight.** "Here are 10 things I read about X" with no point of view.
- **Research without application.** Citations but no "here is what we changed because of this".
- **Balance without conviction.** "Some say X, others say Y" and never committing.
- **Expertise without stories.** Technical depth but no real production moments.
- **Generic advice.** Could apply to any company, helps no one specifically.

---

## The test

Before publishing, compare your draft to the patterns above:

- Does it answer the question first, like Example 1?
- Does it break a price into what the buyer will actually pay, like Examples 2 and 3?
- Does it refuse a false promise a competitor makes, like Example 4?
- Does it state its method and its limits, like Examples 6 and 9?
- Does it show the failed attempt, like Examples 8 and 12?

If your content has none of these qualities, it will feel AI-generated even if it is not.

---

## Quick reference by vertical

| Vertical | Pattern to use | Examples above |
|----------|----------------|----------------|
| **API & developer tools** | Answer first, named failure modes, an honest "do not buy us yet if..." | 1, 12 |
| **Security & compliance SaaS** | Break total cost into software vs audit vs pen-test, say who should wait | 2 |
| **Usage-metered AI & workflow SaaS** | Show real usage bands and name what inflates the bill in advance | 3 |
| **Email & growth infrastructure** | Refuse false guarantees, give the honest recovery split | 4, 5 |
| **Web performance & benchmarks** | Measure, state the method, share reproducible inputs | 6 |
| **Newsletters & category research** | Ask a stated question, report the surprising pattern | 7 |
| **PLG & onboarding experiments** | Test named variants, publish the flop alongside the winner | 8 |
| **Security & investigative reporting** | Show verification steps, separate confirmed from claimed | 9 |
| **SaaS finance & capital allocation** | Two contrasting composites, one compounding mechanism | 10 |
| **Technical recruiting & hiring** | Name the cliché, state the stack debt and exact comp band | 11 |

---

## Writers worth reading for craft

These are pointers, not quotes. Read the originals and notice the pattern yourself.

- **Paul Graham's essays:** plain statements of a view, argued one step at a time.
- **Wait But Why:** long explanations built on analogies, with the research visible.
- **Stratechery:** one named framework, applied again and again.
- **Matt Levine's Money Stuff:** complicated mechanics explained with everyday comparisons and dry humor.
- **Julia Evans:** starts from what confused her and says what she is still unsure about.
- **Dan Luu:** measures instead of assuming.
- **KrebsOnSecurity:** original reporting with the verification steps shown.
- **Derek Sivers:** short posts, one position each.

Use these as benchmarks. If your content would not hold up next to a page that shows its method, its limits and its author, it is not ready.
