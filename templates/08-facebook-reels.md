# Template 08: Facebook Reels (15-45s, 9:16 Sound-OFF Ready)

แม่แบบสร้างคลิปสั้นสำหรับ **Facebook Reels** ความยาว 15-45 วินาที ออกแบบเพื่อ **Autoplay แบบปิดเสียง** (ซับไตเติล Safe-Zone ชัดเจนตั้งแต่เฟรมแรก), ผ่านการตรวจ **0-3.2s First-Frame Hook Audit**, และวางกลยุทธ์ **TEEP Hook + Baader Hook Mechanism** อย่างเป็นระบบ

---

## 1. Parameters & Defaults

| Field | Default | Notes |
| :--- | :--- | :--- |
| Aspect Ratio | `9:16` (`1080x1920`, `24`/`30 fps`) | Full-bleed vertical master |
| Duration | `15s - 45s` | Concise pacing; loop-friendly ending optional |
| Target Loudness | `-14.0 LUFS` / `-1.0 dBTP` | Two-pass EBU R128 + auto-ducked BGM |
| Sound-OFF Readiness | Safe-Zone `.ass` mandatory | `MarginL=48, MarginR=190, MarginV=480`, `3-5` words/cue |
| First-Frame Audit | Required (`0.0s - 3.2s`) | `blackdetect` + `silencedetect` + 4-frame hook strip |
| Minimum GPU Tier | `T4` (stills + captions) / `L4` (I2V motion) | Best Compute Unit efficiency on `T4`/`L4` |

---

## 2. Ready-to-Paste Agent Prompt

```text
สร้างคลิป Facebook Reels โดยใช้ template 08-facebook-reels.md
หัวข้อ/คอนเทนต์: [เช่น 3 เคล็ดลับประหยัดไฟหน้าฝนที่ทำได้จริงวันนี้]
กลุ่มเป้าหมายและ Pain Point: [เช่น เจ้าของบ้าน/คนทำงานที่บิลค่าไฟพุ่ง]
สไตล์ภาพ/โทนอารมณ์: [bright clean minimal / warm lifestyle / punchy neon]
ความยาวเป้าหมาย: [เช่น 25 วินาที]
กลไก Hook ที่ต้องการ (เลือก 1 หรือให้เสนอ 3 แบบ): [Pattern interrupt / Open loop / Direct claim / Identity call-out / Social proof lead]
CTA ท้ายคลิป: [เช่น กดบันทึกโพสต์ หรือคอมเมนต์คำถามที่อยากรู้ต่อ]
เสียงพากย์: [ref_voice.wav ที่ได้รับอนุญาต หรือระบุว่าทำแบบข้อความ + BGM]

กรุณารัน Phase 1-2 ส่ง ตาราง Hook (TEEP + Micro-moment) + Shot Table + ข้อความซับ Safe-Zone + แพ็กเกจแคปชัน/แฮชแท็ก 3-5 คำ ให้ฉันอนุมัติก่อนส่งเข้า Colab GPU
```

---

## 3. Facebook Reels Retention & Safe-Zone Matrix

| Window | Beat | Visual & Caption Rule | Audio Role |
| :--- | :--- | :--- | :--- |
| `0.0s - 3.0s` | **Scroll-Stopper Hook** | Active frame 1 (no black fade-in!), bold 3-5 word gold/white caption in safe band | Immediate voice/SFX hook (`0.0s`, no dead silence) |
| `3.0s - 15.0s` | **Core Value / Setup** | Fast clean cuts (`2-4s`/shot), keep face/key object out of bottom 24% & right 17% UI rails | Clear narration + upbeat/clean BGM ducked underneath |
| `15.0s - 35.0s` | **Payoff / Proof** | Concrete demo frame, numbered tip rhythm | Slight energy lift (`4/5`) on key reveal |
| `Last 3-5s` | **Loop / Comment CTA** | Clean frame holding brief question/CTA; optional seamless visual loop back to frame 1 | Crisp button ending or smooth loop bridge |

---

## 4. Packaging Checklist (No Unverified Promises)

- **Caption Hook** (1-2 crisp lines matching the video's real content).
- **Hashtags**: 3-5 relevant topic tags (avoid spam stuffing).
- **Pinned Comment**: One helpful follow-up question inviting genuine discussion.
- **Note**: Hooks and captions are structured creative hypotheses—do NOT promise guaranteed views, reach, CTR, or virality.
