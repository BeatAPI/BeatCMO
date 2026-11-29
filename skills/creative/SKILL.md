---
name: creative
description: AI creative production engine for product photos, product video, social graphics, presenter clips, ad creative, ecommerce videos, and code-cut motion ads, powered by BeatAPI's unified gateway through one tiered pipeline with a vision-QA loop that looks at every asset before you see it. Use whenever visual assets, video clips, ad creative, or audio tracks need to be made, edited, planned, or batch-produced for a brand or campaign.
when_to_use: generate an image, product shot, product video, hero video, social graphic, YouTube thumbnail, talking head, UGC video, ad creative, ugc ads, ad concepts, static ads, video ad, hooks for ads, make ads, edit my product photo, animate this image, make visuals for this campaign, motion ad, kinetic text ad, turn my reviews into a video ad, video ad from screenshots, captions on my video, hyperframes, remotion, ad formats that work, us vs them ad, review stack ad, hook ideas for ads, ecommerce video, ad music
argument-hint: "[what to make, or blank to be routed]"
metadata:
  beatapi:
    version: 1.0.1
    layer: execution
    reads: [creative-kit, positioning#chosen-angle, voice-profile#voice-summary]
    writes: [creative-kit]
    optional-keys: [BEATAPI_API_KEY]
    enhances_with:
      - toolset: creative
        gains: "live AI image, video, ecommerce video, music, moderation, and JEV scoring through BeatAPI"
      - toolset: web-scrape
        gains: "live Meta Ad Library scraping via ad_library.py (BeatAPI data:web.read)"
---

# Creative Engine (BeatAPI)

One engine for every visual and audio asset a brand ships. The judgment: match motion and
style to positioning, spend pennies finding direction before spending dollars on finals,
and never present an asset you haven't looked at yourself. Done = downloaded files,
QA-checked, brand-consistent, named so downstream skills can find them. This is the floor,
not the ceiling. When the situation argues for a better path, take it and say why.

## Context

Only if `./brand/`, `./brands/` or `MARKETING.md` exists (nothing to load otherwise), run:
`python3 ${CLAUDE_SKILL_DIR}/../start-here/scripts/brand_context.py --for creative`
(`${CLAUDE_SKILL_DIR}` is this skill's folder; outside Claude Code, use the folder this `SKILL.md` lives in.)
(If the script or python3 is unavailable, read the files named in `reads:` directly,
section-anchored where specified. If none exist, proceed standalone. Ask only for
what the task strictly requires.)

If `learnings.md` holds creative priors (hook formats, style winners), apply them. Mention
one only when it changed the work, as a single line in the note.

## Setup: 30 seconds, once

1. **Key / MCP:** check `$BEATAPI_API_KEY` (env or `.env`) or BeatAPI MCP (`capabilities_run`).
   Missing → **prompt-only mode**, defined in `references/api-workflow.md` §6: same
   workflow, deliverable is the exact prompt + role + BeatAPI reference + settings instead
   of the file. Never block on the key.
2. **Stack freshness:** if `./brand/creative-stack.md` is missing or older than the
   registry's `ttl-days`, run `bash ${CLAUDE_SKILL_DIR}/scripts/verify_models.sh` (keyless)
   before the first paid call. It checks live readiness via BeatAPI `inspect` and rewrites
   `./brand/creative-stack.md`.
3. **Brand kit:** read `./brand/creative-kit.md`. Missing → for a one-off asset, proceed
   and offer to build it after; for campaign work, build it first (below).

## What we use (all through one `BEATAPI_API_KEY`)

None of this is required — without a key, prompt-only mode writes the exact prompts and
settings. With one `BEATAPI_API_KEY` (or BeatAPI MCP at `https://beatapi.io/mcp`), every
generation runs through `POST https://api.beatapi.io/v1/capabilities/run`. Payloads and
per-model prices live ONLY in `references/MODEL_REGISTRY.md`.

- **Images:** Nano Banana 2 (`image-default`, multi-reference fusion up to 4K), Nano
  Banana Pro (`image-premium-4k`), GPT Image 2.6 Flare/Sunburst (`image-complex-prompt`,
  `image-instruct-edit`, and animated GIFs), Qwen Image 2.1 (`image-text-render`,
  transparent PNGs), Seedream 5.5 (`image-editorial`), and Kling Image v4 (up to 8K).
- **Video:** Seedance 2 Mini / MiniMax H3 Normal (`video-draft`), Seedance 2.5 Flash
  (`video-ugc`), Seedance 2.5 / Kling v4 / Kling v3 (`video-production`, `video-reference`
  with native audio and reference video/image/audio conditioning), and Veo 3.1 / Wan 3.0
  (`video-locked-camera`, up to 4K).
- **BeatAPI Native Workflows & QA:** `workflow:ecommerce-video` (end-to-end product ad
  video from product photos), `workflow:video-analysis` (timestamped breakdown of
  competitor ad videos), `workflow:music-video` (audio/lip-sync performance clips),
  `model:suno-v6` (custom ad BGM and jingles), `model:beat-moderation-2.0` (ad policy
  pre-check), and `model:jev-1.14` (fast structured scoring).
- **Code-cut video ads (zero API cost):** **HyperFrames** (Apache-2.0): the agent writes
  HTML and a GSAP timeline, and the CLI renders MP4 locally with Node 22+ and FFmpeg.
  Cuts real or BeatAPI-generated footage together with captions, review cards, offers, and
  hook variants. Mode: `modes/motion-ads.md`.

## References: when to load what

| File | Load when |
|---|---|
| `references/model-routing.md` | Before model selection: job→role defaults, i2v/i2i/t2v decisions, style capsules, moodboarding, platform map. |
| `references/MODEL_REGISTRY.md` | Before ANY generation: the only source of BeatAPI references, payloads, and prices. Resolve roles here. |
| `references/api-workflow.md` | First generation of a session: BeatAPI async `start`/`status` loop, `idempotency_key`, file naming, campaign manifest, Vision QA, handoffs. |
| `references/VISUAL_INTELLIGENCE.md` | Constructing prompts for anything that matters: visual psychology, anti-slop checklist (Part 4 powers the QA rubric), style taxonomy, consistency techniques. |
| `references/ad-formats.md` | Choosing, making, or iterating ad creative: 21 proven ad formats, real vs model vs code routes, production lessons, animated GIF tests. |
| `references/hooks.md` | Writing the first second of an ad: 12 opening patterns seen in live ads, fill-ins for any business, hook variants. |
| `references/motion-ads-starter.html` | Starting a video ad cut in code: a checked 9:16 composition passing Reels, TikTok, and Shorts safe zones. |
| `scripts/ad_library.py` | Studying competitor live ads before planning: pulls US Meta Ad Library ads via BeatAPI `data:web.read`, writes `index.json` and `board.html`. |

## Modes

Route by what is being made. Each mode carries the craft for that asset type; all share
the BeatAPI registry, API workflow, and QA loop.

| Request smells like | Mode file |
|---|---|
| Product stills, e-commerce shots, editing a real product photo | `modes/product-photo.md` |
| Reveals, orbits, demos, ecommerce product video, any product motion | `modes/product-video.md` |
| Posts, thumbnails, quote cards, content calendars | `modes/social-graphics.md` |
| Presenters, spokesperson, UGC-style presenter videos (never posing as a customer), audio-synced clips | `modes/talking-head.md` |
| Paid ads, UGC ads, ad concepts, static ads, hooks, ad matrix cells, A/B variants | `modes/ad-creative.md` |
| Video ads cut from real or generated footage, captions, review overlays, hook variants | `modes/motion-ads.md` |
| Anything else visual | No mode file: brand kit + registry + this file |

Quick Mode: a specific single-asset request ("16:9 hero shot of the bottle on walnut")
skips mode ceremony. Construct the prompt, generate, QA, deliver, one-line what's-next.

## Routing by ROLE: never by model ID

Load `references/model-routing.md` before model selection. Payloads and prices live ONLY
in `references/MODEL_REGISTRY.md`; this file and all mode files speak in roles, resolved
at call time.

```
STILL IMAGE
├─ default / multi-reference fusion             → image-default
├─ shipping at 4K hero fidelity                 → image-premium-4k
├─ editing a real photo / complex prompt / GIF  → image-complex-prompt / image-instruct-edit
├─ typography-heavy graphic / transparent PNG   → image-text-render
├─ editorial / lifestyle batch                  → image-editorial
├─ ultra-res 8K billboard                       → image-ultra-res
└─ user names a BeatAPI model                   → inspect & use it

VIDEO: the tier pipeline (below) is the default path
├─ cheap motion drafts                          → video-draft
├─ UGC / ad-native (handheld, native audio)     → video-ugc
├─ polished finals / multi-shot                 → video-production
├─ character/product/audio reference lock       → video-reference
├─ locked-off studio shot / 4K                  → video-locked-camera
├─ turnkey product ad from product photos       → ecommerce-video
└─ explicit "hero"                              → video-premium (3-model parallel)

AUDIO, ANALYSIS & QA
├─ custom ad BGM / jingle / vocal track         → audio-music
├─ audio-synced presenter / lip-sync clip       → music-video
├─ competitor ad video breakdown                → video-analysis
├─ ad-policy safety pre-check                   → creative-moderation
└─ fast structured variant scoring              → creative-scorer

CODE-MADE VIDEO ADS (zero API cost)
└─ cut real or generated footage with captions, review cards, end cards
   → modes/motion-ads.md
```

Don't ask the user which model to use. Pick the role. Model references, task IDs, and
per-asset spend go in the manifest; chat shows one line of total spend in the note.

## The tier pipeline (default for all video)

Cheap drafts find the direction; production money only follows a chosen direction.

```
1. SOURCE FRAME   Best video starts from an approved still (I2V beats T2V).
                  Generate/approve the image first when practical.
2. DRAFT          3–5 motion variants on video-draft (480p/720p, ~$0.14 each).
                  Different camera moves/energies, not five clones. QA & pre-rank.
3. PICK           User picks a direction (or requests another draft round).
4. PRODUCTION     Regenerate the winner(s) on video-production or video-reference.
5. PREMIUM        ONLY on an explicit "hero" request: run video-premium trio in parallel,
                  QA all three, present pre-ranked. Never silently escalate.
```

**Cost discipline:** under $1 total: generate directly. $1–$2: state cost in one line and
proceed. **>=$2: confirm before running.** Record actual spend in the campaign manifest.

## Vision QA loop: runs after EVERY generation

You look at everything before the user does. No raw URL dumps.

1. **Download immediately** to the campaign path (`api-workflow.md` §1 & §3).
2. **Look:** `Read` the image; for video extract first/mid/last frames via `ffmpeg` (or
   run `workflow:video-analysis` if `ffmpeg` is unavailable).
3. **Score 1–10, silently,** against `creative-kit.md`, `VISUAL_INTELLIGENCE.md` Part 4
   anti-slop checks, and the brief's spec (ratio, safe zone, focal point).
4. **Below 7:** name the defect, fix THAT in the prompt, regenerate (max 2 retries).
5. **Present** passing assets with path, purpose, and any residual flaw in one line. Never
   expose internal scores or model names in client-facing text.

## Brand kit: `./brand/creative-kit.md`

Visual DNA every mode reads: hex palette, typography direction, photography/illustration
style, mood, avoid-list, logo path, saved style locks, and approved presenters. Follow
`${CLAUDE_SKILL_DIR}/../start-here/references/brand-memory.md` when updating.

## Style exploration: optional, not a toll booth

For a NEW project with no locked style and real campaign scope, offer (don't impose) 4–5
distinct directions on `image-default`, let the user pick or combine, and write a
`style-lock.md` referenced by every subsequent prompt. Skip in Quick Mode or when a lock
already exists.

## Batch & campaign scale

3+ assets → write the campaign manifest BEFORE generating (`api-workflow.md` §4). Launch
in waves of 5–8 with unique `idempotency_key` values. Resume skips `done`, polls
`generating`, retries retryable `failed` once, and starts `pending`.

## Output

Files-first, per `api-workflow.md` §3: save assets under `creative-output/…` (or
`./campaigns/<name>/creative/`), versioned names, matrix cell IDs for ad assets, one line
per asset appended to `./brand/assets.md`.

Delivery summary follows the standard contract:

1. `## <DELIVERABLE>` + one line of date and purpose
2. Finished assets first: path, what it is, where it fits, and any residual flaw in one line
3. Short **Sources and assumptions** note (<=10 lines): total spend in one line, inputs
   used, and any limitations (prompt-only mode, thumbnail-only review)
4. `**Files saved:**` exact paths with `(new)`/`(updated)`
5. `**What's next:**` (below)

## When the user edits your work

Apply the edit, then make it stick: save a gold case to `./brand/gold/creative/` and 1–3
yes/no checks to `./brand/checks.md`, and confirm in one line.
How: `${CLAUDE_SKILL_DIR}/../start-here/references/taste-loop.md`.

## What's next

- `/content-atomizer`: cut approved assets into platform-native posts (~10 min)
- `/paid-ads`: build campaigns and test plans around the matrix cells (~15 min)
- `/direct-response-copy`: pair landing page or email copy with the visuals (~15 min)
- `/performance-review`: after the assets run, feed results into `learnings.md`
