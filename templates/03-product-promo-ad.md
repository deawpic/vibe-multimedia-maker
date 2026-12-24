# Template 03: Product Promo Ad (15-20s Commercial)

แม่แบบสร้างวิดีโอโฆษณาสินค้าความยาว 15-20 วินาที เน้น **Hook 3 วินาทีแรก**, โครงสร้าง Problem -> Hero Product Reveal -> CTA, เสียงพากย์กระชับ และเสียง `-14 LUFS` พร้อมลงแพลตฟอร์ม

---

## 1. Parameters & Defaults

| Field | Default | Notes |
| :--- | :--- | :--- |
| Aspect Ratio | `9:16` (`1080x1920`) | Supports `1:1` and `16:9` |
| Duration | `15s - 20s` | Tight pacing, no dead intro |
| Product Consistency | Reference photo -> **I2V mandatory** | Never let T2V invent a different product |
| Audio Mix | F5-TTS + ducked upbeat BGM | `-14.0 LUFS` / `-1.0 dBTP` |
| First-Frame Audit | Required (`blackdetect` + `silencedetect`) | Must pass `0.0s - 3.2s` hook check |

---

## 2. Ready-to-Paste Agent Prompt

```text
สร้างวิดีโอโฆษณาสินค้าความยาว 15 วินาที โดยใช้ template 03-product-promo-ad.md
สินค้า: [ชื่อสินค้า และจุดเด่น 1-2 ข้อ]
ภาพถ่ายสินค้าจริง (Reference): [ระบุ path ไฟล์ภาพสำหรับ I2V — ถ้าไม่มีให้วางแผนจากสเปกก่อน]
กลุ่มเป้าหมาย: [เช่น คนทำงานรุ่นใหม่สายสุขภาพ]
คำกระตุ้น (CTA): [เช่น กดสั่งซื้อที่ตะกร้าด้านล่าง]
สัดส่วน: [9:16]

ห้ามใส่ข้อความ/โลโก้อ่านออกลงในภาพโมเดล ให้วางแผนเพิ่มผ่าน .ass/post-prod เท่านั้น และส่งแผน Phase 2 ให้ฉันยืนยันก่อน
```

---

## 3. Commercial Pacing Matrix

| Window | Beat | Audio Role | Visual Rule |
| :--- | :--- | :--- | :--- |
| `0.0s - 3.0s` | Hook | Bold opening question / claim | High-contrast active product frame |
| `3.0s - 7.0s` | Problem | Relatable pain point | Clean moody shot, single action |
| `7.0s - 12.0s` | Reveal / Proof | Core benefit statement | Studio hero shot (I2V slow orbit/push-in) |
| `12.0s - 16.0s` | CTA | Clear action & offer | Clean negative space for caption/CTA overlay |
