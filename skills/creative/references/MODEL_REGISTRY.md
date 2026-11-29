# Model Registry: BeatAPI Creative Engine

```
registry_version: 1.0.0
last-verified: 2026-11-26
ttl-days: 60
refresh: run bash scripts/verify_models.sh (keyless check via POST https://api.beatapi.io/v1/capabilities/inspect; rewrites ./brand/creative-stack.md with live readiness and pricing)
changes: 2026-11-26: initial BeatAPI unified registry — all 26 image/video/audio/QA/workflow roles verified live against https://api.beatapi.io/v1/capabilities/inspect
```

**This is the ONLY file in the product that contains model IDs, BeatAPI payloads, parameter
surfaces, or prices.** `SKILL.md` and every mode file route by ROLE (`image-default`,
`video-ugc`, `video-production`, `ecommerce-video`, etc.) and resolve the role here at call
time. One sanctioned exception: `references/model-routing.md` names models alongside roles
in its routing tables.

If today > `last-verified` + `ttl-days`, run `bash scripts/verify_models.sh` (no API key
needed) BEFORE spending money, and update `last-verified`. If any call returns `400` or
`404`, inspect the exact live schema with:

```bash
curl -sS -X POST https://api.beatapi.io/v1/capabilities/inspect \
  -H 'Content-Type: application/json' \
  -d '{"reference":"model:seedance-2.5"}'
```

How to call any of these through `POST https://api.beatapi.io/v1/capabilities/run` (or
BeatAPI MCP `capabilities_run`), poll `operation: "status"`, and download assets: see
`references/api-workflow.md`.

---

## Machine-readable roster

`scripts/verify_models.sh` parses this block. One BeatAPI capability reference per line.
Keep it in sync with the sections below.

```models
model:nano-banana-2
model:nano-banana-pro
model:gpt-image-2.6-flare
model:gpt-image-2.6-sunburst
model:gpt-image-2.6-flare-beta
model:gpt-image-2.6-sunburst-beta
model:seedream-5.5
model:seedream-5-pro
model:kling-image-v4
model:minimax-h3-image
model:qwen-image-2.1
model:grok-imagine-image-2.0
model:seedance-2.5
model:seedance-2.5-flash
model:seedance-2
model:seedance-2-fast
model:seedance-2-mini
model:kling-v4
model:kling-v3
model:veo-3.1
model:wan-3.0
model:wan-3.0-prime
model:minimax-h3
model:minimax-h3-fast
model:minimax-h3-normal
model:grok-imagine-video-1.5
model:suno-v6
model:beat-moderation-2.0
model:jev-1.14
workflow:ecommerce-video
workflow:video-analysis
workflow:music-video
```

---

## Role map (the routing table)

Modes ask for a role. This table resolves the role to a live BeatAPI capability reference.

### Images

| Role | BeatAPI Reference | Status | BeatAPI Price | Use when |
|---|---|---|---|---|
| **image-default** | `model:nano-banana-2` | ready | $0.02 (1K) · $0.035 (2K) · $0.04 (4K) | Everyday stills, moodboards, multi-reference fusion edits (`images` array). Fast, reliable default. |
| **image-premium-4k** | `model:nano-banana-pro` | ready | $0.039 (1K/2K) · $0.044 (4K) | Hero stills, landing page headers, print-grade 4K fidelity. |
| **image-complex-prompt** | `model:gpt-image-2.6-sunburst` (drafts: `model:gpt-image-2.6-flare` or `-beta`) | ready | $0.0381 (1K) · $0.0773 (2K) · $0.1285 (4K) · beta $0.013–$0.035 · GIF $0.04 | Complex scene instructions, exact in-scene text, animated GIFs (`output_format: "gif"`), strict product consistency. |
| **image-instruct-edit** | `model:gpt-image-2.6-sunburst` (or `model:nano-banana-2`) | ready | $0.0381 (1K) · beta $0.015 | Editing a real product photo while preserving packaging, labels, and logos (`images: [url]`). |
| **image-text-render** | `model:qwen-image-2.1` (or `model:gpt-image-2.6-sunburst`) | ready | $0.01 (1K) · $0.048 (2K) | Typography-heavy graphics, Chinese/English posters, transparent PNG cutouts (`background: "transparent"`). |
| **image-editorial** | `model:seedream-5.5` (or `model:seedream-5-pro`) | ready | $0.014 (1K/1.5K) · $0.024 (2K) | Editorial lifestyle photography, fashion, warm natural lighting, budget-friendly batches. |
| **image-ultra-res** | `model:kling-image-v4` | ready | $0.0593 (2K) · $0.0893 (4K) · $0.1486 (8K) | Ultra-high-resolution hero billboards, multi-element compositions (`elements`, `n`). |
| **image-budget-fast** | `model:minimax-h3-image` / `model:grok-imagine-image-2.0` | ready | $0.0157 (1K/2K) / $0.026 (1K) | Fast concept exploration and alternative visual aesthetics. |

### Video

| Role | BeatAPI Reference | Status | BeatAPI Price (8s) | Use when |
|---|---|---|---|---|
| **video-draft** | `model:seedance-2-mini` (or `model:minimax-h3-normal`) | ready | $0.136 (480p) · $0.288 (720p) / $0.14 (480p) · $0.16 (768p) · $0.20 (1080p) | Rapid motion exploration (3–5 camera/energy variants before committing production budget). |
| **video-ugc** | `model:seedance-2.5-flash` (or `model:seedance-2-fast`) | ready | $0.4777 (480p) · $1.0273 (720p) / $0.4094 (480p) · $0.8263 (720p) | Ad-native UGC clips, handheld motion, b-roll, foley, native audio (`generate_audio: true`). |
| **video-production** | `model:seedance-2.5` (or `model:kling-v4` / `model:kling-v3`) | ready | Seedance 2.5: $0.7745 (480p) · $1.5633 (720p) · $3.8692 (1080p); Kling v4: $1.20 (720p) · $1.84 (1080p); Kling v3: $0.88 (720p) · $1.04 (1080p) | Polished brand spots, multi-shot narratives, native audio, product reveal shots. |
| **video-reference** | `model:seedance-2.5` (or `model:minimax-h3` / `model:kling-v4`) | ready | MiniMax H3: $0.16 (480p) · $0.24 (768p) · $0.376 (1080p) | Strict character/product/audio consistency using `reference_images`, `reference_videos`, `reference_audios`, or `task_type: "edit"|"extend"`. |
| **video-locked-camera** | `model:veo-3.1` (or `model:wan-3.0`) | ready | Veo 3.1 Lite: $0.15 (720p) · $0.25 (1080p) · $0.75 (4K); Fast: $0.30 (720p) · $0.40 (1080p); Wan 3.0: $0.284 (480p) · $0.568 (720p) | Clean studio product shots with native audio, 4K output (`veo-3.1`), or controlled motion. |
| **video-premium** | Parallel trio: `model:seedance-2.5` + `model:kling-v4` + `model:veo-3.1` | ready | ~$2.50–$4.50 total (confirm before running) | Explicit "hero" launch film takes only; pre-rank all three via Vision QA. |

### Workflows, Audio, QA & Decisioning (BeatAPI Native)

| Role | BeatAPI Reference | Status | BeatAPI Price | Use when |
|---|---|---|---|---|
| **ecommerce-video** | `workflow:ecommerce-video` | ready | $3.00 / 10s 1080p | End-to-end ecommerce product ad video from product images (`images`, `duration`, `aspect_ratio`, `language: "en"|"zh"`). |
| **video-analysis** | `workflow:video-analysis` | ready | $0.36/$1.60 per 1M tokens (standard); $0.72/$5.00 (deep) | Timestamp-aware multimodal breakdown of competitor ad videos, hooks, pacing, and visual beats (`video_url`, `prompt`). |
| **music-video** | `workflow:music-video` | ready | $0.80–$3.40 / 10s | Audio-synced performance/singing/lip-sync video (`audio_url`, `images`, `lip_sync`, `lip_ref_url`, `add_subtitle`). |
| **audio-music** | `model:suno-v6` | ready | $0.10 / call (`generate`, `extend`, `cover`, `add_instrumental`) | Custom ad background music (BGM), sonic logos, and jingles (`action`, `prompt`, `style`, `instrumental: true`). Never use for spoken voiceover TTS. |
| **creative-moderation** | `model:beat-moderation-2.0` | ready | $0.08 / 1M input tokens | Automated ad-policy safety pre-check on ad copy + up to 4 images before launch (`input`, `image_urls`). |
| **creative-scorer** | `model:jev-1.14` | ready | $0.0441 / 1M input tokens | Fast (~200ms) structured probability (`type: noul`), `choice`, `score`, and `box` checks on creative variants (`state`, `questions`, optional Base64 `assets`). |

---

## Payload Shapes (inside `POST /v1/capabilities/run`)

Every model runs through the same BeatAPI envelope:

```json
{
  "reference": "model:<id>",
  "operation": "start",
  "idempotency_key": "<unique-id-per-asset>",
  "input": {
    "model": "<id>",
    "prompt": "..."
  }
}
```

### Quick parameter cheat sheet

- **Nano Banana 2 / Pro (`nano-banana-2`, `nano-banana-pro`):**
  `model`, `prompt`, `aspect_ratio` (`1:1`, `16:9`, `9:16`, `4:5`, `3:4`, `4:3`, `3:2`, `2:3`), `resolution` (`1K`|`2K`|`4K`), `output_format` (`png`|`jpeg`), `images` (optional array of reference image URLs for fusion/editing).
- **GPT Image 2.6 (`gpt-image-2.6-sunburst`, `gpt-image-2.6-flare`, `-beta`):**
  `model`, `prompt`, `aspect_ratio` (`auto`|`1:1`|`3:2`|`2:3`|`4:3`|`3:4`|`5:4`|`4:5`), `resolution` (`1K`|`2K`|`4K`), `quality` (`low`|`medium`|`high`|`xhigh`|`max` on non-beta), `output_format` (`png`|`gif`), `images` (reference URLs).
- **Qwen Image 2.1 (`qwen-image-2.1`):**
  `model`, `prompt`, `aspect_ratio`, `resolution` (`1K`|`2K`), `background` (`opaque`|`transparent`), `output_format` (`png`|`webp`|`jpeg`), `seed`, `images`.
- **Seedream 5.5 (`seedream-5.5`):**
  `model`, `prompt`, `aspect_ratio`, `resolution` (`1K`|`1.5K`|`2K`), `images`.
- **Seedance 2.5 / 2.5 Flash / 2 / 2 Mini (`seedance-2.5`, etc.):**
  `model`, `prompt`, `aspect_ratio` (`adaptive`|`16:9`|`9:16`|`1:1`|`4:3`|`3:4`|`21:9`), `duration`, `resolution` (`480p`|`720p`|`1080p` on `seedance-2.5`; `480p`|`720p` on `seedance-2.5-flash`, `seedance-2-fast`, and `seedance-2-mini`), `generate_audio` (bool), `images` (start/end frame URLs), `reference_images`, `reference_videos`, `reference_audios`, `seed`, `task_type` (`auto`|`reference`|`edit`|`extend`, on 2.5).
- **Kling v4 / v3 (`kling-v4`, `kling-v3`):**
  `model`, `prompt`, `aspect_ratio` (`16:9`|`9:16`|`1:1`|`21:9`), `duration`, `resolution` (`720p`|`1080p` on v4; `std`|`pro` on v3), `images`, `reference_images`, `reference_videos`, `reference_audios`, `elements`, `keep_original_sound` (v4) / `sound`, `multi_shots`, `multi_prompt` (v3).
- **Veo 3.1 (`veo-3.1`):**
  `model`, `prompt`, `aspect_ratio` (`16:9`|`9:16`|`auto`), `quality` (`lite`|`fast`|`quality`), `resolution` (`720p`|`1080p`|`4K`), `images`, `reference_images`.
- **MiniMax H3 / Fast / Normal (`minimax-h3`, `minimax-h3-fast`, `minimax-h3-normal`):**
  `model`, `prompt`, `aspect_ratio`, `duration`, `resolution` (`480p`|`768p`|`1080p`|`2K`), `images`, `reference_images`, `reference_videos`, `reference_audios`.
- **Wan 3.0 / Prime (`wan-3.0`, `wan-3.0-prime`):**
  `model`, `prompt`, `aspect_ratio`, `duration`, `resolution` (`480p`|`720p`|`1080p`), `images`, `reference_videos`, `reference_audios`.
- **Suno v6 (`suno-v6`):**
  `model: "suno-v6"`, `action` (`generate`|`extend`|`cover`|`add_vocals`|`add_instrumental`|`replace_section`), `prompt`, `style`, `title`, `instrumental` (bool), `lyrics`.
- **Workflows (`workflow:ecommerce-video`, `workflow:video-analysis`, `workflow:music-video`):**
  Pass the workflow's fields directly in `input` (no `model` key required). Always run `POST /v1/capabilities/inspect` if unsure of an optional parameter.
