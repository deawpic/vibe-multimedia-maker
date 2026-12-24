# Template 01: Short Video Story (15-30s, 9:16)

แม่แบบสร้างคลิปเล่าเรื่องแนวตั้ง (YouTube Shorts / TikTok / Reels) ความยาว 15-30 วินาที พร้อมเสียงพากย์ BGM แบบ Auto-Duck ภาพเคลื่อนไหว I2V และซับไตเติล Safe-Zone

---

## 1. Parameters & Defaults

| Field | Default | Notes |
| :--- | :--- | :--- |
| Aspect Ratio | `9:16` (`1080x1920`) | Vertical short-form feed |
| Duration | `20s` (target 15-30s) | Anchored to measured voiceover duration |
| Target Loudness | `-14.0 LUFS` / `-1.0 dBTP` | Two-pass EBU R128 via `media_assembler.py` |
| Minimum GPU Tier | `L4` (or `T4` for still slideshow) | `Z-Image` / `Flux` + `LTX-2 I2V` + `F5-TTS` |
| Subtitle Style | Safe-Zone `.ass` | `MarginL=48, MarginR=190, MarginV=480` |

---

## 2. Pipeline Flow

```mermaid
flowchart LR
    V["1. Voiceover<br/>tts_f5_voice_clone.json"] --> M["Measure Duration<br/>inspect_media.py"]
    B["2. BGM Loop<br/>aud_stable_audio_sfx.json"] --> M
    M --> I["3. Hero Stills<br/>img_z_image_turbo.json"]
    I --> L["4. Motion I2V<br/>vid_ltx2_i2v.json"]
    L --> Q["5. QA + 0-3s Hook<br/>visual-audio-qa"]
    Q --> F["6. Master & Mux<br/>media_assembler.py"]
```

---

## 3. Ready-to-Paste Agent Prompt

```text
สร้างคลิปสั้นแนวตั้ง 9:16 ยาวประมาณ 20 วินาที โดยใช้ template 01-short-video-story.md
หัวข้อ/เรื่องราว: [กรอกหัวข้อ เช่น ตำนานกาแฟดริปเชียงใหม่ตอนเช้า]
กลุ่มเป้าหมาย/น้ำเสียง: [เช่น อบอุ่น เป็นกันเอง เล่าเรื่องเหมือนเพื่อน]
เสียงพากย์อ้างอิง: [ระบุไฟล์ ref_voice.wav ที่ได้รับอนุญาต หรือขอคำยืนยันก่อนโคลน]
สไตล์ภาพ: [เช่น film grain 35mm, แสงเช้าสีทอง, ช็อตปิดใกล้แก้วกาแฟ]
โทนเพลงพื้นหลัง: [เช่น lo-fi acoustic, 85 bpm, ไม่มีเนื้อร้อง]
ซับไตเติล: สร้าง .ass safe-zone 9:16 (ใช้ fallback mov_text ถ้าไม่มี libass)

กรุณารัน Phase 1-2 ก่อน แล้วส่ง project_plan.md (Continuity Bible + Shot Table + Estimated GPU Tier) ให้ฉันอนุมัติก่อนส่งเข้า Colab GPU
```

---

## 4. Expected Shot Structure (4 Beats)

| Beat | Window | Goal | Camera Move (ONE per shot) |
| :--- | :--- | :--- | :--- |
| 1 — Hook | `0.0s - 3.0s` | Strong visual subject + curiosity question | Slow push-in |
| 2 — Context | `3.0s - 9.0s` | Setting & story setup (verbatim continuity) | Gentle pan right |
| 3 — Turn / Peak | `9.0s - 15.0s` | Key moment or visual payoff | Static close-up with rising motion |
| 4 — CTA / Outro | `15.0s - 20.0s` | Warm closing frame + clear takeaway | Slow pull-back |
