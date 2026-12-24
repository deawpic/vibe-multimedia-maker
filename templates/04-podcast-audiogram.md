# Template 04: Podcast Audiogram (Dialogue + Ducking + Safe-Zone Captions)

แม่แบบสร้างคลิป Podcast / บทสนทนาแบบสองเสียงพากย์ (F5-TTS) ที่ผ่านการมาสเตอร์เสียง **Two-Pass `-16 LUFS`**, เพลงพื้นหลังลูปเนียนพร้อม Sidechain Ducking, และซับไตเติล Safe-Zone แยกสีตามผู้พูด

---

## 1. Parameters & Defaults

| Field | Default | Notes |
| :--- | :--- | :--- |
| Aspect Ratio | `9:16` (`1080x1920`) | Split-ready vertical layout |
| Loudness Target | `-16.0 LUFS` / `-1.0 dBTP` | Broadcast stereo podcast standard |
| Music Bed | `aud_stable_audio_sfx.json` (`--loop-bgm --duck-bgm`) | Automatically ducks during speech |
| Caption Styles | `ViralPop` (Speaker A) + `SpeakerB` (Speaker B) | Calibrated safe-zone `.ass` |
| Minimum GPU Tier | `T4` (16GB VRAM) | Lowest Compute Unit footprint |

---

## 2. Ready-to-Paste Agent Prompt

```text
สร้าง Podcast Audiogram โดยใช้ template 04-podcast-audiogram.md
หัวข้อสนทนา: [เช่น วิธีใช้ AI ช่วยทีมเล็กทำงานเร็วขึ้น 2 เท่า]
ความยาวเป้าหมาย: [เช่น 30 วินาที]
ผู้พูด A / B (Reference Voices): [ระบุไฟล์เสียงที่ได้รับอนุญาตทั้งสองคน]
บรรยากาศภาพปก: [เช่น สตูดิโอพอดแคสต์โทนอุ่น ไมค์คอนเดนเซอร์ แสงนุ่ม]
โทนเพลงพื้นหลัง: [เช่น minimalist chill Rhodes loop, ไม่มีเสียงร้อง]

ให้สร้างแผนบทสนทนา + ยืนยันสิทธิ์เสียงอ้างอิง + แผนมาสเตอร์ -16 LUFS ใน Phase 2 ก่อนเริ่มเรนเดอร์
```

---

## 3. Audio Bus & Mastering Checklist

| Stage | Target / Filter | Verification Tool |
| :--- | :--- | :--- |
| Dialogue Clean | `highpass=f=80` + gentle compressor (`3:1`) | `scripts/media_assembler.py master-audio` |
| BGM Loop & Duck | `-stream_loop -1`, `0.6s` in, `2.0s` out, `sidechaincompress` | `scripts/media_assembler.py master-audio --loop-bgm --duck-bgm` |
| Integrated Loudness | `-16.0 LUFS (+/- 0.5 LU)` | `scripts/inspect_media.py --input <final.wav>` |
| True Peak | `<= -1.0 dBTP` | `scripts/inspect_media.py --input <final.wav>` |
| Captions | Dual-speaker `.ass` (`MarginL=48, MarginR=190, MarginV=480`) | `scripts/media_assembler.py generate-ass` |
