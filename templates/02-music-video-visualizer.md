# Template 02: Music Video Visualizer

แม่แบบสร้างเพลงเต็มรูปแบบด้วย **ACE-Step** (พร้อมโครงสร้าง `[Verse]`, `[Chorus]`, `[Bridge]`, `[Outro]`) และสร้างภาพประกอบฉากต่อฉากที่คุมความต่อเนื่องด้วย Continuity Bible

---

## 1. Parameters & Defaults

| Field | Default | Notes |
| :--- | :--- | :--- |
| Aspect Ratio | `16:9` (`1920x1080`) or `9:16` | Pick platform before Phase 2 |
| Song Duration | `30s - 90s` | Generated FIRST as timing anchor |
| Music Workflow | `workflows/aud_acestep_song.json` | Requires `L4` (24GB VRAM) |
| Visual Workflow | `img_flux_schnell_fp8.json` + `vid_ltx2_i2v.json` | Optional still visualizer for low CU budget |
| Target Loudness | `-14.0 LUFS` / `-1.0 dBTP` | Music master with gentle limiter |

---

## 2. Ready-to-Paste Agent Prompt

```text
สร้าง Music Video Visualizer โดยใช้ template 02-music-video-visualizer.md
แนวเพลงและ BPM: [เช่น dreamy synthwave, warm analog pads, 95 bpm]
ความยาวเพลง: [เช่น 45 วินาที]
อารมณ์และเรื่องราว: [เช่น ขับรถกลางฝนในกรุงเทพยามค่ำ แสงนีออนสะท้อนกระจก]
สัดส่วนภาพ: [16:9 หรือ 9:16]
เนื้อเพลง: [วางเนื้อเพลงแบบ [Verse] / [Chorus] หรือระบุ [inst] สำหรับเพลงบรรเลง]

วาง Continuity Bible + ตารางแบ่งฉากตามท่อนเพลง และรอฉันอนุมัติใน Phase 2 ก่อนเริ่มเรนเดอร์
```

---

## 3. Lyric Tag & Scene Mapping Blueprint

| Section Tag | Suggested Visual Energy | Transition |
| :--- | :--- | :--- |
| `[Intro]` | Wide establishing shot, calm atmosphere | Fade in (`0.6s`) |
| `[Verse]` | Medium narrative shots, subtle camera drift | Crossfade (`0.4s`) |
| `[Chorus]` | Dynamic color contrast, hero subject motion | Faster cuts / push-in |
| `[Bridge]` | Quiet contrast shot, macro texture or silhouette | Slow dissolve (`0.8s`) |
| `[Outro]` | Pull-back closing frame holding last note | Fade out (`1.5s`) |
