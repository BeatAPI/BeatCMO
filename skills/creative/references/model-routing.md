# Model Routing: BeatAPI Creative Engine

```
last-verified: 2026-11-26 · ttl-days: 60 · refresh: re-verify against skills/creative/references/MODEL_REGISTRY.md and POST https://api.beatapi.io/v1/capabilities/search
```

Role-based judgment for picking the right BeatAPI model or workflow for every visual and
audio brief. Exact payloads and prices live ONLY in `references/MODEL_REGISTRY.md`.

---

## 1. Input modality decision (i2i / i2v / t2v / workflow)

1. **Real product exists?** Start from the real photo (`images: [url]`). Never ask a
   text-to-image model to invent your packaging or logo from scratch.
   - Cleanups, background swaps, lighting restyles → `image-instruct-edit`
     (`model:gpt-image-2.6-sunburst` or `model:nano-banana-2`).
   - Multi-angle product shots or combining product + scene + talent → `image-default`
     (`model:nano-banana-2` fusion) or `image-ultra-res` (`model:kling-image-v4`).
2. **Making video?** Image-to-video (I2V) beats text-to-video (T2V) almost every time
   because you lock frame one (product fidelity, typography safe zones, brand palette)
   for $0.02 before spending on motion.
3. **Need a turnkey product ad fast?** Use `workflow:ecommerce-video` directly from
   approved product photos (`images`, `duration`, `aspect_ratio`, `language`).
4. **Studying competitor video ads before scripting?** Run `workflow:video-analysis` on
   the downloaded clip URL to extract exact hook timing, cut cadence, and visual beats.

---

## 2. Job → Role → BeatAPI Model

| Job | Role | BeatAPI Reference | Why this route |
|---|---|---|---|
| Everyday stills, moodboards, reference fusion | `image-default` | `model:nano-banana-2` | Fast, reliable fusion with `images[]`, $0.02 (1K) to $0.04 (4K) |
| Hero stills, landing page headers | `image-premium-4k` | `model:nano-banana-pro` | Highest 4K detail and lighting fidelity |
| Complex prompts, strict photo edits, animated GIFs | `image-complex-prompt` / `image-instruct-edit` | `model:gpt-image-2.6-sunburst` (drafts: `gpt-image-2.6-flare` / `-beta`) | Best prompt adherence, packaging fidelity, native `output_format: "gif"` |
| Dense typography, bilingual EN/ZH graphics, transparent PNGs | `image-text-render` | `model:qwen-image-2.1` | Clean text rendering + `background: "transparent"` at $0.01 (1K) |
| Editorial / lifestyle photography batches | `image-editorial` | `model:seedream-5.5` | Natural skin/lighting aesthetics at $0.014 (1K) |
| Ultra-high-res 8K billboards | `image-ultra-res` | `model:kling-image-v4` | Native 2K/4K/8K with `elements` support |
| Motion drafts (3–5 camera/energy variants) | `video-draft` | `model:seedance-2-mini` or `model:minimax-h3-normal` | ~$0.14 per 8s clip; test direction cheaply |
| UGC / handheld social video ads with audio | `video-ugc` | `model:seedance-2.5-flash` | Native audio (`generate_audio: true`), natural handheld energy |
| Polished brand spots & multi-shot video | `video-production` | `model:seedance-2.5` or `model:kling-v4` / `model:kling-v3` | Cinematic motion, native audio, multi-shot / edit / extend |
| Character/product/audio consistency across shots | `video-reference` | `model:seedance-2.5` or `model:minimax-h3` | Accepts `reference_images`, `reference_videos`, `reference_audios` |
| Locked-off studio product shots / 4K video | `video-locked-camera` | `model:veo-3.1` or `model:wan-3.0` | Clean studio physics, native audio, Veo 3.1 up to 4K |
| Turnkey product video ad | `ecommerce-video` | `workflow:ecommerce-video` | Product images straight to finished 1080p ecommerce ad |
| Ad background music, sonic logo, jingle | `audio-music` | `model:suno-v6` | Instrumental or vocal tracks at $0.10/call |
| Audio-synced performance / lip-sync video | `music-video` | `workflow:music-video` | Supports `audio_url`, `lip_sync`, `lip_ref_url`, `add_subtitle` |
| Ad compliance pre-check (text + images) | `creative-moderation` | `model:beat-moderation-2.0` | Flags policy risks before launching paid spend |
| Fast variant scoring / object localization | `creative-scorer` | `model:jev-1.14` | ~200ms structured `noul` (probability) / `choice` / `score` / `box` answers |

---

## 3. Style capsules (consistency across models)

Lock a reusable 3–5 line style capsule in `style-lock.md` once the user picks a direction:
palette (hex + color names), lighting anchor, era/aesthetic anchor, camera/lens feel, and
negative guardrails. Prepend the active capsule to every prompt across image and video
roles, and pass the winning still as `images[]` / `reference_images[]` to preserve identity.

---

## 4. Moodboarding and variants

1. **Grid:** generate 4–8 genuinely distinct directions on `image-default` (`model:nano-banana-2`,
   ~$0.08–$0.16 total at 1K).
2. **Pick:** pre-rank with one-line vibe + risk per option; user selects or merges.
3. **Lock:** write the winner into `style-lock.md`.
4. **Variants of the winner only:** change ONE variable per round (lighting, angle, prop,
   or framing) and feed the winner back via `images[]` (or fixed `seed` on models that
   expose `seed`, such as `qwen-image-2.1`, `seedance-2.5`, `minimax-h3-normal`).

---

## 5. Platform / use-case map

| Use case | Default BeatAPI route | Output shape |
|---|---|---|
| UGC ad (TikTok/Reels/Meta) | `video-ugc` (`model:seedance-2.5-flash`) + HyperFrames captions | 9:16, hook <2s, native audio |
| Polished brand spot | `video-production` (`model:seedance-2.5` or `model:kling-v4`) | 16:9 or 9:16, cinematic pacing |
| Ecommerce product video | `ecommerce-video` (`workflow:ecommerce-video`) or `image-instruct-edit` → `video-locked-camera` | 9:16 or 1:1, crisp product fidelity |
| Product detail / e-comm still | `image-instruct-edit` (`model:gpt-image-2.6-sunburst` / `model:nano-banana-2`) | Real product photo preserved |
| Social graphic with text | `image-text-render` (`model:qwen-image-2.1`) or HTML overlay | Platform ratio, legible on phone |
| Hero / launch | `image-premium-4k` (`model:nano-banana-pro`) + `video-premium` trio | Pre-ranked takes, confirm >=$2 |
| Moodboard / direction | `image-default` (`model:nano-banana-2`) 4–8 grid | Under $0.20 total |

---

## 6. Speech, voiceover & native audio guidance

- **Default path (all inside BeatAPI):** prefer native-audio video models (`model:seedance-2.5`,
  `model:seedance-2.5-flash`, `model:kling-v4`, `model:veo-3.1`, `model:minimax-h3`) plus
  `model:suno-v6` for BGM/jingles and `workflow:music-video` (`lip_sync: true`) for
  audio-driven lip-sync clips.
- **When a dedicated voice-cloning tool is needed:** BeatAPI's audio catalog currently
  focuses on music (`suno-v6`) and native video audio rather than standalone custom voice
  cloning. If a campaign strictly requires a cloned brand narrator across dozens of
  episodes, record a real human voiceover or use the user's preferred external TTS tool,
  then upload the audio file via `POST https://api.beatapi.io/v1/files` and feed its URL
  into `reference_audios` or `workflow:music-video`.
