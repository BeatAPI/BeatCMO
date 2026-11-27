# Mode 5: Meta Marketing API Launch & Pixel/CAPI Verification

Load `references/meta-facts.md` before running any script in `scripts/`. This mode takes approved campaign structures and `ad-matrix.json` copy from Mode 1 and stages them safely in Meta Ads Manager via the Marketing API—or audits live Pixel + Server Conversions API (CAPI) deduplication on your deployed web/SaaS app.

## Hard Safety Rules (Non-Negotiable)

1. **Create everything `PAUSED`.** Activating spend is always a human action in Ads Manager after placement previews and tracking checks pass.
2. **Never touch credentials, 2FA, billing cards, or terms acceptance.** Tokens live strictly in `.env` or process environment—never printed, logged, or committed.
3. **Minor currency units only.** `daily_budget: 5000` is `$50.00` USD; `scripts/campaign.mjs` enforces integer bounds (`100..100000`, i.e. `$1.00–$1,000.00/day`) so dollars are never sent as 100x cents.
4. **Safe creative rotation (`--replace-ads`).** `scripts/campaign.mjs` verifies the target `adsetId` belongs to `META_AD_ACCOUNT_ID`, paginates all existing ads via `paging.next`, creates and read-verifies all new ads in `PAUSED` status **first**, and only then pauses old ads (`--delete-old` is opt-in and runs only after every replacement ad is verified).

## 1. Permission Chain & Read-Only Preflight

Creating ads via the Marketing API requires four Business Manager grants: (1) a **Live** Meta App (Development mode fails at the final creative step), (2) a **System User** assigned `Develop app` on the app, (3) assets assigned to that System User (`Manage campaigns` on the ad account, `Ads` on the Facebook Page, `Use events dataset` on the Pixel, plus an Instagram account connected to the ad account), and (4) a System User token with `ads_management` + `ads_read`.

Run the read-only preflight first (writes nothing):

```bash
node ${CLAUDE_SKILL_DIR}/scripts/preflight.mjs
```

## 2. Three Tracking Verification Traps to Avoid

| Trap | Why it misleads | Correct verification |
|---|---|---|
| Testing on `localhost` | Production `Content-Security-Policy` headers (`connect.facebook.net`, `www.facebook.com`) don't run locally, leaving `fbq` stuck as an inline queue stub in prod | Run `scripts/verify-tracking.js` in DevTools console on the **deployed** URL and confirm `typeof fbq.callMethod === "function"` |
| Checking `performance.getEntriesByType('resource')` | When `eventID` deduplication is present, Meta Pixel fires via `navigator.sendBeacon`, which never appears in resource timing | Confirm **Processed** status inside Meta Events Manager → **Test Events** |
| Expecting Server CAPI rows in Test Events without `test_event_code` | Server CAPI events omit Test Events UI visibility unless `test_event_code` is attached | Have your signup/checkout API return non-blocking telemetry (`meta_capi: "sent:1"`) and verify with one test submission |

## 3. Staging PAUSED Campaigns & Safe Creative Rotation

Copy `scripts/campaign.example.json` into `./campaigns/<name>/meta-campaign.json` (gitignored), adapt targeting, pixel event (`COMPLETE_REGISTRATION`, `START_TRIAL`, `SUBSCRIBE`, or `PURCHASE`), and ad cells, then run dry-run followed by `--apply`:

```bash
# 1. Dry-run config validation + employment/policy regex guards (zero API writes)
node ${CLAUDE_SKILL_DIR}/scripts/campaign.mjs --config ./campaigns/<name>/meta-campaign.json

# 2. Create campaign, ad set, creatives, and ads — ALL in PAUSED status
node ${CLAUDE_SKILL_DIR}/scripts/campaign.mjs --config ./campaigns/<name>/meta-campaign.json --apply

# 3. Rotate new creative into an existing ad set (preserves ad-set learning; creates PAUSED ads first, then pauses prior ads)
node ${CLAUDE_SKILL_DIR}/scripts/campaign.mjs --config ./campaigns/<name>/meta-campaign.json --replace-ads <adset_id> --apply
```

## 4. Mandatory Browser Handoff Checklist (Before Human Flips to ACTIVE)

1. Opt out of **Advantage+ creative enhancements** in Ads Manager if auto-cropping or synthetic text overlays distort SaaS UI screenshots (confirm `advantage_plus_creative: OPT_OUT`).
2. Inspect placement previews across 9:16 Reels/Stories, 4:5 Feed, and 1:1 Feed—all headline, UI proof, and CTA elements on 1080x1920 assets must sit inside **y = 420..1500**.
3. Turn off **Automatic Event Detection** in Pixel settings so button clicks don't fabricate phantom `Subscribe` events; keep **Automatic Advanced Matching** on, and pass shared `event_id`, `_fbp`, and `_fbc` from browser to Server CAPI.
4. Record `./campaigns/<name>/meta-launch.md` with PAUSED object IDs, tracking proof, and open human sign-off items.
