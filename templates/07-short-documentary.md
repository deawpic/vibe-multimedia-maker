# Template 07: Short Documentary (สารคดีสั้น 45-120s, 16:9 หรือ 9:16)

แม่แบบสร้างสารคดีสั้นสไตล์สืบสวน/ประวัติศาสตร์/ธุรกิจ/วิทยาศาสตร์ (สังเคราะห์แนวทางจาก `netflix-doc` ของ `vibe-video-producer` ปรับให้ทำงานได้สมบูรณ์บน **Google Colab ComfyUI + Local FFmpeg**)

---

## 1. Parameters & Defaults

| Field | Default | Notes |
| :--- | :--- | :--- |
| Aspect Ratio | `16:9` (`1920x1080`) or `9:16` | Pick YouTube landscape vs Reels/Shorts vertical |
| Duration | `45s - 120s` | Concise investigative arc |
| Genres | News / Mystery / Scandal / History / Tech-Science | Non-graphic depictions only |
| Palette Themes | `crime`, `scandal`, `news`, `history` | Deep obsidian `#0D0F12` + crimson `#E50914` or cyan `#38BDF8` accent |
| Target Loudness | `-14.0 LUFS` / `-1.0 dBTP` | Narration priority + tension sound bed (`aud_stable_audio_sfx.json`) |
| Minimum GPU Tier | `L4` (24GB VRAM) | `Flux.1` moody stills + `LTX-2 I2V` atmospheric b-roll + `F5-TTS` |

---

## 2. Grounding, Fact-Checking & Ethics Rules

1. **Zero Fabricated Facts**: Never invent dates, statistics, quotes, case numbers, or source citations. Mark unverified details clearly and ask the user for source notes before locking the script.
2. **No Absolute Guilt Assertions**: When covering ongoing or disputed investigations, attribute claims neutrally (e.g., *"ตามรายงานระบุว่า..."* / *"allegedly"*).
3. **Non-Graphic Visuals**: Depict sensitive/crime topics strictly via silhouettes, atmospheric lighting, architecture, clock/document motifs, and subtle motion—never gore or graphic violence.
4. **No Fake Viral Claims**: Treat title concepts and hook angles as creative hypotheses, never guaranteed outcomes.

---

## 3. Ready-to-Paste Agent Prompt

```text
สร้างสารคดีสั้น (Short Documentary) โดยใช้ template 07-short-documentary.md
หัวข้อ/เรื่องจริง: [ระบุหัวข้อ + แหล่งข้อมูล/ข้อเท็จจริงที่ต้องการยึดเป็นหลัก]
หมวดหมู่และธีมสี: [crime / scandal / news / history / tech_science]
สัดส่วนภาพ: [16:9 หรือ 9:16]
ความยาวเป้าหมาย: [เช่น 75 วินาที]
โทนเสียงผู้บรรยาย (ref_voice.wav ที่ได้รับอนุญาต): [เช่น สุขุม น่าค้นหา จังหวะช้าชัดเจน]
ข้อความขึ้นจอ/ซับไตเติล: [TH / EN / Bilingual]

กรุณารัน Phase 1-2: ตรวจสอบข้อเท็จจริงที่อ้างอิง + สร้าง 4-Part Act Breakdown + บทบรรยายต่อเนื่องไร้ stage directions + ตารางภาพ B-Roll + แพ็กเกจ Title 3 แบบ/แนวคิด Thumbnail แล้วรอฉันอนุมัติก่อนเรนเดอร์
```

---

## 4. 4-Part Documentary Act Structure

| Part | Window | Storytelling Goal | Visual Style | Sound Bed Cue |
| :--- | :--- | :--- | :--- | :--- |
| **Cold Open** | `0% - 12%` | Present the core mystery or anomaly | Moody wide shot / macro clue silhouette | Low sub-bass drone + tick/pulse |
| **Act 1 — Context** | `12% - 35%` | Who, where, when (verified facts only) | Atmospheric archival-feel stills (`Flux`) + slow zoom | Minimalist tension bed (`-18 dB`) |
| **Act 2 — Escalation & Twist** | `35% - 75%` | Turning point, contradiction, or key finding | High-contrast lighting shift + I2V slow drift | Riser build -> brief silence -> boom |
| **Act 3 — Climax & Aftermath** | `75% - 100%` | Verified outcome and lingering question | Quiet wide closing frame, crisp negative space | Deep chord resolve + tail fade |

---

## 5. Packaging Checklist (Post-Assembly Only)

- **3 Title Variants** (curiosity/clarity balanced, grounded strictly in verified script content).
- **1 Thumbnail Concept** (high-contrast focal point, max 3-4 words overlay added locally, never baked by AI image model).
- **Chapters / Timestamps** generated ONLY from actual `ffprobe` / verified edit timings after Phase 5 assembly.
