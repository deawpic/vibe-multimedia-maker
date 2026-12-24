# Template 05: Short Film (หนังสั้น 1-3 นาที, 16:9 / 2.39:1)

แม่แบบสร้างหนังสั้นระดับภาพยนตร์ความยาว 1-3 นาที เน้นโครงสร้าง 3 องก์ (3-Act Structure), **Continuity Bible** ที่ล็อกรูปลักษณ์ตัวละครและฉากข้ามทุกช็อต, แผนภาพอารมณ์สี/แสง (`Visual Emotion Brief`), และดนตรีประกอบที่คำนวณตามจังหวะห้องดนตรี (`Energy Map`)

---

## 1. Parameters & Defaults

| Field | Default | Notes |
| :--- | :--- | :--- |
| Aspect Ratio | `16:9` (`1920x1080`) | Optional `2.39:1` letterbox styling in post-prod |
| Duration | `60s - 180s` | Split into 10-20 short shots (`4-8s` per clip) |
| Target Loudness | `-14.0 LUFS` / `-1.0 dBTP` | Two-pass EBU R128 via `scripts/media_assembler.py` |
| Minimum GPU Tier | `L4` (Best ROI) / `A100` | `L4`: `Flux.1` + `LTX-2 I2V` + `ACE-Step` / `Stable Audio`; `A100`: `Wan 2.1 T2V` (ต้องขออนุมัติ) |
| Primary Skills | `prompt-architect`, `story-hook-and-emotion-director`, `songwriting-and-music-blueprint`, `sfx-and-soundscape-designer` | Full crew planning + emotional & sonic pacing |

---

## 2. 3-Act Production Pipeline

```mermaid
flowchart LR
    B["1. Brief & Visual Emotion<br/>Axis Lock + Color Mood"] --> C["2. Continuity Bible<br/>& Score Energy Map"]
    C --> A["3. Audio First (Phase 3A)<br/>Dialogue / Score / SFX (.wav)"]
    A --> V["4. Keyframes & Motion<br/>Flux/Z-Image + LTX-2/Wan"]
    V --> Q["5. Closed-Loop QA<br/>8 Defect Classes + Hook"]
    Q --> M["6. Cinema Master & Mux<br/>-14 LUFS + Crossfade + Subs"]
```

---

## 3. Ready-to-Paste Agent Prompt

```text
สร้างหนังสั้น (Short Film) โดยใช้ template 05-short-film.md
ชื่อเรื่อง / Logline: [เช่น เช้าวันสุดท้ายของร้านหนังสือเก่าในเชียงใหม่]
แนวหนังและอารมณ์ (Genre & Mood): [เช่น nostalgic indie drama, warm melancholy, film grain 35mm]
ความยาวเป้าหมาย: [เช่น 90 วินาที]
สัดส่วนภาพ: [16:9 หรือ 16:9 พร้อมขอบ 2.39:1]
ตัวละครหลัก (ถ้ามีรูปอ้างอิงให้ระบุ path): [อายุ, เสื้อผ้า, ทรงผม, บุคลิกสำหรับล็อกใน Continuity Bible]
สถานที่หลักและช่วงเวลา: [เช่น ร้านหนังสือไม้สักช่วงแสงเย็นสีทอง 17:00 น.]
เสียงพากย์ / บทสนทนา: [ระบุบท หรือ "ไม่มีบทพูด เล่าด้วยภาพและดนตรี"]
ดนตรีประกอบและ BPM: [เช่น minimalist piano & warm cello, 76 bpm, [inst]]
ระดับ GPU บน Colab: [L4 หรือ A100 — ถ้าระบุ A100 ให้รอฉันยืนยันก่อน]

กรุณารัน Phase 1-2 ก่อน แล้วส่ง project_plan.md (Visual Emotion Brief + Continuity Bible + Energy Map + Shot Table + Reroll Plan) ให้ฉันอนุมัติก่อนส่งงานเข้า Colab GPU
```

---

## 4. 3-Act Beat & Pacing Matrix

| Act / Beat | Window | Narrative Role | Camera Move (ONE per shot) | Audio & SFX Cue |
| :--- | :--- | :--- | :--- | :--- |
| **Act 1 — Opening Image** | `0% - 10%` | Establish world, mood, visual hook | Slow push-in wide shot | Ambience bed (`-16 dB`) + soft motif |
| **Act 1 — Inciting Incident** | `10% - 25%` | Problem or turning event appears | Medium shot, subtle pan right | Foley accent + light tension pulse |
| **Act 2 — Escalation** | `25% - 55%` | Character attempts action / obstacle | Over-shoulder or tracking shot | Music energy `3/5` -> `4/5` |
| **Act 2 — Midpoint / Turn** | `55% - 75%` | Key revelation or emotional shift | Tight close-up, static hold | Music drop / half-beat silence + riser |
| **Act 3 — Climax** | `75% - 90%` | Peak emotional or physical moment | Slow dolly / dramatic push-in | Score energy `5/5` + sub-bass impact |
| **Act 3 — Resolution** | `90% - 100%` | Closing image mirroring opening | Slow pull-back wide shot | Fade out (`1.5s - 2.0s`) + room tone |

> **Rule of Consistency**: Generate ONE hero still per recurring character/location first, then feed it into `vid_ltx2_i2v.json` for every shot where they appear so faces and outfits stay consistent.
