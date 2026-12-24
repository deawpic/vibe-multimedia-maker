# Vibe Multimedia Maker — Local Agent Harness + Google Colab ComfyUI

ระบบ Agent Harness สำหรับสั่งสร้างงานมัลติมีเดียครบวงจร (ภาพนิ่ง, เพลง, เสียงประกอบ SFX, เสียงพากย์ TTS และวีดิโอ) ด้วยภาษามนุษย์หรือ Prompt Template สำเร็จรูป โดยแยก **สมองควบคุม/ตรวจ QA/ตัดต่อ FFmpeg** ไว้บนเครื่องของคุณ และส่งเฉพาะงานเรนเดอร์หนักไปรันโมเดลฟรี/โอเพนซอร์สบน **Google Colab (ComfyUI)** ผ่าน HTTPS Tunnel อย่างปลอดภัย

รองรับ AI Agent CLI/Desktop มาตรฐานเปิดทุกค่าย ได้แก่ **Antigravity (`agy`)**, **Claude Code (`claude`)**, **OpenAI Codex CLI (`codex`)** และ **OpenCode (`opencode`)**

---

## 1. สถาปัตยกรรมระบบ (System Architecture)

```mermaid
flowchart TD
    subgraph Local["Local Workstation (Low-VRAM / Laptop / Headless)"]
        User["User Prompt / templates/*.md"]
        Agent["AI Agent Client<br/>(agy / claude / codex / opencode)"]
        Rules["AGENTS.md + .agents/skills/*/SKILL.md"]
        Engine["harness/ Core Engine<br/>(State Machine, Grounding Oracle, Cache, Guardians)"]
        Client["scripts/comfy_client.py<br/>(Stdlib HTTP Polling Client)"]
        QA["scripts/inspect_media.py<br/>(FFprobe, Keyframes, Hook Audit, LUFS)"]
        FFmpeg["scripts/media_assembler.py<br/>(2-Pass Loudnorm, Ducking, Safe-Zone ASS, Mux)"]
        Output["outputs/YYYY-MM-DD_slug/final/output.mp4"]
    end

    subgraph Colab["Google Colab Cloud GPU (Free T4 / AI Pro L4 / A100)"]
        Tunnel["Cloudflare HTTPS Tunnel<br/>(cloudflared :8188)"]
        Comfy["ComfyUI Server (127.0.0.1:8188)<br/>+ ComfyUI-Manager + VHS + F5-TTS"]
        Drive["Google Drive Persistence<br/>/content/drive/MyDrive/ComfyUI_Models/"]
    end

    User --> Agent
    Rules -.-> Agent
    Agent --> Engine
    Agent --> Client
    Client -- "POST /prompt, GET /history, GET /view" --> Tunnel
    Tunnel <--> Comfy
    Drive <--> Comfy
    Tunnel -- "Downloaded Assets (raw/)" --> QA
    QA -- "MATCH / DEFECT (max 2 rerolls)" --> Agent
    QA -- "Verified Assets" --> FFmpeg
    FFmpeg --> Output
```

---

## 2. โครงสร้างโปรเจกต์ (Directory Structure)

| Path | Role |
| :--- | :--- |
| `AGENTS.md` | กฎระบบหลัก, State Machine 5 เฟส, และ Golden Production Standards 8 ข้อ |
| `README.md` | คู่มือสถาปัตยกรรมและการเริ่มต้นใช้งาน |
| `.env.example` | แม่แบบตัวแปรสภาพแวดล้อม (`COMFYUI_URL`, timeouts, GPU defaults) |
| `requirements.txt` | รายการแพ็กเกจเสริม (Core Harness รันได้ด้วย Python 3.10+ stdlib ล้วน) |
| `colab/Colab_ComfyUI_Multimedia_Server.ipynb` | Notebook ติดตั้ง ComfyUI + Mount Drive + โหลดโมเดล + เปิด Cloudflare Tunnel |
| `harness/` | Core Engine: State Machine, Grounding Oracle, Dual-Layer Cache, Mermaid/Doc/Test Guardians |
| `scripts/comfy_client.py` | CLI ตรวจสอบ Tunnel, ตรวจ Node ID, Upload ไฟล์, ส่งคิว, Poll, และดาวน์โหลดผลลัพธ์ |
| `scripts/inspect_media.py` | CLI ตรวจความยาว, ความละเอียด, LUFS, ดึง Keyframe/Hook Strip 0-3s และเช็ก `libass` |
| `scripts/media_assembler.py` | CLI มาสเตอร์เสียง `-14/-16 LUFS`, ลูป/Ducking BGM, สร้างซับ `.ass` และรวม MP4 |
| `scripts/audit_harness.py` | เครื่องมือตรวจคุณภาพแบบ Static (compile, JSON schema, ASCII/Mermaid audit, policy score) |
| `workflows/` | ComfyUI API-format JSON ทั้ง 7 งาน พร้อม `workflows/WORKFLOW_MAP.md` |
| `templates/` | Prompt Blueprint สำเร็จรูป 8 ประเภท (Short Story, Music Video, Product Ad, Podcast, Short Film, Short Drama, Short Documentary, Facebook Reels) |
| `.agents/skills/` | Agent Skills มาตรฐานเปิด 8 ทักษะที่สังเคราะห์และอัปเกรดแล้ว |
| `outputs/` | พื้นที่เก็บโปรเจกต์สื่อที่สร้าง (`raw/`, `frames/`, `final/`, `project_plan.md`) |
| `output/` | รายงาน Markdown-Native UTF-8 (Clean File Gate) |

---

## 3. ทำไมต้องใช้ Colab Notebook + HTTP Tunnel แทน SSH Shell?

| มิติเปรียบเทียบ | Colab Notebook + HTTP Tunnel (แนะนำ) | SSH Shell Tunnel (`openssh-server`) |
| :--- | :--- | :--- |
| ความปลอดภัยบัญชี (ToS) | ปลอดภัยสูง ทำงานเหมือนการใช้งาน Web UI/API ปกติ | เสี่ยงถูกระงับ GPU บนแพ็กเกจ Free และ Google AI Pro |
| การเก็บโมเดลถาวร | Mount Google Drive (`/content/drive/MyDrive/ComfyUI_Models/`) โหลดครั้งเดียวใช้ซ้ำได้ | ใช้พื้นที่เดียวกันแต่เสี่ยงหลุด ToS เมื่อมุด SSH |
| การจัดการ Custom Node | ใช้ **ComfyUI-Manager** ผ่าน HTTP พอร์ต `8188` | ต้องติดตั้งเองผ่าน SSH เสี่ยงโดนตรวจจับ |
| การติดตั้งเริ่มต้น | กด `Runtime -> Run all` ใน Notebook แล้วคัดลอก URL ใส่ `.env` | ต้องตั้งค่า key/daemon และ tunnel เพิ่มทุกเซสชัน |

---

## 4. เริ่มต้นใช้งาน (Quick Start)

### ขั้นที่ 1: เปิด Server บน Google Colab
1. อัปโหลดไฟล์ `colab/Colab_ComfyUI_Multimedia_Server.ipynb` ขึ้น Google Colab
2. เลือก GPU ที่ต้องการจาก `Runtime -> Change runtime type` (`T4` สำหรับงานฟรี/เริ่มต้น, `L4` สำหรับ Flux/ACE-Step/LTX-2, `A100` สำหรับ Wan 2.1)
3. กด `Runtime -> Run all` (ใน Cell ดาวน์โหลดโมเดล ให้ติ๊กเลือกเฉพาะโมเดลที่จะใช้)
4. คัดลอกลิงก์ `https://<random>.trycloudflare.com` ที่แสดงท้าย Cell สุดท้าย

### ขั้นที่ 2: ตั้งค่าเครื่องของคุณ (Local Machine)
1. คัดลอก `.env.example` เป็น `.env` แล้วใส่ลิงก์ Cloudflare Tunnel ลงใน `COMFYUI_URL`
2. ตรวจสอบการเชื่อมต่อและเครื่องมือในเครื่อง:

```powershell
python scripts/comfy_client.py --check
python scripts/comfy_client.py --list-workflows
python scripts/inspect_media.py --check-libass
python scripts/audit_harness.py
```

*(หมายเหตุ: สคริปต์ทั้งหมดทำงานด้วย Python 3.10+ Standard Library ไม่บังคับ `pip install` เพิ่ม เพียงมี `ffmpeg` และ `ffprobe` ใน `PATH`)*

### ขั้นที่ 3: สั่งงานด้วยภาษามนุษย์หรือ Template
- ตัวอย่างคำสั่งภาษามนุษย์: *"สร้างคลิปสั้น 9:16 ยาว 20 วินาที แนะนำกาแฟดริปเชียงใหม่ มีเสียงพากย์ไทย เพลง lo-fi เบาๆ และซับ safe-zone"*
- หรือเลือกพิมพ์เขียวจาก `templates/`:
  - `01-short-video-story.md`, `02-music-video-visualizer.md`, `03-product-promo-ad.md`, `04-podcast-audiogram.md`
  - `05-short-film.md`, `06-short-drama.md`, `07-short-documentary.md`, `08-facebook-reels.md`
- ระบบจะวางแผนใน `project_plan.md` และ **รอให้คุณยืนยันก่อน** ส่งงานเข้า GPU ทุกครั้ง เพื่อประหยัด Compute Units

---

## 5. แหล่งที่มาและการอัปเกรด Skills (Skill Provenance)

Harness นี้ออกแบบโดยสแกน คัดเลือก และปรับปรุงทักษะจากคลัง `antigravity-awesome-skills`, `TeamAgents`, `vibe-music-producer` และ `vibe-video-producer` ให้ทำงานร่วมกับ Google Colab ComfyUI และมาตรฐาน HarnessMaster อย่างครบวงจร:

| Skill ในโปรเจกต์นี้ | สังเคราะห์และปรับปรุงจาก | จุดเด่นที่ยกระดับเพิ่มเติม |
| :--- | :--- | :--- |
| `colab-comfy-bridge` | `comfyui-gateway` + `remote-gpu-trainer` + `vibe-music-producer/colab-gdrive-offload` + `vibe-video-producer/universal-video-studio` | เพิ่ม Colab ToS Guard (ห้าม SSH Tunnel), Google Drive for Desktop sync, VRAM tier routing, `--dry-run`, HTTP 502/504 pause/resume และเตือนปิด Runtime |
| `story-hook-and-emotion-director` | `vibe-video-producer`: `video-router` + `creative-psychology-hooks` + `visual-emotion-engineer` + `netflix-doc` + `youtube-seo-optimizer` | ล็อกแกนการผลิต, Hook แบบ TEEP + Baader, โทนอารมณ์สี 12+ ธีม, กฎอ้างอิงสารคดีไม่แต่งข้อเท็จจริง และแพ็กเกจ SEO ไร้คำสัญญาเกินจริง |
| `prompt-architect` | `film-crew` (`model-prompting.md`) + `vibe-video-producer` | ผสานระบบกองถ่าย 7 บทบาทกับ Theme Presets และ adapter เฉพาะโมเดล ComfyUI ทั้ง 7 ตัว |
| `songwriting-and-music-blueprint` | `vibe-music-producer`: `thai-prose-songwriter` + `universal-lyricist` + `lyrics-to-song-blueprint` | เวิร์กโฟลว์ร้อยแก้วเป็นเพลงไทย 6-9 พยางค์/วรรค + ตารางตรวจความครบถ้วน, ACE-Step metatags, สูตรห้องดนตรีและ Energy Map |
| `sfx-and-soundscape-designer` | `vibe-music-producer/sfx-ambience-library` + `vibe-video-producer/netflix-doc` | Cue Sheet สำหรับหนังสั้น/ละคร/สารคดี, Prompt สำหรับ `Stable Audio Open`, กฎระดับเสียง/High-Pass และบันทึกแหล่งที่มาลิขสิทธิ์ |
| `visual-audio-qa` | `visual-diff-gate-lite` + `youtube-shorts-originality-firstframe-audit` + `TeamAgents/qa-automation` + `vibe-video-producer/netflix-doc` + `vibe-music-producer/studio-quality-auditor` | บังคับ `MATCH`/`DEFECT`/`UNVERIFIED`, hook strip 0-3s, ตรวจวรรณยุกต์ไทย, ตรวจชื่อศิลปิน/สิทธิ์ และล็อก Reroll ไม่เกิน 2 ครั้ง |
| `ffmpeg-postprod` | `ffmpeg-lufs-voiceover-mastering` + `ffmpeg-bgm-auto-duck-loop` + `shorts-safezone-ass-caption-engine` | รวมเป็น `scripts/media_assembler.py` พร้อม Windows `ass=` filter safety, fallback `mov_text`, และ `-n` no-clobber |
| `multimedia-state-guardian` | `TeamAgents/anti-hallucination-guardian` + `TeamAgents/harness/state_machine.py` + `agent-harness-builder` | State Machine 5 เฟสแบบ Atomic JSON, Grounding Oracle ตรวจ node ID จริง, Mermaid Unicode Guardian และ Zero-Test Policy |
