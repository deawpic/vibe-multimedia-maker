# -*- coding: utf-8 -*-
"""
Deterministic 5-Phase Multimedia Pipeline State Machine.
Synthesized from TeamAgents/harness/state_machine.py & schemas.py.

Enforces:
1. Atomic JSON persistence in <project_dir>/project_state.json.
2. Human-in-the-Loop Approval Gate before GPU dispatch.
3. Max 2 rerolls per asset on QA DEFECT (escalates cleanly afterward).
4. HTTP 502/504 tunnel-drop pause & resume preserving completed assets in raw/.
5. Verification Receipts tracking tool exit codes and verified artifacts.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
import json
import os
from pathlib import Path
import time
from typing import Any, Dict, List, Optional


class PipelinePhase(str, Enum):
    PREFLIGHT = "PREFLIGHT"
    PLANNING = "PLANNING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    AUDIO_GENERATION = "AUDIO_GENERATION"
    VISUAL_GENERATION = "VISUAL_GENERATION"
    QA_VERIFICATION = "QA_VERIFICATION"
    POST_PRODUCTION = "POST_PRODUCTION"
    COMPLETED = "COMPLETED"
    PAUSED_TUNNEL_DROP = "PAUSED_TUNNEL_DROP"
    ESCALATED = "ESCALATED"


class AssetStatus(str, Enum):
    PENDING = "PENDING"
    QUEUED = "QUEUED"
    DOWNLOADED = "DOWNLOADED"
    QA_MATCH = "QA_MATCH"
    QA_DEFECT = "QA_DEFECT"
    FAILED = "FAILED"


@dataclass
class VerificationReceipt:
    timestamp: float = field(default_factory=time.time)
    phase: str = ""
    tool: str = ""
    exit_code: int = 0
    verified_files: List[str] = field(default_factory=list)
    details: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> VerificationReceipt:
        return cls(
            timestamp=float(data.get("timestamp", time.time())),
            phase=str(data.get("phase", "")),
            tool=str(data.get("tool", "")),
            exit_code=int(data.get("exit_code", 0)),
            verified_files=list(data.get("verified_files", [])),
            details=str(data.get("details", "")),
        )


@dataclass
class MediaAsset:
    asset_id: str
    media_type: str  # "voice" | "music" | "sfx" | "image" | "video"
    workflow: str
    prompt: str
    seed: int = 42
    status: AssetStatus = AssetStatus.PENDING
    output_path: Optional[str] = None
    reroll_count: int = 0
    max_rerolls: int = 2
    qa_verdict: Optional[str] = None  # "MATCH" | "DEFECT" | "UNVERIFIED"
    qa_notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status.value if isinstance(self.status, AssetStatus) else str(self.status)
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> MediaAsset:
        raw_status = data.get("status", AssetStatus.PENDING.value)
        try:
            status = AssetStatus(raw_status)
        except ValueError:
            status = AssetStatus.PENDING
        return cls(
            asset_id=str(data["asset_id"]),
            media_type=str(data.get("media_type", "image")),
            workflow=str(data.get("workflow", "")),
            prompt=str(data.get("prompt", "")),
            seed=int(data.get("seed", 42)),
            status=status,
            output_path=data.get("output_path"),
            reroll_count=int(data.get("reroll_count", 0)),
            max_rerolls=int(data.get("max_rerolls", 2)),
            qa_verdict=data.get("qa_verdict"),
            qa_notes=str(data.get("qa_notes", "")),
            metadata=dict(data.get("metadata", {})),
        )


@dataclass
class ProjectState:
    project_id: str
    slug: str
    phase: PipelinePhase = PipelinePhase.PREFLIGHT
    gpu_tier: str = "T4"
    approved: bool = False
    assets: List[MediaAsset] = field(default_factory=list)
    receipts: List[VerificationReceipt] = field(default_factory=list)
    pause_reason: str = ""
    resume_phase: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "slug": self.slug,
            "phase": self.phase.value if isinstance(self.phase, PipelinePhase) else str(self.phase),
            "gpu_tier": self.gpu_tier,
            "approved": self.approved,
            "assets": [a.to_dict() for a in self.assets],
            "receipts": [r.to_dict() for r in self.receipts],
            "pause_reason": self.pause_reason,
            "resume_phase": self.resume_phase,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ProjectState:
        raw_phase = data.get("phase", PipelinePhase.PREFLIGHT.value)
        try:
            phase = PipelinePhase(raw_phase)
        except ValueError:
            phase = PipelinePhase.PREFLIGHT
        return cls(
            project_id=str(data.get("project_id", "")),
            slug=str(data.get("slug", "")),
            phase=phase,
            gpu_tier=str(data.get("gpu_tier", "T4")),
            approved=bool(data.get("approved", False)),
            assets=[MediaAsset.from_dict(a) for a in data.get("assets", [])],
            receipts=[VerificationReceipt.from_dict(r) for r in data.get("receipts", [])],
            pause_reason=str(data.get("pause_reason", "")),
            resume_phase=data.get("resume_phase"),
            created_at=float(data.get("created_at", time.time())),
            updated_at=float(data.get("updated_at", time.time())),
        )


class MultimediaStateMachine:
    """Atomic, resumable state machine guarding Colab GPU jobs and QA retries."""

    STATE_FILENAME = "project_state.json"

    def __init__(self, project_dir: Path, slug: str = "project", gpu_tier: str = "T4") -> None:
        self.project_dir = Path(project_dir)
        self.state_path = self.project_dir / self.STATE_FILENAME
        if self.state_path.is_file():
            self.state = ProjectState.from_dict(json.loads(self.state_path.read_text(encoding="utf-8")))
        else:
            ts_id = time.strftime("%Y%m%d_%H%M%S")
            self.state = ProjectState(
                project_id=f"{ts_id}_{slug}",
                slug=slug,
                phase=PipelinePhase.PREFLIGHT,
                gpu_tier=gpu_tier.upper(),
            )
            self.save()

    def save(self) -> None:
        """Persist state atomically via temp file + os.replace."""
        self.project_dir.mkdir(parents=True, exist_ok=True)
        self.state.updated_at = time.time()
        tmp_path = self.state_path.with_suffix(".json.tmp")
        tmp_path.write_text(json.dumps(self.state.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp_path, self.state_path)

    def add_receipt(
        self,
        phase: PipelinePhase,
        tool: str,
        exit_code: int,
        verified_files: Optional[List[str]] = None,
        details: str = "",
    ) -> VerificationReceipt:
        receipt = VerificationReceipt(
            phase=phase.value,
            tool=tool,
            exit_code=exit_code,
            verified_files=list(verified_files or []),
            details=details,
        )
        self.state.receipts.append(receipt)
        self.save()
        return receipt

    def add_asset(self, asset: MediaAsset) -> None:
        existing = self.get_asset(asset.asset_id)
        if existing is not None:
            raise ValueError(f"Asset '{asset.asset_id}' already exists.")
        self.state.assets.append(asset)
        self.save()

    def get_asset(self, asset_id: str) -> Optional[MediaAsset]:
        for asset in self.state.assets:
            if asset.asset_id == asset_id:
                return asset
        return None

    def submit_for_approval(self) -> PipelinePhase:
        self.state.phase = PipelinePhase.AWAITING_APPROVAL
        self.state.approved = False
        self.save()
        return self.state.phase

    def approve_plan(self) -> PipelinePhase:
        self.state.approved = True
        self.save()
        return self.state.phase

    def start_generation(self, auto_approve: bool = False) -> PipelinePhase:
        """Enforce Human-in-the-Loop approval gate before dispatching GPU jobs."""
        if auto_approve:
            self.state.approved = True
        if not self.state.approved:
            raise RuntimeError(
                "Approval Gate blocked GPU dispatch: project_plan.md is not approved. "
                "Call approve_plan() after user confirmation or pass auto_approve=True."
            )
        has_pending_audio = any(
            a.media_type in ("voice", "music", "sfx")
            and a.status not in (AssetStatus.DOWNLOADED, AssetStatus.QA_MATCH)
            for a in self.state.assets
        )
        self.state.phase = (
            PipelinePhase.AUDIO_GENERATION if has_pending_audio else PipelinePhase.VISUAL_GENERATION
        )
        self.save()
        return self.state.phase

    def mark_asset_downloaded(self, asset_id: str, output_path: str, seed: Optional[int] = None) -> MediaAsset:
        asset = self.get_asset(asset_id)
        if asset is None:
            raise KeyError(f"Unknown asset_id: {asset_id}")
        asset.status = AssetStatus.DOWNLOADED
        asset.output_path = output_path
        if seed is not None:
            asset.seed = seed
        self.save()
        return asset

    def record_qa_verdict(self, asset_id: str, verdict: str, notes: str = "") -> Dict[str, Any]:
        """Record MATCH, DEFECT, or UNVERIFIED verdict and enforce max 2 rerolls."""
        verdict_up = verdict.upper()
        if verdict_up not in ("MATCH", "DEFECT", "UNVERIFIED"):
            raise ValueError(f"Invalid QA verdict '{verdict}'. Must be MATCH, DEFECT, or UNVERIFIED.")

        asset = self.get_asset(asset_id)
        if asset is None:
            raise KeyError(f"Unknown asset_id: {asset_id}")

        asset.qa_verdict = verdict_up
        asset.qa_notes = notes

        if verdict_up == "MATCH":
            asset.status = AssetStatus.QA_MATCH
            self.save()
            return {"asset_id": asset_id, "action": "accepted", "phase": self.state.phase.value}

        if verdict_up == "UNVERIFIED":
            self.save()
            return {"asset_id": asset_id, "action": "needs_capture", "phase": self.state.phase.value}

        # DEFECT path: enforce max_rerolls (default 2)
        if asset.reroll_count >= asset.max_rerolls:
            asset.status = AssetStatus.FAILED
            self.state.phase = PipelinePhase.ESCALATED
            self.save()
            return {
                "asset_id": asset_id,
                "action": "escalated",
                "reason": f"Max rerolls ({asset.max_rerolls}) exhausted.",
                "phase": self.state.phase.value,
            }

        asset.reroll_count += 1
        asset.status = AssetStatus.QA_DEFECT
        self.save()
        return {
            "asset_id": asset_id,
            "action": "reroll_allowed",
            "reroll_count": asset.reroll_count,
            "max_rerolls": asset.max_rerolls,
            "phase": self.state.phase.value,
        }

    def pause_on_tunnel_drop(self, reason: str = "HTTP 502/504 tunnel dropped") -> PipelinePhase:
        """Preserve completed assets and record resume point on Colab tunnel drop."""
        if self.state.phase != PipelinePhase.PAUSED_TUNNEL_DROP:
            self.state.resume_phase = self.state.phase.value
        self.state.phase = PipelinePhase.PAUSED_TUNNEL_DROP
        self.state.pause_reason = reason
        self.save()
        return self.state.phase

    def resume_after_tunnel_refresh(self) -> PipelinePhase:
        target = self.state.resume_phase or PipelinePhase.VISUAL_GENERATION.value
        try:
            self.state.phase = PipelinePhase(target)
        except ValueError:
            self.state.phase = PipelinePhase.VISUAL_GENERATION
        self.state.pause_reason = ""
        self.state.resume_phase = None
        self.save()
        return self.state.phase

    def pending_assets(self, media_types: Optional[List[str]] = None) -> List[MediaAsset]:
        """Return only assets that are not yet downloaded or QA-approved."""
        out: List[MediaAsset] = []
        for asset in self.state.assets:
            if media_types and asset.media_type not in media_types:
                continue
            if asset.status not in (AssetStatus.DOWNLOADED, AssetStatus.QA_MATCH):
                out.append(asset)
        return out

    def mark_completed(self) -> PipelinePhase:
        self.state.phase = PipelinePhase.COMPLETED
        self.save()
        return self.state.phase
