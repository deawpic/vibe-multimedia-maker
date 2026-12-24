---
name: story-hook-and-emotion-director
description: >-
  Creative direction layer combining production-axis routing, TEEP & Baader hook psychology,
  Arousal-Valence visual emotion mapping (12+ theme presets), documentary grounding ethics,
  and platform-ready SEO/caption packaging (no viral/CTR guarantees).
---

# Story, Hook & Emotion Director Skill

Synthesized and upgraded from `vibe-video-producer`: `video-router`, `creative-psychology-hooks`, `visual-emotion-engineer`, `universal-video-studio`, `netflix-doc`, and `youtube-seo-optimizer`.

---

## 1. Production Axis Lock (Intake Gate)

Before drafting shots in Phase 2, lock the primary production line and state it explicitly in `project_plan.md`:

| Axis | Best For | Primary Pipeline |
| :--- | :--- | :--- |
| **Generate** | Original cinematic films, dramas, stylized b-roll, fantasy/period scenes | Colab ComfyUI (`Flux`, `Z-Image`, `LTX-2 I2V`, `Wan 2.1`) |
| **Compose** | Kinetic caption Reels, audiograms, stat cards, explainer overlays | Stills + `media_assembler.py` safe-zone `.ass` / overlays |
| **Edit** | User-supplied footage, talking-head clips, product demos | `inspect_media.py` + `media_assembler.py` trim/duck/caption |
| **AUTO (Hybrid)** | Mixed jobs (e.g., user product photo + generated I2V + voiceover + captions) | Sequence Generate + Compose + Edit in one plan |

Never silently switch the locked primary axis mid-run—if constraints change, confirm with the user first.

---

## 2. Hook Psychology Framework (Opening 0-3 Seconds)

Design opening hooks as structured, **testable hypotheses**—never guess CTR, hook rate, or virality.

### A. TEEP Chain (Verify Cohesion)
- **Thought**: The concrete frame/question planted immediately (`"This is about me"`, `"Why did that happen?"`).
- **Emotion**: The feeling triggered by that thought (curiosity, tension, warmth, relief, surprise).
- **Expression**: Vocal tone, cut pace, and framing carrying that emotion.
- **Physiology**: Intended scroll-stop reaction (lean in, nod, pause, smile).

Flag any hook that skips straight to loud Expression without a Thought-to-Emotion chain (reads as empty clickbait).

### B. Baader 5 Hook Mechanisms & Valence/Intensity
When proposing multiple hook options (e.g., for Reels or Promo Ads), spread across mechanisms and quadrants (`positive`/`negative` x `low`/`high` intensity):

| Mechanism | Definition | Example Pattern |
| :--- | :--- | :--- |
| **Pattern interrupt** | Breaks expected feed visual or audio rhythm | Sudden macro sound/frame mismatch |
| **Open loop** | Poses tension or mystery resolved later | *"ก่อนจะรู้ความจริงจากกล้องตัวนั้น..."* |
| **Direct claim** | Specific, concrete statement | *"เปลี่ยน 3 จุดนี้ เสียงพากย์ชัดขึ้นทันที"* |
| **Identity call-out** | Names the exact viewer situation | *"ถ้าคุณตัดคลิปแนวตั้งแล้วซับชอบโดนบัง..."* |
| **Social proof lead** | Opens with an observed reaction or result | *"คอมเมนต์ถามกันเยอะมากว่าทำแสงแบบนี้ยังไง"* |

Always tag each hook with a **concrete micro-moment** (real-world situation) and run a diversity check if generating a batch.

---

## 3. Visual Emotion Mapping & Theme Presets

Define **target emotion**, **cultural context**, **lighting polarity**, and **accessible contrast** before choosing prompts:

| Category | Theme Keys | Visual Palette & Mood |
| :--- | :--- | :--- |
| **Dark Documentary & Cinema** | `crime`, `scandal`, `news`, `history`, `cinematic_noir`, `horror` | Deep obsidian `#0D0F12`, off-white text, selective crimson `#E50914`, amber, or cyan `#38BDF8` accent |
| **Modern Tech & Vertical Feeds** | `tech_neon`, `viral_shorts`, `gaming_cyber` | Vivid cyan/magenta/lime accents, high contrast, punchy readable typography |
| **Bright, Clean & Editorial** | `minimal_light`, `corporate_clean`, `education_warm` | Clean ivory/white/navy surfaces, calm hierarchy, generous negative space |
| **Lifestyle, Luxury & Creative** | `lifestyle_vlog`, `product_luxury`, `anime_vibrant` | Golden-hour warmth, champagne-gold minimalism, or saturated stylized anime |

Guardrails: Never assume color meanings are universal across cultures; avoid clutter that lowers mobile caption legibility; avoid manipulative visual tricks.

---

## 4. Documentary Grounding & Ethics Rules

- Verify every date, number, name, and quote against user-supplied facts or verified sources before writing narration.
- Never assert unverified legal/criminal guilt as absolute fact; use neutral attribution.
- Keep sensitive crime or accident topics non-graphic (silhouettes, moody architecture, redacted-style visuals, sound cues).

---

## 5. Post-Assembly Distribution & SEO Packaging

Generate only after Phase 5 outputs are verified by `inspect_media.py`:
- **3 Title Variants** (clear, curiosity-balanced, faithful to actual video content).
- **Concise Caption / Description** (lead with core value/hook inside first 2 lines).
- **3-5 Relevant Hashtags** (avoid tag spam).
- **1 Thumbnail Concept** (high-contrast focal subject, text added locally—never baked by diffusion model).
- **Chapters / Timestamps**: Emit ONLY from real `ffprobe` / verified edit timings (otherwise mark as draft placeholders).
