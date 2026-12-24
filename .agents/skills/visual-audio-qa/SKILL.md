---
name: visual-audio-qa
description: >-
  Closed-loop visual and audio quality assurance gate using real FFprobe/FFmpeg measurements,
  keyframe extraction, 0-3s hook audits, and strict MATCH/DEFECT/UNVERIFIED verdicts with
  a hard max 2 rerolls per asset.
---

# Visual & Audio QA Skill

Synthesized and upgraded from `visual-diff-gate-lite`, `youtube-shorts-originality-firstframe-audit` (`antigravity-awesome-skills`), `TeamAgents/anti-hallucination-guardian`, and `TeamAgents/qa-automation`.

---

## 1. The Iron Law of Visual & Audio QA

```text
NO CAPTURE OR PROBE, NO VERDICT
```

Never report an asset as "looks good", "clean", or "ready" from memory or prompt text alone. Every asset must be checked against real artifacts produced by `scripts/inspect_media.py` in the current session.

### Verdict Vocabulary (Exactly Three Values)
- **`MATCH`**: Real capture/probe exists AND agrees with the brief across every applicable check.
- **`DEFECT`**: Real capture/probe exists AND shows a named failure class + location/timestamp.
- **`UNVERIFIED`**: No valid capture or probe exists (or conditions could not be matched). Never round `UNVERIFIED` up to `MATCH`.

---

## 2. Step 1: Run Deterministic Media Inspection

### For Audio (Voiceover / Music / SFX)
```powershell
python scripts/inspect_media.py --input outputs/<project>/raw/<file.wav>
```
Check:
- `file_size_bytes > 1024` and `duration_sec > 0.5`.
- `is_silent == false` (integrated loudness > `-60 LUFS`).
- `clipping_risk == false` (`true_peak_dbtp <= -0.2 dBTP`).
- Record exact `duration_sec` as the **Timing Anchor** for Phase 3B visuals.

### For Video (I2V / T2V / Final MP4)
```powershell
python scripts/inspect_media.py --input outputs/<project>/raw/<clip.mp4> `
  --extract-frames outputs/<project>/frames `
  --firstframe-audit
```
Check:
- `firstframe_audit.has_opening_black == false` and `has_opening_silence == false` (opening `0.0s - 3.2s`).
- Inspect all extracted PNGs (`_start.png`, `_mid.png`, `_end.png`, `_first3s_hook_strip.png`) using native vision.

---

## 3. Step 2: Walk All 8 Visual Defect Classes

| # | Class | What to Check |
| :--- | :--- | :--- |
| 1 | **Missing element** | Subject, prop, or hook required by `project_plan.md` is absent |
| 2 | **Extra element** | Unwanted artifacts, extra people, stray limbs, random logos/text |
| 3 | **Geometry** | Warped hands/fingers, asymmetrical face, bent architecture, wrong aspect |
| 4 | **Color & value** | Wrong mood/lighting vs Gaffer spec, crushed blacks, low contrast |
| 5 | **Text & labels** | Garbled AI-baked text or misspelled captions; unsafe-zone collisions |
| 6 | **Alignment & spacing** | Subject cropped awkwardly or blocked by 9:16 bottom/right UI danger zones |
| 7 | **State** | Wrong pose/action, dead/blank first frame, wrong product variant |
| 8 | **Artifacts** | Flicker, morphing, seam lines, compression banding, blur smear |

---

## 4. Step 3: Self-Correction & Max 2 Rerolls Rule

1. Call `state_machine.record_qa_verdict(asset_id, verdict, notes)`.
2. If `DEFECT` and `reroll_count < 2`:
   - Switch to `prompt-architect` **Review Mode**.
   - Change **EXACTLY ONE variable** (either prompt wording, guidance/CFG, negative prompt, or seed—never five things at once).
   - Regenerate ONLY the failed asset.
3. If `reroll_count >= 2` (escalated):
   - **STOP immediately**. Do NOT keep burning Colab Compute Units.
   - Report the exact defect class, timestamp/frame path, and 2 attempted fixes concisely (< 5 lines), and ask the user whether to accept, adjust the storyboard, or switch workflow/model.

---

## 5. Thai Caption, Typography & Rights Audit

Synthesized from `vibe-video-producer/netflix-doc` and `vibe-music-producer/studio-quality-auditor`:
- **Thai Typography Check** (on extracted frames / captioned preview): Inspect Thai vowels and tone marks (`ิ ี ึ ื ุ ู ่ ้ ๊ ๋ ์`) for clipping or floating glyph errors, verify lower-third margins, and confirm captions stay inside the `9:16` safe band (`MarginL=48, MarginR=190, MarginV=480`).
- **Audio & Prompt Rights Check**: Confirm no real artist/band names leaked into music prompts, verify stereo balance and absence of clipping, verify consent confirmation for any cloned voice/likeness, and **never** emit absolute guarantees such as `"100% copyright-free"` or `"100% viral"`.

---

## 6. Honest Reporting Format

| Asset | Type | Verified Check | Verdict | Rerolls Used | Finding / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `vo_01` | Audio | `inspect_media.py` | `MATCH` | `0/2` | `18.42s`, `-18.2 LUFS`, no clipping |
| `shot_01` | Video | Frames + `firstframe-audit` | `DEFECT` | `1/2` | Class 3 Geometry: warped hand at `mid` frame |
