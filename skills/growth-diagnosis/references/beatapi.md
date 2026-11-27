# BeatAPI Capability Map for Growth Diagnosis

All live data calls in `/growth-diagnosis` go through BeatAPI's unified gateway
(`https://api.beatapi.io`) using `BEATAPI_API_KEY` (via `scripts/beatapi_call.py` or
BeatAPI MCP at `https://beatapi.io/mcp`).

## 1. Discovery-first workflow

Never hardcode unverified capability references. Always discover and inspect first
(both calls are keyless):

```bash
curl -sS -X POST https://api.beatapi.io/v1/capabilities/search \
  -H 'Content-Type: application/json' -d '{"query":"seo keyword overview"}'

curl -sS -X POST https://api.beatapi.io/v1/capabilities/inspect \
  -H 'Content-Type: application/json' -d '{"reference":"data:seo.keyword_overview"}'
```

Execute with `scripts/beatapi_call.py` so raw responses and usage metadata are archived:

```bash
python3 scripts/beatapi_call.py data:seo.domain_overview '{"domain":"example.com","country":"us"}' case/raw/seo_domain_overview.json
```

## 2. Verified capability families

### Web Search, Reading & Site Mapping (`data:web.*`)
- `data:web.search` (`query`, `country?`, `language?`, `max_results?`, `time_range?`) — live SERP check (`$0.005`/call)
- `data:web.read` (`urls[]`, `format: "markdown"|"text"`, `query?`, `max_chars?`) — read up to 10 pages per call (`$0.002`/page)
- `data:web.map` (`url`, `limit?`, `max_depth?`, `select_paths?`) — map site pages or read `sitemap.xml` (`$0.001`/page)
- `data:web.research` (`query`, `include_x?`) — async multi-source research including X search (`$0.05`/call)

### SEO Data (`data:seo.*` — 12 ready endpoints)
- `data:seo.site_traffic` (`domain`, `months?`) — traffic estimate & channel mix (`$0.005`)
- `data:seo.domain_rating` (`domain`) — 0–100 backlink authority score (`$0.005`)
- `data:seo.domain_overview` (`domain`, `country?`, `language?`) — organic keywords & traffic overview (`$0.0183`)
- `data:seo.keyword_overview` (`keywords[]`, `country?`, `language?`) — search volume & metrics (`$0.0183`)
- `data:seo.keyword_difficulty` (`keywords[]`, `country?`, `language?`) — ranking difficulty (`$0.0183`)
- `data:seo.keyword_ideas` (`keywords[]`, `country?`, `limit?`) — related query expansion (`$0.048`)
- `data:seo.ranked_keywords` (`domain`, `country?`, `limit?`, `contains?`) — currently ranking queries (`$0.048`)
- `data:seo.top_pages` (`domain`, `country?`, `limit?`) — highest-traffic pages (`$0.048`)
- `data:seo.competitors` (`domain`, `country?`, `limit?`) — overlapping organic domains (internal ideation only; never auto-publish as business competitors) (`$0.048`)
- `data:seo.backlink_summary` (`domain`) — referring domains & link summary (`$0.0352`)
- `data:seo.backlinks` (`domain`, `limit?`, `one_per_domain?`) — concrete referring URLs (`$0.055`)
- `data:seo.domain_rating_history` (`domain`) — authority trajectory (`$0.048`)

### Social Data (20+ platforms via `capabilities/search` + `inspect`)
- X/Twitter (`platform: "twitter"`), Reddit (`platform: "reddit"`), YouTube (`platform: "youtube"`), Instagram (`platform: "instagram"`), TikTok (`platform: "tiktok"`), LinkedIn (`platform: "linkedin"`), Threads (`platform: "threads"`), plus Xiaohongshu, Douyin, Bilibili, WeChat, Weibo, Zhihu.
- Always run `search` + `inspect` for the target platform action before invoking `beatapi_call.py`.
- Normalize X timelines with `scripts/normalize_x_posts.py` and aggregate original-post baselines with `scripts/social_metrics.py`.

## 3. Data hygiene rules
- Never print `BEATAPI_API_KEY` or store it inside any case file.
- Never put raw API prices, request IDs, or vendor names into the client HTML report.
- When `web.read` returns thin text on a JS-heavy site, note the partial read in `case-log.md` and corroborate via direct HTTP or public search caches.
