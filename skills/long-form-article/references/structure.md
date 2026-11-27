# The structure: twelve parts, why each works

Load at Phase 3. Each part has a job, the reason it works, and a deletion test: if the article still holds without the part, cut it. The examples come from three invented articles, all made up for this file:

- **(Vertical SaaS)** A scheduling-app founder writes "How Independent Clinics Cut No-Shows Without Hiring Anyone", a how-to for operations leads.
- **(Creator / Agency)** A freelance video editor writes "How to Start a Podcast Clip Studio", an opportunity playbook for creators and operators.
- **(AI / DevTools SaaS)** Northpeak AI (`https://northpeak.example`, sample SaaS) writes "The Ops Engineer's Guide to Migrating Off Per-Task Automation Billing", a buyer's guide for RevOps and platform teams.

Numbers in the examples are placeholders or labeled illustrative. A real article fills them from `sources.md`.

## Three shapes, one spine

| Part | Playbook (an opportunity, for practitioners) | How-to (for users or buyers) | Buyer / Migration guide (a SaaS product to technical buyers) |
|---|---|---|---|
| Why this market | Why sell to these businesses | Why this problem costs you now | Signs your current stack or pricing model has stopped scaling |
| What to offer | The menu of offers | The options, and when each fits | Architecture choices (per-step cloud, per-run cloud, self-hosted), and which fits whom |
| The money math | What they pay against what it costs you | What the problem costs against what fixing it costs | Current bill + maintenance hours against migrated run cost |
| How to do it | Find, pitch, deliver | Set it up, step by step | Audit workflows, shadow-test webhooks, cut over without dropped events |

Eras and the scorecard are optional in a buyer guide. Everything else stays.

## The twelve parts

### 1. The point and the read time
**Job:** in two sentences the reader decides it's for them; one more line says what it covers and how long it takes.
**Why it works:** a clear claim plus an honest time cost earns the scroll. Naming the length signals the piece is complete, so the reader saves it instead of skimming.
**Example (Agency):** "The cleanest productized studio to start this year sells short clips to B2B podcasts that are behind on distribution. I'll cover who to pitch, what to charge and how to ship a client's week in one afternoon. It's long, about an 18 minute read."
**Deletion test:** never cut.

### 2. The size of the gap
**Job:** two or three named numbers on how big the problem is, then the contrast that creates the gap: who should be solving it and isn't.
**Why it works:** readers believe a gap they can measure. The contrast is what makes it an opportunity rather than a fact.
**Example (SaaS):** "[A named study's share of booked appointments missed each year], while [a named survey's share of independent teams that still send manual reminders during business hours]."
**Deletion test:** cut only for a short how-to where the reader already feels the problem.

### 3. The whole idea in four steps
**Job:** the whole article as a short numbered list, right after the gap.
**Why it works:** a skimmer gets everything from it, and every later part maps to one step, so the reader always knows where they are.
**Example (AI / DevTools):** 1. Export your top 10 workflows sorted by monthly step consumption. 2. Replace 60-second polling triggers with native webhooks. 3. Price per-run cloud vs self-hosted worker maintenance honestly. 4. Dual-run in shadow mode for 48 hours before cutover.
**Deletion test:** never cut.

### 4. How we got here
**Job:** four or five eras, each a bold label and two sentences, then the one trend under all of them.
**Why it works:** history turns an opinion into a direction. When the reader sees the trend, "now" feels inevitable instead of hyped.
**Example (Agency):** the show-notes era, the audiogram era, the clip era, the one-click AI clip era, and the operator-with-editorial-taste era now starting. The trend: cutting clips got cheap, choosing the right ninety seconds didn't.
**Deletion test:** cut from a buyer guide unless pricing or platform history directly changes today's decision.

### 5. Why this audience, or why now
**Job:** five or six numbered reasons, each a bold claim, a named number and a plain consequence. Then a scorecard the reader can use, and one real story.
**Why it works:** reasons with consequences let readers test the claim against their own world. The scorecard turns your opinion into their tool, which is what gets saved.
**Example (Agency):** "**Podcasters already pay for production.** [A named survey's share of branded shows paying external editors.] Short-form distribution is the next line on the same invoice." Scorecard: rate a show 1 to 5 on episodes a month, guest authority, current clip output, and whether the host sells a product or SaaS.
**Deletion test:** in a how-to, shrink to three reasons; never cut the consequence.

### 6. What to offer
**Job:** sell the result, not the tool. Then the menu: four to six options, each with who it's for, how it works, and a real public example to study.
**Why it works:** a reader can't act on a principle. A menu with real examples they can go look at is something they can copy today.
**Example (AI / DevTools):** per-task visual builders, per-completed-run workflow clouds, and self-hosted open-source queues, each with "fits a team that..." and the operational trade-off in plain words.
**One allowed device:** a single "not X, but Y" line that renames the offer in the buyer's words ("not a scheduling tool, a full Tuesday"). Used more than once, it reads as a slogan.
**Deletion test:** never cut from a playbook.

### 7. The money math, "arithmetic, not a promise"
**Job:** what the status quo costs (sourced) against what the new path costs (itemized); price in layers; one worked example with round numbers, labeled; two rules; an admission that the gap narrows over time.
**Why it works:** itemized costs are believable where a single big number isn't. The label protects the reader and the author, and admitting the gap narrows is the line that makes the rest trustworthy.
**Example (AI / DevTools, illustrative):** "Say an ops team runs 50,000 webhook events a month through an 8-step enrichment flow. On per-step billing that is 400,000 billed tasks; on per-run billing it is 50,000 runs. Even after adding $60 for enrichment API calls, the gap is several hundred dollars a month. That's arithmetic, not a promise. Run the math on your own export."
**Deletion test:** cut only from a pure technical tutorial with no budget decision in it.

### 8. How to do it
**Job:** the setup (a folder, a script or a checklist), then numbered steps, each with a copyable prompt or exact command, then one first-hand result with real counts.
**Why it works:** a first-hand count ("I audited 14 production workspaces; 11 spent over half their quota on three polling loops") is the most believable line in the piece, because the author did the work.
**Example (Agency):**
```text
You're editing [show name], episode [n]. From the transcript, find the
three moments under 60 seconds where a guest says something specific and
surprising. For each: the start and end timestamps, the first line as a
caption, and one sentence on why someone would share it. Skip anything
that needs the earlier conversation to make sense.
```
**Deletion test:** never cut.

### 9. Keeping it working
**Job:** the few numbers to check every week, and the routine around them.
**Why it works:** a reader who knows what to measure keeps doing the thing.
**Example (AI / DevTools):** failed-run rate, dead-letter queue depth, and top 5 workflows by execution share, checked every Monday morning in that order.
**Deletion test:** cut from a one-time migration checklist; keep in playbooks and ongoing operating guides.

### 10. What breaks
**Job:** six or seven honest failure modes, each bold-led, including "believing the sticker price" (or the vendor data you quoted).
**Why it works:** readers who've shipped production systems know where migrations fail. Naming the failures first makes everything else believable.
**Example (AI / DevTools):** "**Self-hosting to save $150 a month.** One afternoon of an engineer debugging Redis memory pressure or expired OAuth refresh tokens wipes out a full year of cloud savings."
**Deletion test:** never cut.

### 11. Start this week
**Job:** a Monday-to-Friday list, or the first five actions with times.
**Why it works:** it converts reading into doing. It is also the part people screenshot.
**Example (AI / DevTools):** Monday, export your 30-day task consumption CSV. Tuesday, swap your top polling trigger to a webhook. Wednesday, shadow-run your noisy enrichment flow...
**Deletion test:** never cut.

### 12. The close
**Job:** one concrete last line in the author's voice, a picture rather than a moral. Then, if the author sells something, a divider and one short paragraph with one link per line.
**Why it works:** a moral tells the reader how to feel and reads as filler. A picture they can see ends the piece on the author's voice.
**Example (AI / DevTools):** "Open your billing tab tonight and sort workflows by step count. Nine times out of ten, one forgotten loop at the top of the table is paying for everyone else's tier upgrade."
**Deletion test:** never cut.

## A sequel to an earlier piece

When the author already published a guide on the same field, the sequel gets a narrower angle, not a rerun: one worked migration walked end to end, one architecture tier in depth, or one hard step debugged line by line. A one-line pointer back to the earlier piece is enough.
