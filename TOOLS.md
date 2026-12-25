# Tools Guide: BeatAPI Unified Stack, Env Resolution & Safety Model

Every BeatCMO skill (`30` packages total: `/start-here` control plane + **29** specialist CMO skills across **9** deterministic goals) runs at baseline with **zero API keys** using your agent's built-in web search/fetch and any CSVs or screenshots you paste.

Adding **one** `BEATAPI_API_KEY` (or connecting BeatAPI MCP at `https://beatapi.io/mcp`) upgrades live web reading, search, 12 SEO endpoints, 20+ social platforms, `model:jev-1.14` buyer-panel scoring, and 32 multimodal creative capabilities across the entire suite at once.

Check active toolsets at any time (never prints secret values):

```bash
python3 skills/start-here/scripts/capability.py --markdown
```

---

## 1. Unified `.env` Resolution & Credential Safety (`beatapi_env.py`)

All BeatCMO Python and shell tools (`capability.py`, `doctor.sh`, `beatapi_call.py`, `ad_library.py`, `crawl_audit.py`, `jev_buyer_panel.py`) resolve credentials in this exact priority order:

1. **Process environment** (`export BEATAPI_API_KEY="sk-..."`)
2. **Active client brand `.env`** (`./brands/<active-slug>/.env` when `./brands/active` is set, else `./brand/.env`) — overrides workspace defaults for clean agency isolation
3. **Workspace root `.env`** (`./.env`)
4. **Connected BeatAPI MCP** (`BEATAPI_MCP_CONNECTED=1` or an `https://beatapi.io/mcp` entry in `.mcp.json` / `.claude/mcp.json`) — recognized automatically by `capability.py` even when no raw key sits in `.env`

**Hard security guarantees:**
- Production BeatAPI REST requests are **locked strictly to `https://api.beatapi.io`** (no environment-variable origin overrides that could exfiltrate Bearer tokens).
- Key values are never echoed in stdout, reports, `evidence.json`, `render-data.json`, or `stack.md`.

---

## 2. The BeatAPI Unified Key (`BEATAPI_API_KEY`) — One Key, Five Toolsets

- **Get a key:** [beatapi.io/dashboard/apikeys](https://beatapi.io/dashboard/apikeys?utm_source=github&utm_medium=referral&utm_campaign=beatcmo)
- **Production REST origin:** `https://api.beatapi.io`
- **Unified discovery & execution:** `POST /v1/capabilities/search` (keyless), `POST /v1/capabilities/inspect` (keyless), `POST /v1/capabilities/run` (Bearer key; handles both `200` sync and `201` async task polling)
- **Direct Web endpoints:** `POST /v1/web/search`, `POST /v1/web/read`, `POST /v1/web/map`, `POST /v1/web/research`
- **Remote MCP server:** `https://beatapi.io/mcp` (`capabilities_search`, `capabilities_inspect`, `capabilities_run`, `web_search`, `web_read`, `web_map`, `web_research`)

```bash
# Option A: Workspace or brand .env
echo 'BEATAPI_API_KEY=sk-your-key-here' >> .env

# Option B: Claude Code HTTP MCP
claude mcp add --transport http beatapi https://beatapi.io/mcp \
  --header "Authorization: Bearer $BEATAPI_API_KEY"
```

### What one `BEATAPI_API_KEY` unlocks

| Toolset | BeatAPI Capabilities | Pricing (verify live via Inspect) | Used by |
|---|---|---|---|
| **Web Search & Research (`web-search`)** | `data:web.search`, `data:web.research` (`include_x: true` supported) · MCP `web_search`, `web_research` | `$0.005`/search · `$0.05`/deep research | `/growth-diagnosis`, `/ai-search`, `/competitive-intel`, `/keyword-research`, `/seo-content`, `/programmatic-seo`, `/comparison-pages`, `/i18n-seo`, `/lead-magnet`, `/launch-distribution`, `/newsletter`, `/long-form-article` |
| **Web Reading & Site Maps (`web-scrape`)** | `data:web.read` (JS-rendered Markdown/text, up to 10 URLs/call), `data:web.map` · MCP `web_read`, `web_map` | `$0.002`/page read · `$0.001`/page mapped | `/start-here`, `/growth-diagnosis`, `/site-audit`, `/landing-page`, `/direct-response-copy`, `/pricing-strategy`, `/plg-activation-and-paywall`, `/launch-stress-test`, `/comparison-pages`, `/i18n-seo`, `/content-decay-and-links`, `/lead-magnet`, `/brand-voice`, `/paid-ads`, `/creative` (`ad_library.py`) |
| **Live SEO Data (`seo-data`)** | 12 endpoints: `data:seo.keyword_overview`, `keyword_ideas`, `keyword_difficulty`, `domain_overview`, `ranked_keywords`, `top_pages`, `competitors`, `site_traffic`, `domain_rating`, `domain_rating_history`, `backlink_summary`, `backlinks` | `$0.005`–`$0.055`/request | `/growth-diagnosis`, `/keyword-research`, `/lead-magnet`, `/pricing-strategy`, `/comparison-pages`, `/i18n-seo`, `/content-decay-and-links`, `/seo-content`, `/competitive-intel`, `/programmatic-seo`, `/ai-search`, `/site-audit` |
| **Social Data (`social-data`)** | 20+ platforms via `POST /v1/capabilities/search` + `run`: X/Twitter, Reddit, YouTube, Instagram, TikTok, LinkedIn, Threads, Telegram, Xiaohongshu, Douyin, Bilibili, WeChat, Weibo, Zhihu | Pay per call (check via keyless `inspect`) | `/growth-diagnosis`, `/audience-research`, `/competitive-intel`, `/pricing-strategy`, `/plg-activation-and-paywall`, `/comparison-pages`, `/launch-distribution`, `/churn-and-referrals`, `/social-content`, `/content-atomizer`, `/brand-voice` |
| **AI Creative, Audio & Decisioning (`creative`)** | Images (`nano-banana-2`, `nano-banana-pro`, `gpt-image-2.6-flare/sunburst`, `seedream-5.5`, `qwen-image-2.1`, `kling-image-v4`, `minimax-h3-image`), video (`seedance-2.5/2`, `kling-v4/v3`, `veo-3.1`, `minimax-h3`, `wan-3.0`), music (`suno-v6`), moderation (`beat-moderation-2.0`), buyer-panel scoring (`jev-1.14`), workflows (`workflow:ecommerce-video`, `workflow:video-analysis`, `workflow:music-video`) | Images from `$0.01`; 8s video from `$0.136`; JEV `$0.0441`/1M tokens | `/creative`, `/launch-stress-test`, `/launch-distribution`, `/paid-ads`, `/long-form-article` |

---

## 3. Optional Customer-Owned Account Connections & Safety Rules

These connect directly to **your own** SaaS accounts (never routed through third-party proxies, and always governed by BeatCMO's **Publish & Spend Safety Model**):

- **Email Service Providers (`esp`):** `KIT_API_KEY`, `BEEHIIV_API_KEY`, `LOOPS_API_KEY`, `RESEND_API_KEY`, `MAILCHIMP_API_KEY`, `HUBSPOT_API_KEY` — reads campaign CTR history and stages **unpublished drafts / inactive sequences only** (`/email-sequences`, `/newsletter`, `/churn-and-referrals`).
- **Analytics (`analytics`):** `GOOGLE_APPLICATION_CREDENTIALS` + `GA4_PROPERTY_ID` or `POSTHOG_API_KEY` + `POSTHOG_PROJECT_ID` — **read-only** funnel and retention queries (`/performance-review`, `/plg-activation-and-paywall`, `/churn-and-referrals`).
- **Google Search Console (`search-console`):** `GOOGLE_APPLICATION_CREDENTIALS` / `GSC_ACCESS_TOKEN` + `GSC_SITE_URL` — **read-only** query/page impressions and position deltas (`/performance-review`, `/content-decay-and-links`, `/seo-content`, `/keyword-research`, `/programmatic-seo`, `/i18n-seo`, `/site-audit`).
- **Paid Ads (`ads`):** `META_ACCESS_TOKEN` (+ `META_AD_ACCOUNT_ID`, `META_PIXEL_ID`, `META_PAGE_ID`), `GOOGLE_ADS_DEVELOPER_TOKEN` — read-only insights + **strictly `PAUSED` campaign/ad creation** via `skills/paid-ads/scripts/campaign.mjs` (`/paid-ads`, `/performance-review`).
- **Social Account Analytics & Scheduling (`social-api`, `scheduling`):** `X_BEARER_TOKEN` (own-account X reads), `ZERNIO_API_KEY`, `BUFFER_ACCESS_TOKEN`, `HOOTSUITE_API_KEY` (queues only after explicit per-batch confirmation).
- **PageSpeed Insights / CrUX (free Google APIs, optional):** `PAGESPEED_API_KEY`, `CRUX_API_KEY` for higher quota in `skills/site-audit/scripts/crawl_audit.py`.
