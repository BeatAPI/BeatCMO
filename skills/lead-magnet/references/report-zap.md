# Worked Automation: The Free Report Zap

Load when the magnet is a personalized report delivered by email ("send us your website,
get a free conversion teardown"), or when the user wants a lead magnet that runs without them. The
example is a growth consultancy or SaaS product that helps B2B software companies convert web traffic: a founder enters their
product URL and email, and a few minutes later gets a short, specific conversion report on their site.
The same shape works for any "your data in, your report out" magnet.

## The four steps

1. **Trigger: a new form entry or sheet row.** Any form that can feed Zapier, Make, or n8n works (Typeform, Tally, a form on the site, or a
   new row in a Google Sheet). Collect only what the report needs: website URL, work email, first
   name, product category, primary conversion goal.
2. **Read the prospect's site.** Call BeatAPI Web Read (`POST https://api.beatapi.io/v1/web/read`, `Authorization: Bearer <BEATAPI_API_KEY>`) via a webhook/HTTP step so JavaScript-rendered SaaS pages return clean Markdown. The homepage and `/pricing` page are
   enough for a short report. If a page returns little text, the
   prompt must handle "couldn't read much".
3. **AI writes the report as HTML.** Call `POST https://api.beatapi.io/v1/chat/completions` (`BEATAPI_API_KEY`) to grade the extracted
   page text and write one email-ready HTML body.
4. **Email it.** Resend, Postmark, Loops, or a transactional email service, with the HTML from step 3
   as the body and the email from step 1 as the recipient.

## The prompt, in this order

```
[The site text field from step 2, first]

OUTPUT FORMAT (follow exactly):
- Return one HTML email body only. No markdown, no code fences, no commentary.
- Inline styles only. Max width 600px. Background #FFFFFF, text #1A1A1A, accent #____.
- Under 400 words.

TASK:
You are reviewing the website of {first name}'s {product category} product ({website}) as a first-time buyer
would see it on a phone and laptop. Write a short report with:
1. One sentence on what the page communicates well, quoted verbatim from the page.
2. The three changes most likely to lift {primary conversion goal}, most important first. For each: what
   you saw (quote it), why it costs signups or demos, and the fix in one sentence.
3. One next step: reply to this email to get the full rewrite or book a teardown walkthrough.

RULES:
- Only state what is on the page text above. If something wasn't visible (no pricing
  tiers, no trial CTA, no social proof), say "I couldn't find..." rather than guessing.
- No statistics unless they are on the page. No made-up competitors.
- If the page text is nearly empty, say the site couldn't be read cleanly and offer a manual review.
```

The review method inside the TASK block is where the expertise lives. Swap in the
checklist from `/landing-page` or the consultancy's own audit rubric.

## Lessons from building one

- **Format rules go before the long instructions.** When a long method block came first,
  the model followed the method's own output format and ignored an HTML instruction placed
  at the end.
- **Name the colors.** Without explicit hex values the first pass chose its own palette.
- **Delete auto-created output fields.** Zapier may infer several output fields from the
  prompt. To get one HTML blob for the email body, remove them.
- **Watch the prompt length.** Put the extracted site Markdown first and trim navigation noise so the payload stays fast and predictable.
- **Set the wait on the thank-you page.** Live runs take about 1 to 3 minutes, so "your report arrives in your inbox in about 3 minutes" sets an honest expectation.
- **Test with a real site** through a live test run before turning the workflow on.
- **Count the cost.** Add basic per-IP and per-domain rate limiting before pointing paid traffic at an automated audit form.

## Variations

- **Two deliverables.** Add a fifth step: the model also generates a forwardable internal checklist
  (for example "The 10-Point SaaS Pricing Page Checklist" tailored to their tier model), and a second
  email sends it. The founder gets something useful to share with their product team, and you get a natural reason to follow up.
- **A SaaS product's own version.** A prospect pastes a public URL, repo, or sample config; the report scores readiness against your product's domain benchmark and bridges directly to an ungated sandbox or free trial.

## Deploying it

Put the form on a page with one promise ("A free 3-point conversion teardown of your product page, in your
inbox in 3 minutes"), and route replies to a person. Follow-up belongs to
`/email-sequences`: the report's next step is a reply or trial signup, and a short
follow-up goes to anyone who didn't act.

Only run it on sites people submit themselves. Running a teardown on a prospect domain you selected yourself belongs to `/growth-diagnosis` and follows cold outbound compliance rules in `/email-sequences`.

## Building it

Two options, roughly equal in result:

- **In n8n or Make** with four clean nodes: webhook trigger, BeatAPI `/v1/web/read`, BeatAPI `/v1/chat/completions`, transactional email.
- **As a serverless route** (`app/api/teardown/route.ts`) in Next.js or Cloudflare Workers, keeping `BEATAPI_API_KEY` and your email API key strictly server-side.
