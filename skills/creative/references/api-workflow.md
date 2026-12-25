# API Workflow: BeatAPI Creative Engine

```
last-verified: 2026-11-26 · ttl-days: 180 · refresh: check https://beatapi.io/docs/capabilities and POST https://api.beatapi.io/v1/capabilities/inspect for contract changes
changes: 2026-11-26: verified BeatAPI unified Capability API (POST /v1/capabilities/run) and BeatAPI MCP (capabilities_run) with idempotency keys, sync vs async rules, and poll_after_seconds
```

The ONE copy of the BeatAPI calling workflow, file conventions, campaign manifest,
vision-QA mechanics, and handoff contracts. Every mode points here. Model IDs and
payloads live ONLY in `references/MODEL_REGISTRY.md`.

Load this file before the first generation of a session; you won't need it again until
something fails.

---

## 1. The BeatAPI async call pattern

Every BeatAPI image, video, audio, and workflow generation uses the same three-step
pattern: **start → poll → download**.

If BeatAPI MCP (`https://beatapi.io/mcp`) is connected, call the `capabilities_run` tool
directly with the exact same JSON body. Otherwise use `curl` against `https://api.beatapi.io`
with `Authorization: Bearer $BEATAPI_API_KEY`.

### Start

```bash
curl -sS -X POST "https://api.beatapi.io/v1/capabilities/run" \
  -H "Authorization: Bearer $BEATAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "reference": "model:nano-banana-2",
    "operation": "start",
    "idempotency_key": "spring-launch-hero-v1",
    "input": {
      "model": "nano-banana-2",
      "prompt": "...",
      "aspect_ratio": "16:9",
      "resolution": "1K"
    }
  }'
```

- Always pass a unique `idempotency_key` per asset (and preserve it when retrying) so
  network retries never double-charge.
- The response returns a `task_id`, `poll_after_seconds` (typically 5s for images, 8s for
  video, 10s for workflows), optional `typical_seconds` (`p50`/`p90`), and a `next` field
  containing the exact status call to repeat.
- Direct REST endpoints (`POST /v1/images/tasks`, `POST /v1/videos/tasks`,
  `POST /v1/ecommerce-video/tasks`, `POST /v1/music-video/tasks`,
  `POST /v1/video-analysis/tasks`, `GET /v1/tasks/{task_id}`) are also supported for
  application code.

### Poll

```bash
curl -sS -X POST "https://api.beatapi.io/v1/capabilities/run" \
  -H "Authorization: Bearer $BEATAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "reference": "model:nano-banana-2",
    "operation": "status",
    "task_id": "<returned_task_id>"
  }'
```

- Honor `poll_after_seconds` from the reply (default 5s for images, 8–10s for video).
- Stop polling when status reaches a terminal state: `succeeded`, `failed`,
  `requires_action`, or `storyboard_ready`.
- If a polling window times out, save the `task_id` in the campaign manifest and resume
  polling the same `task_id` rather than starting a duplicate task.
- **Sync vs. async capabilities:** `model:beat-moderation-2.0`, `model:jev-1.14`,
  `data:web.search`, `data:web.read`, `data:web.map`, `data:seo.*`, and `data:social.*`
  return HTTP `200` synchronously in the `start` response — do not poll them. By contrast,
  **`data:web.research`** (deep multi-step web research) and all image, video, audio, and
  `workflow:*` capabilities are **asynchronous** (`HTTP 201` / `status: "queued"` or
  `"running"`), and MUST be polled via `operation: "status"` until `succeeded` or `failed`.

### Download immediately

Download every generated asset to its local campaign path (section 3) IMMEDIATELY on
`succeeded`, before presenting anything to the user:

```bash
curl -sSL -o "{local_path}" "{output_url}"
```

If you need to upload a local reference image or video for editing/I2V, use BeatAPI's
file upload endpoint (`POST https://api.beatapi.io/v1/files`) and pass the returned URL
in `images` / `reference_images` / `reference_videos`.

### Errors

| HTTP / state | Meaning | Action |
|---|---|---|
| 401 (`missing_api_key` / `invalid_api_key`) | Key unset or invalid | Check `BEATAPI_API_KEY` (get one at `https://beatapi.io/dashboard/apikeys`); offer prompt-only mode without blocking |
| 400 (`bad_request`) | Missing or unknown field inside `input` | Run keyless `POST /v1/capabilities/inspect` on the reference, align `input` with `input_schema`, then retry |
| 404 (`not_found`) | Unknown or renamed reference | Check `suggestions` in the 404 body and run `bash scripts/verify_models.sh` |
| 429 | Rate limited | Wait `error.retry_after_seconds` (or `Retry-After` header); reduce wave size |
| `failed` | Content safety filter or transient upstream error | Check `error.retryable`; if `false`, rephrase or fix input (never loop non-retryable calls); run `model:beat-moderation-2.0` if ad safety is suspected |

### Batching

Launch independent assets in **waves of 5–8** and wait for a wave before starting the next.
For 3+ assets, write the campaign manifest FIRST (section 4) so any interruption resumes
cleanly without re-running finished assets.

---

## 2. Vision QA mechanics

(The QA policy — score every asset 1–10 silently, regenerate up to 2x below 7, never show
unexamined assets — lives in `SKILL.md`. This is the execution.)

**Images:** after download, `Read` the local file directly. Judge against `creative-kit.md`,
`VISUAL_INTELLIGENCE.md` Part 4 (anti-slop checklist), and the request spec (ratio, text
safe zone, focal point, label fidelity).

**Video:** extract first, midpoint, and near-final frames with `ffmpeg`:

```bash
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 clip.mp4)
MID=$(awk -v d="$DUR" 'BEGIN{printf "%.2f", d/2}')
ffmpeg -y -i clip.mp4 -frames:v 1 f1.png 2>/dev/null
ffmpeg -y -ss "$MID" -i clip.mp4 -frames:v 1 f2.png 2>/dev/null
ffmpeg -y -sseof -0.2 -i clip.mp4 -frames:v 1 f3.png 2>/dev/null
```

`Read` all three frames. If `ffmpeg` is absent, inspect any returned cover/thumbnail URL
(or run `workflow:video-analysis` for automated timestamped QA) and note the limitation in
one line.

**Optional ad-compliance pre-check:** for paid ads going to Meta/TikTok/Google, run
`model:beat-moderation-2.0` on the final copy + creative image before handoff.

---

## 3. File output conventions

Files-first: download and save every asset BEFORE summarizing in chat, and append one line
per asset to `./brand/assets.md`.

### Directory layout

```
creative-output/
├── explorations/<project>/          direction-1.png … direction-5.png
├── product-photos/<product>/        hero/ detail/ lifestyle/ ecommerce/ flat-lay/ edits/
├── videos/<product>/                drafts/ production/ premium/ sequence/ approved/
├── social-graphics/<campaign>/      instagram/ linkedin/ x/ tiktok/ youtube/ pinterest/
├── talking-heads/<campaign>/        presenter-pack/ generation/ audio/ approved/
├── ad-creative/<campaign>/          assets named by matrix cell ID (see ad-creative mode)
└── exports/<campaign>/              final deliverables + manifest.yaml
```

If `./campaigns/<name>/` already exists, store assets under `./campaigns/<name>/creative/`.

### Naming

```
[type]-[descriptor]-[ratio]-v[N].[ext]          general
hero-walnut-desk-16x9-v2.png
reveal-orbit-seedance-9x16-v1.mp4               video: include model shortname
MA-H2-B-9x16-v1.mp4                             ad assets: ALWAYS the matrix cell ID
```

Never overwrite earlier versions; increment `vN`.

### Logging

Append to `./brand/assets.md`:
`- [2026-11-26] [creative] creative-output/videos/acme/production/reveal-orbit-seedance-9x16-v2.mp4: production reveal, ~$0.77`

---

## 4. Campaign manifest (resume after failure)

For any batch of 3+ assets, write `creative-output/exports/<campaign>/manifest.yaml`
BEFORE starting tasks:

```yaml
campaign: spring-launch
created: 2026-11-26
brand_kit: ./brand/creative-kit.md
style_lock: ./creative-output/explorations/spring-launch/style-lock.md
assets:
  - id: hero-still
    file: product-photos/acme/hero/hero-floating-16x9-v1.png
    role: image-default
    reference: model:nano-banana-2
    task_id: task_01abc...
    prompt: "…full prompt verbatim…"
    ratio: "16:9"
    cost: 0.02
    qa_score: 8
    status: done                   # pending | generating | done | failed
  - id: MA-H2-B-9x16
    file: ad-creative/spring-launch/MA-H2-B-9x16-v1.mp4
    role: video-production
    reference: model:seedance-2.5
    status: pending
totals:
  spent: 0.02
  budget: 10.00
```

**Resume rule:** on re-entry, skip `done`, poll any `generating` `task_id` first, retry
`failed` once (if retryable), then start `pending`.

---

## 5. Handoff contracts

### Receiving a brief (from `/positioning-angles`, `/direct-response-copy`, `/paid-ads`…)

```yaml
creative_brief:
  subject: what to create
  audience: who it is for
  message: key communication point
  platform: where it ships
  style_notes: visual direction, if any
  ad_matrix: ./campaigns/<name>/ad-matrix.json
```

### Delivering (to `/content-atomizer`, `/paid-ads`, `/email-sequences`…)

```yaml
creative_delivery:
  campaign: spring-launch
  manifest: creative-output/exports/spring-launch/manifest.yaml
  assets:
    - path: creative-output/videos/acme/approved/reveal-final-16x9.mp4
      type: video
      duration: 8s
      ratio: "16:9"
      qa_score: 8
  brand_kit: ./brand/creative-kit.md
  style_locked: true
```

---

## 6. No-key fallback (prompt-only mode)

If `BEATAPI_API_KEY` is unset and BeatAPI MCP is not connected, do not block. Mention once
that `BEATAPI_API_KEY` unlocks direct generation (https://beatapi.io/dashboard/apikeys?utm_source=github&utm_medium=referral&utm_campaign=beatcmo),
then run the full creative workflow (brand kit, mode judgment, prompt construction) and
save copyable prompt + model-role + settings blocks into the campaign folder so a later
run executes them verbatim.
