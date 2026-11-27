# Three-Role Review, Evidence Ledger & Case Logging

## 1. Evidence Ledger (`evidence.json`)

Every number, quote, or factual claim used in `render-data.json` must have an entry in
`evidence.json`, verified by `scripts/check_evidence.py`:

```json
[
  {
    "id": "ev-01",
    "claim": "US monthly search volume for 'acme alternative' is 1,200",
    "source": "raw/seo_keyword_overview.json",
    "numbers": ["acme alternative", "1200"],
    "market": "US",
    "date": "2026-11-26"
  }
]
```

## 2. Three Automated Pre-Review Gates

Run all three scripts and paste their exact exit codes and outputs into `case-log.md`:

```bash
python3 scripts/check_client_html.py <case>/<id>.html
python3 scripts/check_keywords.py <case>
python3 scripts/check_evidence.py <case>
```

Never mark a diagnosis ready if any gate exits non-zero.

## 3. Three Independent Review Lenses

Review the rendered HTML file (not just the JSON) from three separate perspectives:

1. **Founder / CEO Lens:** Would the company's founder recognize their business accurately
   in Section 00? Are the 1–3 priorities realistic and high-leverage?
2. **Growth Strategist Lens:** Is every judgment backed by `evidence.json`? Did we avoid
   conflating traffic scales, blaming weak backlinks on a brand-new page, or picking
   mismatched competitors?
3. **Editorial Lens:** Is every section title a crisp conclusion? Zero vendor names, zero
   API/cost leaks, zero hollow filler?

If any lens raises a material issue, fix `render-data.json`, re-render, re-run all three
automated gates, and re-verify the affected lens. Log each round honestly in `case-log.md`.
