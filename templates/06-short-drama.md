# Template 06: Short Drama (ละครสั้น / มินิซีรีส์ 30-90s, 9:16 หรือ 16:9)

แม่แบบสร้างละครสั้นหรือตอนเปิดมินิซีรีส์ความยาว 30-90 วินาที เน้น **Hook ปมขัดแย้ง 3 วินาทีแรก**, บทสนทนา 2 ตัวละครด้วย F5-TTS แยกสีซับไตเติล (`ViralPop` + `SpeakerB`), และจังหวะทิ้งท้ายแบบ Cliffhanger ชวนติดตามตอนต่อไป

---

## 1. Parameters & Defaults

| Field | Default | Notes |
| :--- | :--- | :--- |
| Aspect Ratio | `9:16` (`1080x1920`) | Supports `16:9` for YouTube drama |
| Duration | `30s - 90s` | Ideal pacing: 6-12 crisp shots |
| Dialogue & Voice | Dual-speaker `tts_f5_voice_clone.json` | Requires explicit consent confirmation for reference voices |
| Captions | Safe-Zone `.ass` (`ViralPop` + `SpeakerB`) | Distinct speaker colors outside mobile UI danger zones |
| Target Loudness | `-14.0 LUFS` / `-1.0 dBTP` | Dialogue-first mix with auto-ducked tension BGM |
| Minimum GPU Tier | `L4` (24GB VRAM) | `Z-Image`/`Flux` + `LTX-2 I2V` + `F5-TTS` + `Stable Audio` |

---

## 2. Ready-to-Paste Agent Prompt

```text
สร้างละครสั้น (Short Drama) โดยใช้ template 06-short-drama.md
เรื่องย่อ / ปมขัดแย้ง: [เช่น ลูกจ้างร้านกาแฟถูกกล่าวหาว่าทำแหวนหาย แต่กล้องวงจรปิดเฉลยความจริง]
สัดส่วนภาพ: [9:16 สำหรับมือถือ หรือ 16:9]
ความยาวเป้าหมาย: [เช่น 60 วินาที]
ตัวละคร A (ชื่อ / รูปลักษณ์ล็อก / ไฟล์เสียง ref_a.wav ที่ได้รับอนุญาต): [กรอกรายละเอียด]
ตัวละคร B (ชื่อ / รูปลักษณ์ล็อก / ไฟล์เสียง ref_b.wav ที่ได้รับอนุญาต): [กรอกรายละเอียด]
ฉากหลัก: [เช่น เคาน์เตอร์ร้านกาแฟยามค่ำ แสง warm tungsten ตัดเงา]
Hook เปิดเรื่อง (0-3s): [เช่น ประโยคเปิดที่สร้างปมหรือความตึงเครียดทันที]
ตอนจบ: [จบคลี่คลาย หรือ ทิ้ง Cliffhanger ต่อ EP.2]

กรุณารัน Phase 1-2 ส่ง Continuity Bible (FULL + TIGHT) + บทสนทนา + ตาราง TEEP Hook + Shot Table ให้ฉันตรวจสอบสิทธิ์เสียงและอนุมัติก่อนเริ่มเรนเดอร์
```

---

## 3. Micro-Drama 5-Beat Tension Structure

| Window | Beat | Visual Framing | Dialogue Pacing | Audio & SFX Cue |
| :--- | :--- | :--- | :--- | :--- |
| `0.0s - 3.0s` | **Cold Open Hook** | Extreme close-up or mid-action confrontation | 1 punchy line (`<= 8` words) | Sub-bass hit or sharp foley sting |
| `3.0s - 15.0s` | **Setup & Tension** | Two-shot / establishing frame | Short alternating lines | Subtle tension pad (`-18 dB`) |
| `15.0s - 35.0s` | **Confrontation** | Shot-reverse-shot (keep eye-lines matched) | Escalating rhythm | Rising low pulse + quick whoosh cuts |
| `35.0s - 50.0s` | **Twist / Reveal** | Tight close-up holding expression | Beat of silence before reveal | Half-beat silence -> riser + impact |
| `50.0s - 60.0s+` | **Payoff / Cliffhanger** | Slow push-in on final reaction | Final line or unanswered question | Dramatic chord hold or tail fade |

> **Consent & Ethics Guard**: Always confirm explicit ownership or authorization for every reference voice (`ref_a.wav`, `ref_b.wav`) and real-person likeness image before dispatching Phase 3A/3B jobs.
