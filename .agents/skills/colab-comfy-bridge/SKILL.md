---
name: colab-comfy-bridge
description: >-
  Safely connect, health-check, validate workflows, dispatch remote ComfyUI jobs,
  handle tunnel drops, and conserve Compute Units on Google Colab (Free T4 / AI Pro L4 / A100).
---

# Colab ComfyUI Bridge Skill

Synthesized and upgraded from `comfyui-gateway` and `remote-gpu-trainer` (`antigravity-awesome-skills`), tailored for Google Colab ephemeral sessions via Cloudflare HTTPS API Tunnel.

---

## 1. Non-Negotiable Safety & ToS Guardrails

1. **No SSH Tunneling on Free / Google AI Pro**: NEVER install `openssh-server`, `sshd`, `cloudflared access tcp`, or `ngrok tcp` on Colab. Use the HTTP API tunnel (`cloudflared tunnel --url http://127.0.0.1:8188`), Google Drive persistence, and **ComfyUI-Manager** for safe remote setup.
2. **Secret & URL Isolation**: Keep `COMFYUI_URL` strictly in `.env` (git-ignored). Never hardcode `*.trycloudflare.com` URLs into tracked files or logs.
3. **Compute Unit Conservation**:
   - Lock `batch_size=1` during drafting/QA.
   - Require explicit Phase 2 confirmation before dispatching any GPU job.
   - Require explicit sign-off before running `A100`-tier models (`vid_wan21_t2v.json`).
   - Remind the user to **disconnect the Colab runtime** immediately after Phase 5 completes.
4. **No Phantom Nodes**: Always cross-check `workflows/WORKFLOW_MAP.md` and run `--dry-run` before sending a new or modified workflow payload.

---

## 2. Standard Execution Flow

### Step 1: Pre-Flight Health Check (Max 3 Probes)
```powershell
python scripts/comfy_client.py --check
```
- Exit `0`: Record `gpu_name`, `gpu_tier` (`T4` / `L4` / `A100`), and `vram_free_gb`.
- Exit `2`: Stop immediately and ask the user to start `colab/Colab_ComfyUI_Multimedia_Server.ipynb` and refresh `COMFYUI_URL` in `.env`.

### Step 2: Route Workflow to Available GPU Tier

| Detected Tier | VRAM | Safe Workflows | Blocked Without Upgrade |
| :--- | :--- | :--- | :--- |
| `T4` | ~15-16 GB | `img_z_image_turbo`, `aud_stable_audio_sfx`, `tts_f5_voice_clone` | `flux`, `ace_step`, `ltx2`, `wan21` |
| `L4` | ~22-24 GB | All `T4` + `img_flux_schnell_fp8`, `aud_acestep_song`, `vid_ltx2_i2v` | `wan21` (`14B`) |
| `A100` | 40-80 GB | All 7 workflows including `vid_wan21_t2v` | None (still confirm cost) |

### Step 3: Upload Reference Inputs (If I2V or Voice Clone)
```powershell
python scripts/comfy_client.py --upload outputs/<project>/raw/start_frame.png
```
Pass the returned server filename via `--set "3.inputs.image=<name>"` (for `vid_ltx2_i2v.json`) or `--set "1.inputs.sample=<name>"` (for `tts_f5_voice_clone.json`).

### Step 4: Validate Locally (`--dry-run`) Then Dispatch
```powershell
python scripts/comfy_client.py --workflow workflows/img_z_image_turbo.json `
  --set "6.inputs.text=..." `
  --set "8.inputs.seed=42" `
  --dry-run

python scripts/comfy_client.py --workflow workflows/img_z_image_turbo.json `
  --set "6.inputs.text=..." `
  --set "8.inputs.seed=42" `
  --out-dir outputs/<project>/raw
```

---

## 3. Tunnel Drop & Error Recovery Protocol

| Exit Code / Symptom | Meaning | Required Action |
| :--- | :--- | :--- |
| `2` | Unreachable / placeholder URL | Prompt user to start Colab & update `.env` |
| `52` (HTTP `502`/`504`) | Cloudflare tunnel dropped | Call `state_machine.pause_on_tunnel_drop()`, keep all files in `raw/`, ask user for refreshed `COMFYUI_URL`, resume only `pending_assets()` |
| `124` | Polling timed out | Warn user job may still be rendering on Colab; do not blindly resubmit |
| `1` | Schema / node / `batch_size` guard | Inspect JSON error output and fix `--set` override path |

---

## 4. Google Drive Large-Asset Sync & Offload Note

Synthesized from `vibe-music-producer/colab-gdrive-offload` and `vibe-video-producer/universal-video-studio`:
- Recommend installing **Google Drive for Desktop** on the local machine so large custom models, reference videos, and finished heavy renders sync smoothly through `/content/drive/MyDrive/ComfyUI_Models/` (and optional bridge folders) without re-uploading across ephemeral Colab sessions.
- Both **Cloudflare HTTP API Tunnel (`:8188`)** and **Google Drive watch-folder sync** are ToS-safe alternatives to SSH tunneling on Free / Google AI Pro Colab.

---

## 5. What Was Improved vs Upstream Skills
- Replaced generic SSH/rental assumptions in `remote-gpu-trainer` with Colab ToS-safe HTTP tunneling + Google Drive persistence.
- Turned `comfyui-gateway` design contracts into a runnable zero-dependency stdlib client (`scripts/comfy_client.py`) with `--dry-run`, Grounding Oracle validation, exponential backoff, and non-destructive downloads.
