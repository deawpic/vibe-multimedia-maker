# -*- coding: utf-8 -*-
"""
Multimedia Grounding Oracle & Red-Flag Interceptor.
Synthesized from HarnessMaster grounding_oracle.py + TeamAgents anti-hallucination-guardian.

Validates:
1. ComfyUI workflow node IDs & input keys before queuing (prevents phantom nodes).
2. Local generated media file receipts (exists & non-empty).
3. Red flags: Colab SSH ToS risks, VRAM tier mismatch, batch_size > 1, hardcoded tunnel URLs/keys,
   voice cloning / likeness consent, and absolute certainty guarantees.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any, Dict, List

SSH_TOS_PATTERNS = [
    re.compile(r"\bopenssh[-_ ]?server\b", re.IGNORECASE),
    re.compile(r"\bcloudflared\s+access\s+tcp\b", re.IGNORECASE),
    re.compile(r"\bngrok\s+tcp\b", re.IGNORECASE),
    re.compile(r"\bssh[-_ ]?tunnel\b", re.IGNORECASE),
    re.compile(r"\bsshd\b", re.IGNORECASE),
]

SECRET_OR_TUNNEL_PATTERNS = [
    re.compile(r"https?://[a-z0-9-]+\.trycloudflare\.com", re.IGNORECASE),
    re.compile(r"\bhf_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
]

ABSOLUTE_GUARANTEE_PATTERNS = [
    re.compile(r"การันตี(?:ผล|คุณภาพ)?\s*(?:100%)?", re.IGNORECASE),
    re.compile(r"ไม่มีทาง(?:ผิดพลาด|ล้มเหลว|เพี้ยน|บั๊ก)", re.IGNORECASE),
    re.compile(r"\b100%\s*(?:guaranteed|perfect|flawless)\b", re.IGNORECASE),
]

CONSENT_SENSITIVE_PATTERNS = [
    re.compile(r"\bvoice\s*clon(?:e|ing)\b", re.IGNORECASE),
    re.compile(r"\bf5[-_ ]?tts\b", re.IGNORECASE),
    re.compile(r"โคลน(?:เสียง|หน้า|ใบหน้า)", re.IGNORECASE),
    re.compile(r"\bdeepfake\b", re.IGNORECASE),
]

GPU_TIER_VRAM_GB: Dict[str, int] = {
    "T4": 16,
    "L4": 24,
    "A100": 40,
}

MODEL_MIN_GPU_TIER: Dict[str, str] = {
    "z_image": "T4",
    "z-image": "T4",
    "stable_audio": "T4",
    "stable-audio": "T4",
    "f5_tts": "T4",
    "f5-tts": "T4",
    "flux": "L4",
    "ace_step": "L4",
    "acestep": "L4",
    "ltx": "L4",
    "wan21": "A100",
    "wan2.1": "A100",
    "wan_2.1": "A100",
    "hunyuan": "A100",
}

CONSENT_MARKERS = ("consent_confirmed", "authorized", "own_voice", "ยินยอมแล้ว", "เสียงของตัวเอง")


class MultimediaGroundingOracle:
    """Deterministic verifier for ComfyUI graphs, media receipts, and safety guardrails."""

    @staticmethod
    def verify_workflow_set_overrides(
        workflow_path: Path,
        overrides: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Verify every 'node_id.inputs.param' override exists in the actual workflow JSON."""
        path = Path(workflow_path)
        if not path.is_file():
            return {
                "passed": False,
                "errors": [f"Workflow file not found: {path}"],
                "checked": 0,
            }

        try:
            graph = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return {
                "passed": False,
                "errors": [f"Invalid workflow JSON '{path}': {exc}"],
                "checked": 0,
            }

        if not isinstance(graph, dict):
            return {
                "passed": False,
                "errors": ["Workflow JSON root must be an object mapping node IDs to definitions."],
                "checked": 0,
            }

        errors: List[str] = []
        for target_path in overrides:
            parts = target_path.split(".")
            if len(parts) != 3 or parts[1] != "inputs":
                errors.append(
                    f"Invalid override syntax '{target_path}'. Expected '<node_id>.inputs.<param>'."
                )
                continue
            node_id, _, param = parts
            if node_id not in graph:
                errors.append(
                    f"Phantom node ID '{node_id}' not found in '{path.name}'. "
                    f"Available: {sorted(graph.keys())}"
                )
                continue
            node_inputs = graph[node_id].get("inputs")
            if not isinstance(node_inputs, dict) or param not in node_inputs:
                avail = sorted(node_inputs.keys()) if isinstance(node_inputs, dict) else []
                errors.append(
                    f"Unknown input '{param}' on node '{node_id}' ({graph[node_id].get('class_type')}) "
                    f"in '{path.name}'. Available: {avail}"
                )

        return {
            "passed": len(errors) == 0,
            "errors": errors,
            "checked": len(overrides),
            "workflow": path.name,
        }

    @staticmethod
    def verify_media_receipt(file_path: Path, min_bytes: int = 1024) -> Dict[str, Any]:
        """Verify a generated media artifact exists on disk and meets minimum byte size."""
        path = Path(file_path)
        if not path.exists() or not path.is_file():
            return {
                "passed": False,
                "exists": False,
                "size_bytes": 0,
                "path": str(path),
                "reason": "File does not exist on disk.",
            }
        size = path.stat().st_size
        passed = size >= min_bytes
        return {
            "passed": passed,
            "exists": True,
            "size_bytes": size,
            "path": str(path),
            "reason": "OK" if passed else f"File too small ({size} < {min_bytes} bytes).",
        }

    @classmethod
    def check_red_flags(
        cls,
        prompt_or_plan: str,
        gpu_tier: str = "T4",
        batch_size: int = 1,
        model_name: str = "",
        consent_confirmed: bool = False,
    ) -> Dict[str, Any]:
        """Inspect prompts, plans, and job parameters for safety/ToS/cost red flags."""
        blockers: List[Dict[str, str]] = []
        warnings: List[Dict[str, str]] = []

        # 1. Colab SSH ToS guard
        for pat in SSH_TOS_PATTERNS:
            m = pat.search(prompt_or_plan)
            if m:
                blockers.append(
                    {
                        "code": "COLAB_TOS_SSH_BAN",
                        "detail": (
                            f"Detected '{m.group(0)}'. SSH tunneling on Free / Google AI Pro Colab "
                            "risks account/GPU suspension. Use Cloudflare HTTP API Tunnel (:8188) + Drive instead."
                        ),
                    }
                )
                break

        # 2. Hardcoded ephemeral tunnel URL or secret leak guard
        for pat in SECRET_OR_TUNNEL_PATTERNS:
            m = pat.search(prompt_or_plan)
            if m:
                blockers.append(
                    {
                        "code": "SECRET_OR_TUNNEL_LEAK",
                        "detail": (
                            f"Detected hardcoded tunnel URL or secret token pattern ('{m.group(0)[:24]}...'). "
                            "Store COMFYUI_URL and tokens strictly in git-ignored .env."
                        ),
                    }
                )
                break

        # 3. Compute Unit Guard: batch_size > 1
        if batch_size > 1:
            warnings.append(
                {
                    "code": "BATCH_SIZE_GUARD",
                    "detail": (
                        f"batch_size={batch_size} exceeds safe drafting default (1). "
                        "Explicit user sign-off is required to avoid wasting Colab Compute Units."
                    ),
                }
            )

        # 4. VRAM / GPU Tier Compatibility Guard
        tier_upper = gpu_tier.upper()
        tier_vram = GPU_TIER_VRAM_GB.get(tier_upper, 16)
        combined_model = f"{model_name} {prompt_or_plan}".lower()
        for key, min_tier in MODEL_MIN_GPU_TIER.items():
            if key in combined_model:
                req_vram = GPU_TIER_VRAM_GB[min_tier]
                if tier_vram < req_vram:
                    blockers.append(
                        {
                            "code": "VRAM_TIER_MISMATCH",
                            "detail": (
                                f"Model matching '{key}' requires at least {min_tier} ({req_vram}GB VRAM), "
                                f"but current tier is {tier_upper} ({tier_vram}GB VRAM)."
                            ),
                        }
                    )
                    break

        # 5. Voice cloning / likeness consent guard
        has_consent_text = any(marker in prompt_or_plan.lower() for marker in CONSENT_MARKERS)
        if not (consent_confirmed or has_consent_text):
            for pat in CONSENT_SENSITIVE_PATTERNS:
                if pat.search(prompt_or_plan):
                    warnings.append(
                        {
                            "code": "CONSENT_REQUIRED",
                            "detail": (
                                "Voice cloning or real-person likeness detected. Confirm explicit "
                                "ownership or consent before queuing generation."
                            ),
                        }
                    )
                    break

        # 6. Anti-Sycophancy / Absolute certainty guard
        for pat in ABSOLUTE_GUARANTEE_PATTERNS:
            m = pat.search(prompt_or_plan)
            if m:
                warnings.append(
                    {
                        "code": "ABSOLUTE_GUARANTEE",
                        "detail": (
                            f"Phrase '{m.group(0)}' overpromises certainty for stochastic AI generation. "
                            "Frame expectations honestly with a reroll plan."
                        ),
                    }
                )
                break

        return {
            "passed": len(blockers) == 0,
            "blockers": blockers,
            "warnings": warnings,
        }
