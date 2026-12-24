---
name: multimedia-state-guardian
description: >-
  Deterministic 5-phase pipeline state machine, Grounding Oracle, Verified-vs-Inferred
  evidence receipts, Mermaid Unicode Guardian, Clean File Export Gate, Red-Flag Interceptors,
  and Zero-Test Token Optimization enforcement.
---

# Multimedia State Guardian Skill

Synthesized from `TeamAgents/anti-hallucination-guardian`, `TeamAgents/harness/state_machine.py`, and HarnessMaster's `agent-harness-builder` Section 6 Master Standards.

---

## 1. Core Engine Modules (`harness/`)

| Module | Responsibility |
| :--- | :--- |
| `harness/state_machine.py` | Atomic `project_state.json`, Approval Gate, max 2 rerolls, tunnel-drop pause/resume, Verification Receipts |
| `harness/grounding_oracle.py` | Verifies ComfyUI node IDs/inputs, media file receipts, and blocks ToS/VRAM/secret/consent red flags |
| `harness/cache.py` | Tier-0 L1 LRU + L2 SQLite WAL (`zlib` level 6) cache, backoff jitter, `MAX_HEALTH_PROBES=3` |
| `harness/mermaid_guardian.py` | Prevents Thai/Non-ASCII Mermaid lexer crashes; auto-sanitizes to safe `flowchart TD/LR` |
| `harness/document_exporter.py` | Strict ASCII ban auditor, UTF-8 clean `./output/*.md` export, chat-only PDF advice |
| `harness/test_guardian.py` | Zero-Test by default, explicit opt-in trigger check, log suppression, max 2 auto-fix limit |

---

## 2. Deterministic State Machine Guards

1. **Human Approval Gate**: `start_generation()` refuses to transition into `AUDIO_GENERATION` or `VISUAL_GENERATION` unless `approved=True` (via `approve_plan()` after explicit user confirmation) or `auto_approve=True`.
2. **Tunnel-Drop Recovery**: On HTTP `502`/`504` (exit code `52` from `comfy_client.py`), call `pause_on_tunnel_drop()`, keep every `DOWNLOADED`/`QA_MATCH` asset untouched, and resume only `pending_assets()` after the user refreshes `.env`.
3. **Max 2 Reroll Circuit Breaker**: `record_qa_verdict(asset_id, "DEFECT", notes)` automatically transitions the project to `ESCALATED` once `reroll_count` reaches `2`.
4. **Atomic Persistence**: Every state write goes to `project_state.json.tmp` and swaps via `os.replace()` so crashes never corrupt state.

---

## 3. Verified vs Inferred Claims & Export Gate

- **Verified**: Directly observed from a command output, `ffprobe` JSON, or extracted PNG frame in the current session on unchanged files.
- **Inferred**: Estimated duration, unrun check, or prior memory. Explicitly label it and state why it was not verified.
- **Formatting Gate**: Before saving any report in `./output/*.md`, run `audit_document_formatting()` and `MermaidUnicodeGuardian.audit_markdown_text()`. Never include ASCII art/tables or PDF conversion instructions inside saved `.md` files.

---

## 4. Zero-Test Token Optimization Policy

- Default mode is **Implementation-Only (Zero-Test)**: do NOT create, edit, read, or run unit tests (`tests/`, `pytest`, `vitest`, `jest`, `npm test`) unless the user explicitly triggers Testing Mode (`"write test"`, `"unit test"`, `"test this"`, `"run tests"`, `"generate test suite"`).
- Default verification uses lightweight static checks:
  ```powershell
  python scripts/audit_harness.py
  ```
- When Testing Mode IS explicitly requested, target only the immediate module with log suppression flags (`pytest <path> -q --tb=short --maxfail=1`) and stop after max 2 auto-fix attempts.
