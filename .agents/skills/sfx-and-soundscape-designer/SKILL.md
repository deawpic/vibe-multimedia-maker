---
name: sfx-and-soundscape-designer
description: >-
  Design cinematic ambience beds, transitions, risers, impacts, and Foley cue sheets for
  short films, dramas, documentaries, music videos, and Reels using Stable Audio Open
  and ACE-Step, with mixing levels and licensing hygiene.
---

# SFX & Soundscape Designer Skill

Synthesized and upgraded from `vibe-music-producer`: `sfx-ambience-library` and `vibe-video-producer`: `netflix-doc` cinema sound-bed cues, adapted for `workflows/aud_stable_audio_sfx.json` and `scripts/media_assembler.py`.

---

## 1. Sound Design Taxonomy (Cinema, Drama & Doc)

| Cue Category | Role | Prompt Style (`aud_stable_audio_sfx.json`) | Typical Duration |
| :--- | :--- | :--- | :--- |
| **Ambience Bed** | Ground location & space | `"quiet wooden cafe room tone, gentle distant rain on glass, seamless stereo loop"` | `15s - 30s` (looped) |
| **Tension Pad** | Sustain drama / mystery | `"dark subtle low synth drone, atmospheric suspense pad, warm analog texture"` | `15s - 30s` (looped) |
| **Sub-Bass Boom** | Cold Open / Twist impact | `"deep cinematic sub-bass boom impact, tight low end, clean tail decay, no distortion"` | `3s - 5s` |
| **Riser / Swell** | Build tension into cut/drop | `"cinematic reverse cymbal riser swell, smooth crescendo, clean stereo"` | `3s - 6s` |
| **Whoosh Transition** | Connect rapid cuts | `"soft airy cinematic whoosh transition sweep, stereo pan, subtle"` | `1s - 2s` |
| **Foley Accent** | Physical realism | `"ceramic coffee cup set gently on oak table, crisp close-mic foley"` | `1s - 3s` |
| **UI / Chat Ping** | Documentary / Reels cue | `"minimal soft glass notification chime, clean modern UI ping"` | `1s - 2s` |

Default negative prompt for `aud_stable_audio_sfx.json`:
`"low quality, distortion, clipping, vocals, harsh noise"`.

---

## 2. Cue Sheet Schema (Embed in `project_plan.md`)

| Timestamp | Cue Type | Role / Beat | Source (Workflow or Stock) | Target Level | Sync Note |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `00:00.0` | Ambience Bed | Establish cafe morning | `aud_stable_audio_sfx.json` (loop) | `-16 dB` | High-pass `120 Hz` |
| `00:03.0` | Foley / Sting | Hook reveal beat | `raw/sfx_cup_set.wav` | `-6 dB` | Peak aligned to cut |
| `00:14.2` | Riser | Lead into Twist / Chorus | `raw/sfx_riser.wav` | `-8 dB` | Peak ends on `00:15.0` cut |
| `00:15.0` | Sub-Bass Boom | Twist impact | `raw/sfx_boom.wav` | `-5 dB` | Trigger right after half-beat silence |

---

## 3. Mixing & Mastering Rules

1. **Keep Ambience Behind Lead/Dialogue**: Set ambience/tension beds at `-18 dB` to `-12 dB` beneath narration, dialogue, or music lead.
2. **Low-End Clearance**: Apply gentle high-pass filtering (`100-150 Hz`) on ambience beds so rain/traffic never muddies voices or sub-bass booms.
3. **Transition Peak Sync**: Align the peak of risers and whooshes directly to the visual cut or musical bar downbeat.
4. **Compact Prompt Tags in Music**: When embedding SFX cues inside `workflows/aud_acestep_song.json` lyrics/tags, keep tags concise (`4-6` words, e.g., `[Intro - Rain on window, warm Rhodes]`).
5. **Final Loudness Gate**: Always master and verify the combined mix via `scripts/media_assembler.py master-audio --loop-bgm --duck-bgm` (`-14.0 LUFS` for video/Reels, `-16.0 LUFS` for podcasts, `<= -1.0 dBTP`).

---

## 4. Asset & Licensing Hygiene

- For any user-supplied free SFX (e.g., CC0 public domain files placed in `raw/`), record filename, source URL, and license in `project_plan.md` without modifying the original file.
- Never claim AI-generated or downloaded audio is `"100% copyright-free"` or guarantee platform monetization approval.
