#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Media Inspector & Visual/Audio QA Utility (FFmpeg / FFprobe).

Features:
- --input <file>: Reports structured metadata JSON (duration, resolution, fps, codecs, sample rate,
  integrated LUFS, true peak dBTP, silence/clipping risk).
- --extract-frames <dir>: Extracts start/middle/end PNG keyframes + 4-frame 0-3s opening hook strip.
- --firstframe-audit: Scans first 3.2s with blackdetect and silencedetect for weak opening hooks.
- --check-libass: Checks whether local FFmpeg includes ass/subtitles filter support.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
from typing import Any, Dict, List, Optional

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".gif"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def parse_fps(rate_str: str) -> Optional[float]:
    if not rate_str or rate_str == "0/0":
        return None
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        try:
            den_f = float(den)
            return round(float(num) / den_f, 3) if den_f > 0 else None
        except ValueError:
            return None
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return None


def classify_media_type(path: Path, streams: List[Dict[str, Any]]) -> str:
    ext = path.suffix.lower()
    has_video = any(s.get("codec_type") == "video" for s in streams)
    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    if ext in IMAGE_EXTS:
        return "image"
    if ext in AUDIO_EXTS or (has_audio and not has_video):
        return "audio"
    if ext in VIDEO_EXTS or has_video:
        return "video"
    return "unknown"


def probe_media(file_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_format",
        "-show_streams",
        "-of",
        "json",
        str(file_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        return {"ok": False, "error": res.stderr.strip() or "ffprobe failed"}

    data = json.loads(res.stdout)
    streams = data.get("streams", []) or []
    fmt = data.get("format", {}) or {}
    mtype = classify_media_type(file_path, streams)

    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    duration_raw = fmt.get("duration")
    duration_sec = round(float(duration_raw), 3) if duration_raw else None

    return {
        "ok": True,
        "path": str(file_path),
        "media_type": mtype,
        "file_size_bytes": file_path.stat().st_size,
        "duration_sec": duration_sec,
        "width": int(v_stream["width"]) if v_stream and v_stream.get("width") else None,
        "height": int(v_stream["height"]) if v_stream and v_stream.get("height") else None,
        "fps": parse_fps(str(v_stream.get("r_frame_rate", ""))) if v_stream else None,
        "video_codec": v_stream.get("codec_name") if v_stream else None,
        "pix_fmt": v_stream.get("pix_fmt") if v_stream else None,
        "audio_codec": a_stream.get("codec_name") if a_stream else None,
        "sample_rate": int(a_stream["sample_rate"]) if a_stream and a_stream.get("sample_rate") else None,
        "channels": int(a_stream["channels"]) if a_stream and a_stream.get("channels") else None,
    }


def measure_loudness(file_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(file_path),
        "-af",
        "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    match = re.search(r"\{\s*\"input_i\".*?\}", res.stderr, re.DOTALL)
    if not match:
        return {"lufs": None, "true_peak_dbtp": None, "lra": None, "is_silent": None, "clipping_risk": None}

    stats = json.loads(match.group(0))
    try:
        lufs = float(stats["input_i"])
    except (KeyError, ValueError):
        lufs = None
    try:
        tp = float(stats["input_tp"])
    except (KeyError, ValueError):
        tp = None
    try:
        lra = float(stats["input_lra"])
    except (KeyError, ValueError):
        lra = None

    is_silent = (lufs is None) or (lufs <= -60.0)
    clipping_risk = (tp is not None) and (tp > -0.2)
    return {
        "lufs": None if lufs is None or lufs == float("-inf") else round(lufs, 2),
        "true_peak_dbtp": None if tp is None or tp == float("-inf") else round(tp, 2),
        "lra": None if lra is None else round(lra, 2),
        "is_silent": is_silent,
        "clipping_risk": clipping_risk,
    }


def firstframe_audit(file_path: Path) -> Dict[str, Any]:
    """Scan opening 3.2s for black frames and dead-air silence."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-t",
        "3.2",
        "-i",
        str(file_path),
        "-vf",
        "blackdetect=d=0.12:pix_th=0.10",
        "-af",
        "silencedetect=noise=-35dB:d=0.25",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = res.stderr
    black_starts = [float(x) for x in re.findall(r"black_start:([0-9.]+)", log)]
    silence_starts = [float(x) for x in re.findall(r"silence_start:([0-9.]+)", log)]
    has_opening_black = any(t <= 0.1 for t in black_starts)
    has_opening_silence = any(t <= 0.1 for t in silence_starts)
    recommendation = "OK"
    if has_opening_black or has_opening_silence:
        recommendation = "Review opening dead lead-in and consider trimming with -ss before muxing."
    return {
        "black_starts": black_starts,
        "silence_starts": silence_starts,
        "has_opening_black": has_opening_black,
        "has_opening_silence": has_opening_silence,
        "recommendation": recommendation,
    }


def extract_qa_frames(file_path: Path, out_dir: Path, duration_sec: Optional[float]) -> List[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = file_path.stem
    extracted: List[str] = []

    if duration_sec and duration_sec > 0.6:
        points = [
            ("start", min(0.2, duration_sec * 0.1)),
            ("mid", duration_sec * 0.5),
            ("end", max(0.0, duration_sec - 0.3)),
        ]
    else:
        points = [("start", 0.0)]

    for label, ts in points:
        target = out_dir / f"{stem}_{label}.png"
        idx = 2
        while target.exists():
            target = out_dir / f"{stem}_{label}_v{idx}.png"
            idx += 1
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-n",
            "-ss",
            f"{ts:.3f}",
            "-i",
            str(file_path),
            "-frames:v",
            "1",
            str(target),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0 and target.is_file() and target.stat().st_size > 0:
            extracted.append(str(target))

    # 4-frame 0-3s opening hook strip
    strip_target = out_dir / f"{stem}_first3s_hook_strip.png"
    idx = 2
    while strip_target.exists():
        strip_target = out_dir / f"{stem}_first3s_hook_strip_v{idx}.png"
        idx += 1
    strip_cmd = [
        "ffmpeg",
        "-hide_banner",
        "-n",
        "-t",
        "3.0",
        "-i",
        str(file_path),
        "-vf",
        "fps=1.34,scale=270:-2,tile=4x1:padding=8:color=0x111318",
        "-frames:v",
        "1",
        str(strip_target),
    ]
    res = subprocess.run(strip_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode == 0 and strip_target.is_file() and strip_target.stat().st_size > 0:
        extracted.append(str(strip_target))

    return extracted


def check_libass_support() -> Dict[str, Any]:
    if not shutil.which("ffmpeg"):
        return {"ok": False, "libass_supported": False, "error": "ffmpeg not found on PATH"}
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-filters"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    has_ass = bool(re.search(r"\b(ass|subtitles)\b", res.stdout))
    return {"ok": True, "libass_supported": has_ass}


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect media assets for Closed-Loop Visual/Audio QA")
    parser.add_argument("--input", help="Path to image, audio, or video file")
    parser.add_argument("--extract-frames", help="Directory to write start/mid/end PNGs and 0-3s hook strip")
    parser.add_argument("--firstframe-audit", action="store_true", help="Run opening 3.2s black/silence audit")
    parser.add_argument("--check-libass", action="store_true", help="Check if local FFmpeg supports libass")
    args = parser.parse_args()

    if args.check_libass:
        info = check_libass_support()
        print(json.dumps(info, indent=2))
        return 0 if info.get("ok") else 1

    if not args.input:
        parser.print_help()
        return 1

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print(json.dumps({"ok": False, "error": "ffmpeg and ffprobe must be installed on PATH."}))
        return 1

    file_path = Path(args.input)
    if not file_path.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {file_path}"}))
        return 1

    report = probe_media(file_path)
    if not report.get("ok"):
        print(json.dumps(report, indent=2))
        return 1

    if report["media_type"] in ("audio", "video") and report.get("audio_codec"):
        report.update(measure_loudness(file_path))

    if args.firstframe_audit and report["media_type"] == "video":
        report["firstframe_audit"] = firstframe_audit(file_path)

    if args.extract_frames and report["media_type"] == "video":
        report["extracted_frames"] = extract_qa_frames(
            file_path, Path(args.extract_frames), report.get("duration_sec")
        )

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
