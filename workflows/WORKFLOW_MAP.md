# ComfyUI Workflow Map (Grounding Oracle Reference)

เอกสารนี้เป็นแหล่งความจริง (Ground Truth) สำหรับทุก `--set node_id.inputs.param=value` ที่ส่งเข้า `scripts/comfy_client.py` ห้ามคาดเดา Node ID ที่ไม่มีอยู่ในตารางนี้

---

## 1. ตาราง Workflow และ GPU Tier

| Workflow File | Media Type | Min GPU Tier | Required Custom Nodes | Model Files (in Drive) | Output |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `img_flux_schnell_fp8.json` | Still Image | L4 (24GB) | Core ComfyUI | `flux1-schnell-fp8-e4m3fn.safetensors`, `clip_l.safetensors`, `t5xxl_fp8_e4m3fn.safetensors`, `ae.safetensors` | `.png` |
| `img_z_image_turbo.json` | Fast Image | T4 (16GB) | Core ComfyUI | `z_image_turbo_bf16.safetensors`, `qwen_3_4b.safetensors`, `ae.safetensors` | `.png` |
| `aud_acestep_song.json` | Vocal / Music | L4 (24GB) | Core ComfyUI (ACE-Step) | `ace_step_v1_3.5b.safetensors` | `.wav` |
| `aud_stable_audio_sfx.json` | SFX / BGM | T4 (16GB) | Core ComfyUI (Stable Audio) | `stable_audio_open_1.0.safetensors`, `t5-base.safetensors` | `.wav` |
| `tts_f5_voice_clone.json` | Voiceover / TTS | T4 (16GB) | `ComfyUI-F5-TTS` | F5-TTS v1 + Vocos (auto-downloaded by node) | `.wav` |
| `vid_ltx2_i2v.json` | Video (I2V) | L4 (24GB) | `ComfyUI-VideoHelperSuite` | `ltx-video-2b-v0.9.5.safetensors`, `t5xxl_fp8_e4m3fn.safetensors` | `.mp4` |
| `vid_wan21_t2v.json` | Video (T2V) | A100 (40GB+) | `ComfyUI-VideoHelperSuite` | `wan2.1_t2v_14B_fp8_e4m3fn.safetensors`, `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `wan_2.1_vae.safetensors` | `.mp4` |

---

## 2. Exact `--set` Override Paths

| Workflow File | Prompt / Text | Seed | Size / Duration | Extra Controls |
| :--- | :--- | :--- | :--- | :--- |
| `img_flux_schnell_fp8.json` | `6.inputs.text` | `8.inputs.seed` | `4.inputs.width`, `4.inputs.height`, `4.inputs.batch_size` | `7.inputs.guidance`, `8.inputs.steps`, `10.inputs.filename_prefix` |
| `img_z_image_turbo.json` | `6.inputs.text`, `7.inputs.text` (neg) | `8.inputs.seed` | `4.inputs.width`, `4.inputs.height`, `4.inputs.batch_size` | `8.inputs.steps`, `10.inputs.filename_prefix` |
| `aud_acestep_song.json` | `6.inputs.tags`, `6.inputs.lyrics` | `8.inputs.seed` | `4.inputs.seconds`, `4.inputs.batch_size` | `6.inputs.lyrics_strength`, `8.inputs.steps`, `8.inputs.cfg` |
| `aud_stable_audio_sfx.json` | `6.inputs.text`, `7.inputs.text` (neg) | `8.inputs.seed` | `4.inputs.seconds`, `4.inputs.batch_size` | `8.inputs.steps`, `8.inputs.cfg`, `10.inputs.filename_prefix` |
| `tts_f5_voice_clone.json` | `1.inputs.speech` | `1.inputs.seed` | `1.inputs.speed` | `1.inputs.sample` (uploaded ref `.wav`), `10.inputs.filename_prefix` |
| `vid_ltx2_i2v.json` | `6.inputs.text`, `7.inputs.text` (neg) | `8.inputs.seed` | `5.inputs.width`, `5.inputs.height`, `5.inputs.length` | `3.inputs.image` (uploaded start frame), `10.inputs.frame_rate` |
| `vid_wan21_t2v.json` | `6.inputs.text`, `7.inputs.text` (neg) | `8.inputs.seed` | `4.inputs.width`, `4.inputs.height`, `4.inputs.length` | `8.inputs.steps`, `8.inputs.cfg`, `10.inputs.frame_rate` |

> **Note**: Always validate payloads locally with `--dry-run` before queuing on Google Colab. Keep `batch_size=1` unless explicitly approved by the user.
