---
name: email-sequences
description: Build email sequences that turn signups, trials, and leads into paying customers—including welcome, SaaS trial onboarding, nurture, conversion, launch, re-engagement, and post-purchase—plus a cold outbound mode for B2B prospecting sequences. Covers every reasonable reading of the request and leads with the revenue lever. Checks SPF, DKIM and DMARC on the real sending domain and can stage drafts in Kit, Beehiiv, or Resend. Use when a lead magnet needs a welcome sequence, a free trial needs behavioral nudges, an offer needs a sales sequence, a list needs re-engaging, or a B2B team needs a cold email sequence.
when_to_use: write welcome emails, welcome email, first email after signup, write an email to my subscribers, email sequence for, nurture sequence, convert my list, onboarding emails, launch sequence, drip campaign, follow-up emails, trial expiration emails, behavioral onboarding nudges, SaaS win-back sequence, cart abandonment emails, check my email deliverability, push this sequence to Kit, cold email sequence, cold outbound, outbound email sequence, prospecting emails
argument-hint: "[sequence type + what it sells, e.g. 'welcome sequence for my ROI calculator → $99/mo SaaS' or '14-day reverse-trial sequence'; or 'preflight <domain>']"
metadata:
  beatapi:
    version: 1.0.1
    layer: execution
    reads: [voice-profile, positioning#chosen-angle, audience#segments, voc, learnings]
    writes: [assets]
    optional-keys: [BEEHIIV_API_KEY, KIT_API_KEY, LOOPS_API_KEY, RESEND_API_KEY, MAILCHIMP_API_KEY, HUBSPOT_API_KEY]
    enhances_with:
      - toolset: esp
        gains: "grounds subject lines and timing in the list's own click history, and stages the sequence as drafts in Kit or Beehiiv"
---

# Email Sequences

The gap between "opted in" (or "got a quote") and "bought" is where the money is made or
lost. This skill designs the sequence that bridges it, sized and paced to the offer,
written in the brand's voice with the customer's words, and checks the real sending
domain before it ships. Done means per-email files on disk, a machine-readable summary,
a deliverability pass/fix list when the real sending domain is known, and (with an ESP
key) the sequence staged as drafts. It's a floor, not a ceiling. When the situation argues for a
better path, take it and say why.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for email-sequences`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code use the folder this
file was read from, e.g. `.agents/skills/email-sequences`. If the script or python3 is
unavailable, read the brand folder directly: `./brands/<slug>/` when `./brands/active`
names one, else `./brand/`; then `MARKETING.md`, `preferences.md` and the files in
`reads:`. If none exist, proceed standalone and ask only for what the task strictly requires.)

Also check `./brand/assets.md` and `./campaigns/*/brief.md` for an existing lead magnet. If
/lead-magnet already ran, build the delivery email around the real asset. If
`learnings.md` holds email entries (subject patterns, send-time results), apply them and
cite which priors shaped the output.

**Quick Mode:** a narrow ask ("rewrite email 3", "3 subject lines for this", "preflight
mydomain.com") gets exactly that. Deliver, one-line what's next.

**Iteration:** if `./campaigns/<name>/emails/` exists, read it and ask whether to revise
specific emails, extend the sequence, or start a new one. Never regenerate shipped emails
wholesale.

## Phase 0. Diagnose before you design

Confirm (from brand memory where possible): the trigger event, the paid offer and price,
the bridge logic (why free leads naturally to paid), and the top 2-3 objections, from
`voc.md` verbatim if it exists. Customers state their objections better than founders
guess them.

### Cover every reasonable reading, lead with the money

Many requests hold more than one job. Before picking a sequence, list the readings a
sharp operator would see, cover each one briefly, and put the one that moves the most
revenue first, even when the user named a smaller one.

A B2B SaaS founder asks to "improve onboarding emails and stop trial users from churning at day 14". Three readings:

1. **Activated trial workspaces hitting day 10–14 without upgrading.** Users who already reached the Aha moment hold immediate revenue leverage: lead with the usage-recap + reverse-trial downgrade sequence.
2. **Signups who never completed session-one setup.** A 3-touch behavioral unblocking sequence (paired with `/plg-activation-and-paywall` in-app fixes).
3. **Paid workspaces inactive for 21+ days.** Proactive renewal-risk check-in (paired with `/churn-and-referrals`).

Then look at the calendar for natural budget hooks: Q4 remaining-budget spend, annual-billing lock-in windows, or major compliance/API deprecation deadlines.

When covering every reading would make the deliverable long, write the lead sequence in
full and give the others as a short map with their first email written.

### Sequence type

| Type | Job | Trigger |
|---|---|---|
| Welcome | Deliver value, build the relationship, earn the first pitch | Opt-in / free tool save |
| SaaS Trial / PLG Activation | Drive first core action, reinforce Aha moment, convert before trial expiry | Signup + behavioral events |
| Nurture | Stay valuable between launches | Welcome done, no purchase |
| Conversion | Sell one offer to a warm list | Ready to pitch |
| Launch | Time-bound open and close | Launch date |
| Re-engagement | Re-permission or sunset cold subscribers | No clicks in 90-180 days |
| Post-purchase / Expansion | Onboard, prevent early churn, introduce annual or seat expansion | Subscription / purchase |
| Cold outbound | Get a reply from B2B prospects who never opted in | See Cold outbound mode |

### Length and pacing: a diagnostic, not a constant

The 7-email welcome is the default that works. This tells you when to compress or stretch:

| Signal | Pulls toward |
|---|---|
| Impulse price (under $50), high-intent trigger (trial, cart, demo request) | **4-email fast track** |
| The offer has sold before, the list knows the brand, one decision-maker | **7 standard** |
| Considered purchase (over $500), low awareness (`audience#segments`), several stakeholders, a cold-ish list | **10+ considered** |
| Small list (under 1,000) | Shorter and heavier on replies; at this size you can actually converse |
| Weak engagement history | Shorter, value-dense, re-earn attention before any pitch |

- **4-email fast track** (days 0/1/3/5): DELIVER, VALUE, BRIDGE + SOFT PITCH, DIRECT PITCH.
  Momentum beats trust-building when intent is already high.
- **7 standard** (days 0/2/4/6/8/10/12): DELIVER, CONNECT, VALUE, VALUE, BRIDGE, SOFT
  PITCH, DIRECT PITCH.
- **10+ considered** (days 0-21+): proof emails (a case walk-through, the method, objection
  deep-dives) between VALUE and BRIDGE, spacing widened after email 5.

Front-load while attention is hot (the opt-in moment is the peak), then widen. Daily
cadence is earned only by a deadline. With AI inbox triage and tabbed inboxes, consistency
and list hygiene move results more than send-time tweaks.

### The other frameworks (same craft rules)

- **Conversion:** OPEN, DESIRE, PROOF, OBJECTION, URGENCY (only if real), CLOSE, every 2
  days; compress the last three into 3 days when there's a deadline.
- **Launch:** optional SEED (days -3/-1), cart open twice (day 0 morning and evening,
  different angles), value deep-dive, proof, objections and FAQ, 48 hours, 24 hours, final
  hours. 6-10 emails; the intensity is justified by the deadline and only the deadline.
- **Re-engagement:** define "cold" on **clicks, not opens** (Apple Mail Privacy Protection
  makes open-based segments fiction). Three emails: best content, a direct re-permission
  ask, a sunset notice, then actually suppress.
- **Post-purchase:** ACCESS, QUICK START, FIRST WIN, DEPTH, COMMUNITY or REVIEW ASK, NEXT
  OFFER. The refund window is the conversion window for emails 2-3.
- **Nurture:** about weekly, value with a standing soft CTA. A holding pattern, not a
  funnel.

## Behavioral SaaS & PLG Lifecycle Sequences

For SaaS, AI products, developer tools, and e-commerce subscriptions, lifecycle emails fire on **product state**, never blind day timers alone:

| Sequence | Trigger | Shape |
|---|---|---|
| Stalled signup unblocker | `signup_completed` AND NOT `first_core_action` within 24h | 3 touches over 6 days: 90-second quickstart GIF/template, top setup blocker fix, founder plain-text reply ask |
| Reverse-trial / usage conversion | `aha_reached` OR `usage_pct >= 80` | 3 touches: workspace value recap ("your workflows saved ~X hrs"), what drops to Free on day 14, clean upgrade link |
| Enterprise pilot follow-up | Architecture walkthrough completed, proposal open | 4 touches over 14 days: written architecture recap, SOC 2 / security pack, customer benchmark, close-the-loop note |
| Cart / checkout abandonment | `upgrade_started` or cart initiated without payment | 3 touches (1h, 24h, 72h): state-preserved checkout link, FAQ/guarantee answer, plain-text "did something error?" |

Every step carries an **exit condition**: the moment `aha_reached` or `upgrade_completed` fires, suppress remaining nudges in that track immediately. Pair in-app triggers with `/plg-activation-and-paywall`.

## Cold outbound mode

Triggers: "cold email", "outbound", "prospecting emails", "cold email sequence", or any
list of B2B prospects who never opted in. Nobody asked to hear from you, so the rules change:
short emails, one reply as the goal, and a hard stop the moment someone answers. Load
`references/cold-outbound.md` for the openers, the send plan, the stop table and the
footer. One named company where you want a full executive diagnosis before pitching is `/growth-diagnosis`.

What ships:

1. **Openers tied to a signal**, one per signal you can check in about 3 minutes per
   prospect (hiring growth/RevOps, paid ads landing on a generic homepage, a new feature launch, a G2 complaint cluster),
   plus **one no-signal opener** built on the segment's common problem that works for
   the whole list.
2. **A concrete, low-friction offer**: a 2-minute video teardown of their ad-to-signup or onboarding flow, the three comparison searches where a rival out-cites them, or a scoped first fix.
   Ask for interest ("want me to send it?"), not a meeting.
3. **A 4 to 5 touch sequence** over about 3 weeks. Every email under 80 words, plain
   text, one ask, something new each time, no link before touch 3.
4. **Send and stop rules with numbers**: a separate sending domain, about 20 to 30 new
   emails per inbox per day to start, stop a prospect on any reply, bounce or opt-out,
   and the campaign thresholds for bounces, complaints and replies.
5. **Compliance**: CAN-SPAM covers business email too. A real mailing address, a plain
   opt-out honored within 10 business days, honest From and subject lines, and a check
   before mailing Canada, the UK or the EU.

Cold sequences never go through Kit, Beehiiv, Mailchimp or another opt-in list tool
(their terms require consent); they're a file handoff to a cold email sending tool.

## Phase 1. ESP detection and grounding pull

Check `./brand/stack.md`, then `.env` for `BEEHIIV_API_KEY`, `KIT_API_KEY` (legacy
`CONVERTKIT_API_KEY`; the brand has been Kit since Oct 2024), `LOOPS_API_KEY`,
`RESEND_API_KEY`, `MAILCHIMP_API_KEY`, `HUBSPOT_API_KEY` (or `HUBSPOT_ACCESS_TOKEN`). Note
email-capable MCP tools too. Local businesses often send from their field-service or CRM
software instead; ask what sends their quotes and invoices, and plan a file handoff for it.

**If a key exists, offer the grounding pull before writing:** fetch the last 30 days of
campaign stats (endpoints in `references/esp-apis.md`) and mine which subject patterns
earned clicks, the click-rate baseline, unsubscribe or spam spikes, and send-day
patterns. Score on **clicks, replies and conversions, never opens** (Apple MPP has inflated
opens since 2021). Record candidate patterns (4+ sends) under `### Draft learnings` in `./campaigns/<name>/notes.md` with `source: <esp>-api` and route them to `/performance-review` (the sole writer of `./brand/learnings.md`).

No keys: copy-paste output, with one line on how to connect.

## Phase 2. Deliverability preflight (real domains only)

Run this only on a sending domain that exists and that the user named, or that
`stack.md` or the ESP lists. Never run it, or show results, for a placeholder, an
example domain or a guess from the business name. Without a real domain the deliverable
gets one line: "Before the first send, check SPF, DKIM and DMARC on your real sending
domain (ask for the preflight with the domain name)."

With a real domain, audit it (the domain in the From address):

```
bash ${CLAUDE_SKILL_DIR}/scripts/deliverability_check.sh <domain> [dkim_selector ...]
```

Load `references/deliverability-2026.md` to read the results and write fixes; current
requirements and thresholds live there. Compliance means SPF and DKIM passing with a
DMARC-aligned From domain, DMARC published (p=none at minimum), one-click unsubscribe
honored within 2 days, complaints under the enforced thresholds, and no bulk sending from
@gmail.com.

Show findings, never the command. Output a **pass/fix list**: each FAIL with the exact DNS record or ESP setting to change
(templates in the reference), each WARN with a one-line judgment. The script can't see
unsubscribe headers or complaint rates; list those as verify-in-ESP items. With FAILs, say
plainly: fix before sending, or the sequence gets throttled however good the copy is. The
user may ship anyway; the preflight result goes in `brief.md` either way. For a brand-new
domain, schedule the warm-up ramp (reference file) into the send plan.

## Phase 3. Write the sequence

Every email does ONE job (its framework slot), drives ONE CTA, and reads like the brand:
apply `voice-profile.md` register and rhythm, and quote `voc.md` in pain and objection
moments. Short paragraphs; email is scanned. Real numbers from the user's business only;
mark illustrative numbers ("say 2.1%"). Never fabricate testimonials, case studies or
results; without a proof asset, write the proof email around a demonstration of the method
or a named, checkable fact. Open loops between emails ("Thursday: the part nobody budgets
for") keep momentum, and the P.S. is a real slot for a second angle on the CTA.

### Subject lines

Three variants per email is the default, and the craft has moved:

- **Specificity beats curiosity tricks.** The old playbook ("." as a subject, "quick
  question", fake "re:") is spam-filter bait and readers have seen it ten thousand times.
  Curiosity still works when anchored to a concrete stake ("The $40 grinder mistake").
- **Write for the AI inbox layer.** Gmail and Apple summarize emails and rewrite previews.
  Subject, preview and the first ~80 words are one unit a machine may paraphrase, so
  front-load the concrete value. A story cold-open that buries the point summarizes as
  "a personal anecdote"; it belongs in CONNECT emails only.
- **The three variants:** A, direct and specific (the default pick); B, an angle shift
  (question, contrarian or stake-first; same substance, different door); C, personal
  register (lowercase, conversational, for voices that support it). Each takes a genuinely
  different approach.
- Under about 50 characters; the preview complements, never repeats; no ALL CAPS, no
  punctuation pileups, emoji only if the voice profile uses them.

### Testing: clicks decide

Recommend one A/B test per sequence (usually email 1 or the first pitch) and name the
winner metric: **clicks, replies or conversions, never opens**. Below about 1,000
recipients per arm, subject-line tests are coin flips; for smaller cohorts, compare sequence-level conversion rates across monthly cohorts instead. Log candidate winners under `### Draft learnings` in `./campaigns/<name>/notes.md` and hand send exports to `/performance-review` (sole writer of `./brand/learnings.md`).

## Phase 4. Quality gate

Before writing files, check: one job per email, one CTA per email, voice match, no purged
subject patterns, bridge logic explicit by the SOFT PITCH email, objections from voc.md
actually answered, no fabricated numbers or invented social proof, pitch timing matches
the diagnostic, and behavioral sequences declare explicit exit conditions on every touch. Rewrite failing emails; about three
passes is the ceiling, past which the offer or proof is the constraint, so say what's
still weak. A sequence that reads "content, content, BUY NOW BUY NOW" failed regardless of
line-level quality. Cold outbound also needs: every email under 80 words, a signal or
the no-signal opener, a footer with a mailing address and an opt-out, and the stop rules
in the send plan. Coverage check for every type: each reasonable reading of the request
is covered, and the revenue lever comes first. Run this gate privately; it never appears
in the deliverable.

## Output

Files first, then chat (per `start-here/references/output-format.md`).

```
./campaigns/<sequence-name>/
  brief.md                  goal, type, segment, bridge logic, preflight result
                            (or "not run, no sending domain yet"), ESP status, timeline
  notes.md                  working file: grounding stats, quality gate, Draft learnings for /performance-review
  sequence-summary.json     conforms to start-here/references/schemas/email-sequence-summary.schema.json
  emails/
    01-delivery.md          {nn}-{purpose}.md, zero-padded, purpose in kebab-case
    02-connection.md        (welcome: delivery, connection, quick-win, value-story, bridge,
    ...                      soft-pitch, direct-pitch · conversion: open, desire, proof,
                             objection, urgency, close · trial: quickstart, aha-nudge,
                             value-recap, expiry-notice, downgrade-bridge)
```

Each email file: frontmatter (`email`, `sequence`, `purpose`, `send_day`, `send_time`,
`subject_line_a/b/c`, `recommended_subject`, `preview_text`, `cta`, `exit_on`, `status: draft`), then the three subject variants with
one-line rationales and the recommended test, then the copy.

`sequence-summary.json`: the schema's `sequence_type` enum maps conversion to `"sales"`
and behavioral/outbound follow-ups to `"custom"`; `esp_compatibility` uses the legacy `"convertkit"`
token for Kit; recommended subject first in `subject_lines[]`.
Skip `performance_targets` unless the grounding pull produced real baselines.

Chat summary: a sequence map (email, day, recommended subject, job, CTA), one line per
other reading covered, the preflight pass/fix list only when a real domain was checked
(otherwise the one-line DNS reminder), applied priors, a one-line note on what the copy
rests on, files saved, what's next. No script paths, scores or gate checklists. Append one line per asset to
`./brand/assets.md`. At most one follow-up ask: "When this has send data, tell
/performance-review which subject won."

## Phase 5. ESP push (only with keys, only with consent)

Load `references/esp-apis.md`. Every push creates DRAFTS or inactive sequences only, never
activates or sends anything, and the skill confirms with the user before any push.

- **Kit:** builds the whole sequence via API: the sequence shell (`active: false`), then
  one `POST /v4/sequences/{id}/emails` per email with subject, preview, HTML and
  `delay_value`/`delay_unit`, all `published: false`. The user reviews and flips it live.
- **Beehiiv:** automation flows are built in the UI. Create one-off posts as drafts
  (Enterprise-gated); never enroll subscribers or trigger a flow.
- **Resend:** a sequence is one Automation with delay steps between emails, created
  disabled for the user to enable (it needs saved Templates and an app that emits the
  trigger event). Without that, one draft broadcast per email with timing as a file
  handoff. Details in `references/esp-apis.md`.
- **Loops, Mailchimp, HubSpot, and field-service or texting tools:** detection and stats
  only where supported; file handoff for content.

**The gate, always:** show the exact API calls and payloads, get an explicit "yes, create",
create drafts or inactive sequences only, and report back the created IDs or URLs.

## Worked examples (all numbers illustrative)

**Creator: "Espresso Dial-In Cheat Sheet" (free PDF) leading to a $89 video course.**
Home-coffee hobbyists, problem-aware, an impulse-leaning price but an unproven offer, so 7
standard.

| # | Day | Recommended subject | Job | CTA |
|---|---|---|---|---|
| 1 | 0 | Your dial-in cheat sheet (+ the 10-second first fix) | DELIVER | Download, reply with your setup |
| 2 | 2 | I wasted a kilo of beans learning this | CONNECT | Read the story |
| 3 | 4 | The grind-size mistake that makes espresso sour | VALUE | Try the 2-step fix |
| 4 | 6 | Why your milk drinks taste flat (it's not the milk) | VALUE | Try the texturing drill |
| 5 | 8 | The cheat sheet fixes shots. It can't build technique | BRIDGE | See what the course covers |
| 6 | 10 | Espresso Fundamentals is open (is it for you?) | SOFT PITCH | Course page |
| 7 | 12 | Last note on the course. Yes or no is fine | DIRECT PITCH | Enroll |

Email 3 in full (`emails/03-quick-win.md`, frontmatter as above with send_day 4):

```
If your espresso tastes sour, the fix is usually 30 seconds away.

Sour means under-extracted, and most of the time that's grind size, not your beans or
your machine.

1. Grind two steps finer. Pull one shot. Taste.
2. Still sour? One step finer again. The shot should slow down noticeably.

You're not chasing a number, you're chasing the moment the sourness drops away.

Thursday: why flat cappuccinos are a texturing problem, not a milk problem.

<sender name>

P.S. Stuck after step 2? Reply with your grinder model. I read every reply.
```

The subject names a specific, checkable thing, the first 80 words carry the value, there's
one CTA, the open loop sets up email 4, and the P.S. earns replies, the best
deliverability signal there is.

**SaaS: a 14-day trial of an invoicing tool.** High-intent trigger, so a fast track
keyed to product actions: day 0 "Send your first invoice in 4 minutes" (activation), day 1
"Turn on reminders for the one client who always pays late" (the aha moment), day 4 a
case walk-through of days-to-paid before and after (proof), day 10 "Your trial ends
Friday: here's what stays free" (honest deadline), day 13 the direct pitch. Skip any email
whose action the user already took.

**AI Workflow SaaS: Northpeak AI (`https://northpeak.example`, sample SaaS).** A 14-day reverse-trial sequence for ops teams importing their first webhook flow: day 0 quickstart (`"Import your Zapier JSON in 3 minutes"`), day 2 unblocker if `first_core_action` hasn't fired (`"Stuck on webhook auth? Reply with the payload"`), day 7 workspace value recap (`"Your 4 workflows ran 11,400 events with zero step multipliers"`), day 12 Pro vs Free tier breakdown before reverse-trial downgrade, and day 14 clean one-click upgrade with zero lost workflows.

## When the user edits your work

Apply the edit, then make it stick: save a gold case to `./brand/gold/<this skill>/` and
one to three yes/no checks to `./brand/checks.md`, and confirm in one line. Before handing
over any work, answer the checks the context block loaded, silently, and fix every no.
How: `${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`.

## What's next

- `/lead-magnet` if the free tool or opt-in asset doesn't exist yet (~20 min)
- `/plg-activation-and-paywall` to pair behavioral emails with in-app checklists and contextual upgrade gates (~25 min)
- `/direct-response-copy` for the pricing or offer page the pitch emails point to (~20 min)
- `/performance-review` after the first cohort, to verify click/conversion winners and write priors to `learnings.md` (~15 min)

