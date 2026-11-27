# HTML Output Contract (`render-data.json` -> `<id>.html`)

## Layout Rules

- Header (`.top-inner`) and main container (`.wrap`) MUST share `width: var(--page-width)` so left and right edges align cleanly at 1440px, 860px, and 390px.
- Never apply a narrower `max-width` to prose blocks inside cards; line length is governed by `--page-width`.
- Competitor cards use structured sub-blocks (`What We Observed`, `Playbook`, `Takeaway`, `Where It Does Not Apply`) in a two-column desktop grid.
- Set `"lang": "en"` (default) for English reports or `"lang": "zh"` for Chinese reports.
- Set `"brand"` to the agency/user brand from `./brand/brand.yaml` (defaults to `"BeatCMO"`).

## Required JSON Schema (`render-data.json`)

```json
{
  "id": "acme",
  "lang": "en",
  "brand": "BeatCMO",
  "name": "Acme",
  "domain": "acme.com",
  "category": "B2B Workflow SaaS",
  "report_date": "2026-11-26",
  "evidence_date": "2026-11-26",
  "target_keywords": ["acme alternative", "workflow automation for agencies"],
  "business": {
    "headline": "Central Entity summary sentence...",
    "cards": [
      ["Product", "Short title", "Plain-language explanation"],
      ["Buyers", "Users vs. payers", "Who tries vs. who signs"],
      ["Monetization", "Pricing tiers", "How revenue compounds"],
      ["Bottleneck", "Core constraint", "Where growth stalls today"]
    ],
    "channels": [
      ["Organic Search", "Primary / Emerging / Light", "Observed evidence"]
    ],
    "access": [
      ["Free tier", "Details or 'Not publicly listed'"]
    ],
    "path": ["Discovery", "Landing Page", "Free Trial", "Paid Plan"],
    "question": "Core growth question for the next 90 days..."
  },
  "verdict": "Executive verdict headline...",
  "verdict_action": "One-sentence strategic priority...",
  "summary": [
    ["What Works", "Headline", "Summary"],
    ["Priority Gap", "Headline", "Summary"]
  ],
  "seo": {
    "title": "Section 02 conclusion headline",
    "intro": "Optional context paragraph",
    "table": {
      "headers": ["Query", "US Monthly Volume", "Difficulty", "Current Position"],
      "rows": [["`acme alternative`", "1,200", "28", "Not in top 20"]],
      "note": "Sample date & market note"
    },
    "findings": [
      {
        "title": "Finding headline",
        "good": "Optional strength",
        "gap": "Observed gap",
        "impact": "Why it affects revenue",
        "action": "Concrete fix",
        "links": [["Pricing page", "https://acme.com/pricing"]]
      }
    ]
  },
  "social": {
    "title": "Section 03 conclusion headline",
    "findings": []
  },
  "peers_title": "Section 04 conclusion headline",
  "peers": [
    {
      "role": "Direct Peer",
      "name": "RivalCo",
      "facts": [["Starting price", "$49/mo"]],
      "seen": "Specific pages/posts read",
      "practice": "Observed playbook",
      "lesson": "Actionable takeaway for Acme",
      "limit": "Where RivalCo's scale or market differs"
    }
  ],
  "peer_takeaway": "One-paragraph synthesis across peers",
  "actions_title": "Section 05 conclusion headline",
  "actions": [
    {
      "title": "Priority #1 title",
      "why": "Why this comes first",
      "signal": "Observable metric that justifies doubling down"
    }
  ],
  "defer": "What to defer for now and the condition that would change that call",
  "limits": "Public-data scope, sample date, and what requires first-party analytics",
  "sources": [
    ["Homepage", "https://acme.com/"]
  ]
}
```
