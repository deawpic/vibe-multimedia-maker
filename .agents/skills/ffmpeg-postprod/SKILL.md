---
name: ffmpeg-postprod
description: >-
  Local broadcast-grade FFmpeg post-production: two-pass EBU R128 loudness mastering
  (-14/-16 LUFS), seamless BGM looping with sidechain auto-ducking, 9:16 safe-zone
  .ass captions with libass fallback, crossfade concat, metadata stripping, and verification.
---

# FFmpeg Post-Production Skill

Synthesized and upgraded from `ffmpeg-lufs-voiceover-mastering`, `ffmpeg-bgm-auto-duck-loop`, and `shorts-safezone-ass-caption-engine` (`antigravity-awesome-skills`), consolidated into `scripts/media_assembler.py`.

---

## 1. Non-Destructive Safety Invariants

- Never modify or overwrite source files in `raw/`.
- `scripts/media_assembler.py` enforces `-n` (no-clobber) and fails loudly if the target path already exists—increment output filenames (`output_v2.mp4`) when iterating.
- Every output is verified post-export with `ffprobe` / `loudnorm` measurement JSON before reporting completion.

---

## 2. Standard Post-Production Sequence

### Step 1: Two-Pass Audio Mastering + Optional BGM Loop & Sidechain Ducking
- **YouTube Shorts / TikTok / Reels / Ads**: `--target-lufs -14.0`
- **Stereo Podcasts / Narratives**: `--target-lufs -16.0`
- **True Peak Ceiling**: `--true-peak -1.0`

```powershell
python scripts/media_assembler.py master-audio `
  --voice outputs/<project>/raw/vo.wav `
  --bgm outputs/<project>/raw/bgm.wav `
  --loop-bgm --duck-bgm `
  --target-lufs -14.0 `
  --out outputs/<project>/final/audio_mastered.wav
```

Confirm measured integrated loudness is within `+/- 0.5 LU` of target and `measured_true_peak_dbtp <= -1.0`.

### Step 2: Concatenate Visuals (Stills / Clips) with Crossfades
```powershell
python scripts/media_assembler.py concat-visuals `
  --inputs outputs/<project>/raw/shot1.mp4 outputs/<project>/raw/shot2.png `
  --durations 5.0 4.5 `
  --aspect 9:16 --fps 24 --xfade 0.4 `
  --out outputs/<project>/final/visual_track.mp4
```

### Step 3: Generate Cross-Platform 9:16 Safe-Zone `.ass` Captions
Safe-zone math for `1080x1920` (avoids top tabs `14%`, bottom caption/handle `24%`, right action rail `17%`):
- `PlayResX=1080`, `PlayResY=1920`, `Alignment=2`
- `MarginL=48`, `MarginR=190`, `MarginV=480`
- Styles: `ViralPop` (white primary, gold `&H0000D7FF&` highlight), `SpeakerB` (cyan/gold alternate)
- Keep cues to `3-5 words` (`<= 28 chars`) and `<= 1.6s`.

```powershell
python scripts/media_assembler.py generate-ass `
  --srt outputs/<project>/raw/captions.srt `
  --aspect 9:16 `
  --out outputs/<project>/final/captions_safezone.ass
```

### Step 4: Mux Final MP4 (with Windows-Safe `libass` Burn or `mov_text` Fallback)
```powershell
python scripts/media_assembler.py mux `
  --video outputs/<project>/final/visual_track.mp4 `
  --audio outputs/<project>/final/audio_mastered.wav `
  --subtitles outputs/<project>/final/captions_safezone.ass `
  --strip-metadata `
  --out outputs/<project>/final/output.mp4
```
- If local FFmpeg includes `libass`: hard-burns `.ass` cleanly (runs inside `subtitle.parent` using bare filename so Windows `C:` colons never break FFmpeg's filter parser).
- If `libass` is absent: cleanly muxes `mov_text` soft subtitles without crashing and preserves the styled `.ass` sidecar.

### Step 5: Final Export Verification & Colab Disconnect Reminder
Run `python scripts/inspect_media.py --input outputs/<project>/final/output.mp4 --firstframe-audit` and report Verified resolution, codec, duration, file size, LUFS, and true peak. End with a clear reminder to disconnect the Google Colab runtime.

---

## 3. Known Limitations
- Cannot repair severely clipped source audio or extreme background echo; reroll TTS/audio in Phase 3A if SNR is poor.
- On clips under `3s`, EBU R128 loudness estimation may fall back from linear to dynamic normalization.
- `mov_text` soft-sub fallback drops ASS karaoke/color formatting; preserve the `.ass` sidecar for NLE import.
