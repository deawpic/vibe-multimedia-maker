---
name: prompt-architect
description: >-
  Convert natural-language multimedia ideas into structured shot lists, Continuity Bibles,
  lyrics, voiceover scripts, and model-ready prompts for Flux, Z-Image Turbo, ACE-Step,
  Stable Audio, F5-TTS, LTX-2 I2V, and Wan 2.1 T2V.
---

# Prompt Architect Skill

Synthesized and upgraded from `film-crew` and `references/model-prompting.md` (`antigravity-awesome-skills`), extended with audio, music, and TTS adapters for ComfyUI open-weights models.

---

## 1. Operating Modes

| Mode | Trigger | Deliverable |
| :--- | :--- | :--- |
| **Plan** | New video, short, ad, song, or podcast request | `project_plan.md` with Continuity Bible, shot table, audio plan, model-ready prompts, and reroll plan |
| **Fix** | User pastes a weak or failing prompt | Max 5 specific defects + rewritten prompt (split multi-action shots into 2) |
| **Review** | QA flags a `DEFECT` frame/clip | Single targeted prompt/parameter change for the next reroll (fixed seed) |

---

## 2. The 7-Role Crew Drafting Sequence (Keep Terse)

1. **Director**: Logline, audience tone, beat timings, and `0-3s` visual hook.
2. **Production Designer (Continuity Bible)**: Locked verbatim descriptors for every recurring character, prop, product, and location (`FULL` for wide shots, `TIGHT` for close-ups).
3. **Director of Photography (DP)**: Per shot — shot size, lens (`24mm`/`35mm`/`50mm`/`85mm`), camera angle, height, and **ONE camera move**.
4. **Gaffer**: Time of day, key light direction, color temperature, practicals, contrast mood.
5. **Editor**: Shot durations anchored to measured audio (`Phase 3A`), transition type, and clip handles.
6. **Sound Designer**: Music tags/BPM, SFX cues, voiceover script, and ducking/loudness target (`-14` or `-16 LUFS`).
7. **Script Supervisor (Veto Gate)**: Rejects any shot with two actions, paraphrased continuity, abstract feelings instead of visible frames, readable on-screen text/logos, or impossible physics.

---

## 3. Universal Video & Image Rules

- **One action + one camera move per shot**. Two actions = two shots.
- **Paste Continuity Bible verbatim** across every shot. Never paraphrase character clothing, age, or product details.
- **Show, don't feel**: Replace `"dramatic"` or `"happy"` with concrete visual evidence (`"warm rim light, corners of eyes crinkled, lifting steaming cup"`).
- **No model-rendered readable text/logos**: Add captions, titles, and CTAs locally in Phase 5 (`media_assembler.py generate-ass`).
- **Real product or real person**: Always use Image-to-Video (`vid_ltx2_i2v.json`) anchored to an authorized reference image.

---

## 4. ComfyUI Model Prompt Adapters

| Model / Workflow | Prompt Format & Best Practices | Negative Prompt |
| :--- | :--- | :--- |
| **Z-Image Turbo** (`img_z_image_turbo.json`) | Direct concise visual description + aspect framing + lighting + lens (`40-80 words`) | `blurry, watermark, logo, distorted hands, extra fingers, oversaturated, text overlay` |
| **Flux.1 Schnell FP8** (`img_flux_schnell_fp8.json`) | Rich editorial prose: subject, pose, texture, lens, lighting, depth of field (`50-100 words`); guidance `3.5`, steps `4` | None (FluxGuidance workflow) |
| **LTX-Video 2B I2V** (`vid_ltx2_i2v.json`) | **Motion & camera ONLY** — do not re-describe static appearance already in start frame (`35-70 words`) | `blurry, warped hands, morphing, flicker, static frame, jitter, watermark, text` |
| **Wan 2.1 T2V 14B** (`vid_wan21_t2v.json`) | Literal chronological paragraph (`60-140 words`): shot/lens/move, verbatim subject, ONE action, location, lighting, grain | `blurry, warped hands, extra fingers, morphing, flicker, text, watermark, logo, static frame, oversaturated` |
| **ACE-Step v1** (`aud_acestep_song.json`) | `tags`: comma-separated genre, mood, instruments, vocal gender, BPM; `lyrics`: `[Intro]`, `[Verse]`, `[Chorus]`, `[Bridge]`, `[Outro]` or `[inst]` | Handled via `ConditioningZeroOut` |
| **Stable Audio Open** (`aud_stable_audio_sfx.json`) | Concrete acoustic texture, instruments, stereo field, `"seamless loop"` when looping | `low quality, distortion, clipping, vocals, harsh noise` |
| **F5-TTS** (`tts_f5_voice_clone.json`) | Clean spoken phrasing with natural punctuation/pauses; avoid raw URLs or unexpanded abbreviations; confirm consent for reference audio | N/A |

---

## 5. Companion Creative Skills & Theme Presets

Before drafting prompts in Phase 2, pair this skill with:
- **`story-hook-and-emotion-director`**: Lock the production axis (`Generate`/`Compose`/`Edit`/`AUTO`), design `0-3s` TEEP + Baader hooks, verify documentary facts, and select the Visual Emotion palette.
- **`songwriting-and-music-blueprint`**: For music videos, theme songs, or Thai prose-to-song requests (`6-9` syllables/line + Meaning Preservation table + $T_{\text{bar}} = 240/\text{BPM}$ Energy Map).
- **`sfx-and-soundscape-designer`**: For film, drama, documentary, and Reels ambience beds, risers, sub-bass booms, and cue sheets.

| Production Type | Suggested Visual Theme | Lighting & Lens Hint for Gaffer / DP |
| :--- | :--- | :--- |
| Short Documentary | `crime` / `scandal` / `news` / `history` | Obsidian `#0D0F12`, selective crimson/cyan key, `35mm-50mm` moody depth |
| Short Film / Drama | `cinematic_noir` / `lifestyle_vlog` | Warm tungsten or golden-hour rim light, soft contrast, `35mm` / `85mm` close-ups |
| Facebook Reels / Ads | `viral_shorts` / `minimal_light` / `product_luxury` | Crisp high-contrast subject, clean negative space for safe-zone captions |

---

## 6. Seed & Reroll Discipline

- Keep the **same seed** when testing a single prompt or parameter change so causality stays isolated.
- Change the seed only when keeping the prompt unchanged to explore a fresh composition.
- Always document `reroll_plan` in `project_plan.md` highlighting the single highest-risk shot.
