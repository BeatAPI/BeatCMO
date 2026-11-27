# Cold Outbound: openers, the sequence, send and stop rules, compliance

Load in cold outbound mode (see SKILL.md). The examples use a sample B2B growth engineering studio, Northside
Labs (fictional), that fixes trial-onboarding drop-off and AI search visibility for B2B SaaS companies. Thresholds
below are starting points to adjust with your own data, not industry benchmarks.

Cold email has one job: get a reply from a stranger. Not a sale, not a meeting on the
first touch. Every email is short, gives one reason to answer, and asks for one small yes.

## 1. Signals and the research budget

A signal is a public, checkable reason to email this person now. Budget about 3 minutes
per prospect: their `/pricing` and signup flow, Meta/Google ad libraries, careers page, and `/llms.txt` or search visibility.
No signal in that time means the no-signal opener, not more digging. Research that takes
longer than a few minutes per prospect doesn't scale past a few dozen emails.

| Signal | Where to see it fast | What the opener says |
|---|---|---|
| Hiring (growth engineer, PLG PM, demand gen) | Their careers page, job boards | Funnel or pipeline targets just stepped up |
| Paid ads landing on homepage instead of dedicated offer page | Google Ads Transparency Center, Meta Ad Library | Paid clicks hitting a generic nav-heavy page |
| New tier, AI feature launch, or funding announcement | Changelog, blog, Product Hunt | Launch traffic arriving before conversion paths settle |
| Public G2 / Capterra reviews mentioning setup friction | Latest 10 G2/Capterra reviews | Quote the theme constructively, never to shame |
| Missing `/vs/` comparison page for top search rival | Site search + BeatAPI SEO check | High-intent comparison clicks going only to the rival's page |

Keep one row per prospect in the list file: signal, the line you'll use, source URL, date
checked. Every signal line is specific and checkable. Never fake familiarity ("loved your
recent post") and never guess at a fact you didn't see.

One named company where you want a full executive diagnosis before pitching is
`/growth-diagnosis`.

## 2. Openers (each whole email under 80 words)

**Signal opener (paid traffic mismatch).** Subject: `your workflow ads -> homepage`

> Hi Dana, saw Acme Cloud is running 14 active Meta ads on automated incident routing,
> and the link opens the main homepage instead of a routing-specific trial page.
>
> We build message-matched SaaS landing and trial flows so paid clicks see the exact
> workflow promised in the ad on screen one.
>
> I recorded a 2-minute teardown of your ad-to-signup path on mobile. Want me to send it?

**No-signal opener (works for the whole list).** Subject: `chatgpt answers for [category]`

> Hi [first name], when RevOps buyers ask ChatGPT or Perplexity to compare [category]
> tools, most Series A vendors either get skipped or have their old pricing quoted.
>
> We audit the 15 buyer prompts in your category and ship the comparison and schema fixes
> that get your product cited accurately.
>
> Want the 1-page snapshot of who gets recommended ahead of [company] today?

Each opener: one observation (the signal, or the segment's common problem), one sentence
on the fix, one offer, one yes-or-no question. The footer (section 7) goes under every
email and doesn't count toward the 80 words.

## 3. The offer: concrete and low friction

Something useful they can say yes to with one word, before any meeting:

- a 2-minute video teardown of their ad-to-signup or first-session onboarding flow;
- the three high-intent comparison queries where a named competitor outranks or out-cites them;
- a one-page AI buyer-prompt snapshot showing what assistants currently say about their pricing;
- a scoped first fix (e.g., `/llms.txt` + comparison table draft) they can inspect before talking.

Weak offers: "a quick 15-minute call", "a free consultation", "a strategy session", a generic 30-page
PDF. Ask for interest, not calendar time: "Want me to send it?" beats "Do you have 15 minutes
on Tuesday?"

## 4. The sequence: 4 or 5 touches over about 3 weeks

| Touch | Day | Job | Shape |
|---|---|---|---|
| 1 | 1 | Opener | Signal or no-signal line, the problem, the offer, one yes-or-no ask. No link |
| 2 | 3 | Same thread, one new thing | A concrete observation from a peer SaaS teardown (real only) or the offer made sharper |
| 3 | 7 | Send the asset | Send the 1-page snapshot or teardown link unasked. First link in the sequence |
| 4 | 12 | A different angle | A second bottleneck the same fix addresses (e.g., trial-to-paid activation) |
| 5 | 18 | Close the loop | "Should I close this out?" with a one-word reply option. Optional for small lists |

Every touch is under 80 words, plain text, with one ask and something new. "Just
following up" is not a touch. Subjects are 2 to 4 words in their terms; no "Quick
question", no fake "Re:", no emoji.

Touch 5 example:

> Hi Dana, I haven't heard back, which usually means onboarding conversion isn't a Q4
> priority or someone in-house owns it. Either is fine. Reply "Q1" and I'll check back
> next quarter, or "no" and I'll close this out.

## 5. Send rules

- **Send from a separate domain** that reads as related (`getacme.io` beside `acme.io`),
  never the primary product/transactional domain, so outbound reputation never touches password resets or customer billing mail. Set up
  SPF, DKIM and DMARC on it and warm each inbox for 2 to 4 weeks before the first
  campaign. Run the deliverability check in Phase 2 on that real domain once it exists.
- **Start small:** about 20 to 30 new emails per inbox per day. Add inboxes rather than
  volume per inbox, and follow the sending tool's limits where they're lower.
- **Plain text,** no images, no open-tracking pixel, no link before touch 3.
- **Verify every address** before it goes in a send. Never send to a guessed pattern.
- **Use a dedicated cold email sending tool,** never an opt-in newsletter ESP: Kit, Beehiiv, Loops, and
  Mailchimp require opt-in consent in their terms.
- **Test one thing at a time.** Each opener goes to 100 to 200 prospects before you judge
  it. Judge on positive replies, never opens (scanner bots and Apple Mail Privacy Protection inflate opens).

## 6. Stop rules with metrics

**Per prospect, stop the sequence the same day on:** any reply, positive or negative (an
out-of-office pauses it until the return date); a bounce; an opt-out or "not interested",
which goes on the do-not-contact list permanently; a signup or booking through any
channel.

**Per campaign** (starting thresholds):

| Metric | Healthy | Stop and fix |
|---|---|---|
| Bounce rate | Under 2% | Over 3%: stop immediately, re-verify the list, then resume |
| Spam complaints | Close to zero | Over 0.1%: pause the domain (Gmail's hard ceiling is 0.3%) |
| Reply rate, any reply | 3% or more of delivered | Under 1% after 200 sends on an opener: rewrite the opener and offer, not the follow-ups |
| Positive replies | 1% or more of delivered | Under 0.5% after 500 sends: the ICP list or the offer is wrong; change one |
| Unsubscribes per touch | Under 1% | Over 2%: targeting is off-segment |

Review weekly: sends, bounces, replies, positive replies, qualified pipeline. Log candidate findings in `./campaigns/<name>/notes.md` and pass the send export to `/performance-review` (the sole writer of `./brand/learnings.md`) so verified reply-rate winners become durable priors.

## 7. Compliance

CAN-SPAM (US) covers business-to-business email:

- accurate From, Reply-To and routing, and a subject line that matches the email;
- the email is plainly commercial outreach, not disguised as transactional or security mail;
- a valid physical mailing address (a street address, a USPS-registered PO box, or a
  registered private mailbox);
- a clear way to opt out, honored within 10 business days and working for at least 30
  days after the send;
- you are responsible for anyone who sends on your behalf.

Outside the US the rules are stricter: Canada's CASL requires express or qualifying implied business consent, and
the UK PECR / EU ePrivacy + GDPR require legitimate-interest assessment and strict corporate-subscriber checks (sole traders and personal addresses are treated like consumers).
Verify jurisdiction rules before mailing non-US lists.

The footer under every email:

```
[Your name], [Company]
[Street address, city, state ZIP]
Not relevant? Reply "no" and I won't email again.
```

## 8. Files

```
./campaigns/<name>/
  brief.md          segment, offer, signals used, domain and inbox setup
  send-plan.md      daily volume per inbox, the stop table, review day, the footer
  prospects.md      or .csv: one row per prospect, signal, line, source URL, date checked
  notes.md          working log + draft learnings for /performance-review
  emails/
    01-opener-signal.md     one file per signal opener
    01-opener-no-signal.md
    02-new-thing.md
    03-asset.md
    04-angle.md
    05-close.md
```

`sequence-summary.json` uses `sequence_type: "custom"`. Prospect facts stay in the
campaign folder, never in brand memory.
