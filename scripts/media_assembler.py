#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Local FFmpeg Post-Production Assembler.
Synthesized from: ffmpeg-lufs-voiceover-mastering, ffmpeg-bgm-auto-duck-loop,
and shorts-safezone-ass-caption-engine.

Subcommands:
- master-audio: Two-pass EBU R128 loudnorm (-14/-16 LUFS, -1.0 dBTP) + optional BGM loop & sidechain ducking.
- concat-visuals: Concatenate mixed still images & videos with aspect scaling and xfade transitions.
- generate-ass: Generate calibrated 1080x1920 safe-zone .ass captions from SRT or JSON cues.
- mux: Combine video + mastered audio + optional subtitles (libass hard-burn or mov_text fallback).

Safety invariants:
- Non-destructive (-n): refuses to overwrite existing files.
- Windows-safe ass= filter invocation (runs with cwd=subtitle.parent using bare filename).
- Post-export ffprobe/loudnorm verification receipt on every output.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Tuple

ASPECT_DIMS: Dict[str, Tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
}

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def ensure_output_unused(out_path: Path) -> None:
    if out_path.exists():
        raise FileExistsError(
            f"Output already exists (non-destructive -n policy): {out_path}. Choose a new filename (e.g. _v2)."
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)


def run_cmd(cmd: List[str], cwd: Optional[Path] = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def ffprobe_duration(path: Path) -> float:
    res = run_cmd(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ]
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {path}: {res.stderr.strip()}")
    return float(res.stdout.strip())


def measure_loudnorm_json(path: Path, af_prefix: str, target_lufs: float, true_peak: float) -> Dict[str, str]:
    af = f"{af_prefix}loudnorm=I={target_lufs}:TP={true_peak}:LRA=7:print_format=json"
    res = run_cmd(["ffmpeg", "-hide_banner", "-i", str(path), "-af", af, "-f", "null", "-"])
    match = re.search(r"\{\s*\"input_i\".*?\}", res.stderr, re.DOTALL)
    if not match:
        raise RuntimeError(f"Failed to parse loudnorm JSON from FFmpeg output for {path}.")
    return json.loads(match.group(0))


def check_libass() -> bool:
    res = run_cmd(["ffmpeg", "-hide_banner", "-filters"])
    return bool(re.search(r"\b(ass|subtitles)\b", res.stdout))


def cmd_master_audio(args: argparse.Namespace) -> int:
    voice = Path(args.voice).resolve()
    out_path = Path(args.out).resolve()
    if not voice.is_file():
        print(json.dumps({"ok": False, "error": f"Voice file not found: {voice}"}))
        return 1
    ensure_output_unused(out_path)

    target_lufs = float(args.target_lufs)
    tp = float(args.true_peak)
    speech_prefix = "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=10:release=120,"

    with tempfile.TemporaryDirectory(prefix="vibe_audio_") as tmpdir:
        tmp = Path(tmpdir)
        pass1 = measure_loudnorm_json(voice, speech_prefix, target_lufs, tp)
        vo_master = tmp / "vo_mastered.wav"
        p2_filter = (
            f"{speech_prefix}loudnorm=I={target_lufs}:TP={tp}:LRA=7:"
            f"measured_I={pass1['input_i']}:measured_TP={pass1['input_tp']}:"
            f"measured_LRA={pass1['input_lra']}:measured_thresh={pass1['input_thresh']}:"
            f"offset={pass1['target_offset']}:linear=true"
        )
        res = run_cmd(
            ["ffmpeg", "-hide_banner", "-n", "-i", str(voice), "-af", p2_filter, "-ar", "48000", str(vo_master)]
        )
        if res.returncode != 0:
            print(json.dumps({"ok": False, "error": res.stderr[-400:]}))
            return 1

        if args.bgm:
            bgm = Path(args.bgm).resolve()
            if not bgm.is_file():
                print(json.dumps({"ok": False, "error": f"BGM file not found: {bgm}"}))
                return 1
            vo_dur = ffprobe_duration(vo_master)
            fade_len = min(2.0, vo_dur)
            fade_start = max(0.0, vo_dur - 2.0)

            bgm_input_args = ["-stream_loop", "-1", "-i", str(bgm)] if args.loop_bgm else ["-i", str(bgm)]
            if args.duck_bgm:
                fc = (
                    f"[0:a]aresample=48000,asplit=2[v_sc][v_mix];"
                    f"[1:a]aresample=48000,atrim=0:{vo_dur:.3f},asetpts=PTS-STARTPTS,"
                    f"volume=0.28,afade=t=in:st=0:d=0.6,afade=t=out:st={fade_start:.3f}:d={fade_len:.3f}[bgm_low];"
                    f"[bgm_low][v_sc]sidechaincompress=threshold=0.025:ratio=6:attack=20:release=280[bgm_duck];"
                    f"[v_mix][bgm_duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                    f"alimiter=limit=0.89:level=0[out]"
                )
            else:
                fc = (
                    f"[0:a]aresample=48000[v_mix];"
                    f"[1:a]aresample=48000,atrim=0:{vo_dur:.3f},asetpts=PTS-STARTPTS,"
                    f"volume=0.22,afade=t=in:st=0:d=0.6,afade=t=out:st={fade_start:.3f}:d={fade_len:.3f}[bgm_low];"
                    f"[v_mix][bgm_low]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                    f"alimiter=limit=0.89:level=0[out]"
                )

            mixed = tmp / "mixed.wav"
            mix_cmd = [
                "ffmpeg",
                "-hide_banner",
                "-n",
                "-i",
                str(vo_master),
                *bgm_input_args,
                "-filter_complex",
                fc,
                "-map",
                "[out]",
                "-ac",
                "2",
                "-ar",
                "48000",
                str(mixed),
            ]
            res = run_cmd(mix_cmd)
            if res.returncode != 0:
                print(json.dumps({"ok": False, "error": res.stderr[-400:]}))
                return 1

            # Final two-pass normalization on combined mix
            mix_p1 = measure_loudnorm_json(mixed, "", target_lufs, tp)
            mix_p2 = (
                f"loudnorm=I={target_lufs}:TP={tp}:LRA=7:"
                f"measured_I={mix_p1['input_i']}:measured_TP={mix_p1['input_tp']}:"
                f"measured_LRA={mix_p1['input_lra']}:measured_thresh={mix_p1['input_thresh']}:"
                f"offset={mix_p1['target_offset']}:linear=true"
            )
            res = run_cmd(
                ["ffmpeg", "-hide_banner", "-n", "-i", str(mixed), "-af", mix_p2, "-ar", "48000", str(out_path)]
            )
            if res.returncode != 0:
                print(json.dumps({"ok": False, "error": res.stderr[-400:]}))
                return 1
        else:
            shutil.copy2(vo_master, out_path)

    verify = measure_loudnorm_json(out_path, "", target_lufs, tp)
    print(
        json.dumps(
            {
                "ok": True,
                "output": str(out_path),
                "target_lufs": target_lufs,
                "measured_lufs": float(verify["input_i"]),
                "measured_true_peak_dbtp": float(verify["input_tp"]),
                "measured_lra": float(verify["input_lra"]),
                "duration_sec": round(ffprobe_duration(out_path), 3),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def cmd_concat_visuals(args: argparse.Namespace) -> int:
    inputs = [Path(p).resolve() for p in args.inputs]
    for p in inputs:
        if not p.is_file():
            print(json.dumps({"ok": False, "error": f"Input not found: {p}"}))
            return 1

    out_path = Path(args.out).resolve()
    ensure_output_unused(out_path)
    width, height = ASPECT_DIMS[args.aspect]
    fps = int(args.fps)
    xfade = float(args.xfade)

    durations: List[float] = []
    if args.durations:
        if len(args.durations) != len(inputs):
            print(json.dumps({"ok": False, "error": "--durations count must match --inputs count."}))
            return 1
        durations = [float(d) for d in args.durations]
    else:
        for p in inputs:
            durations.append(4.0 if p.suffix.lower() in IMAGE_EXTS else ffprobe_duration(p))

    with tempfile.TemporaryDirectory(prefix="vibe_vis_") as tmpdir:
        tmp = Path(tmpdir)
        normalized: List[Path] = []
        for idx, (src, dur) in enumerate(zip(inputs, durations)):
            seg = tmp / f"seg_{idx:02d}.mp4"
            vf = (
                f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                f"crop={width}:{height},fps={fps},format=yuv420p"
            )
            if src.suffix.lower() in IMAGE_EXTS:
                cmd = [
                    "ffmpeg",
                    "-hide_banner",
                    "-n",
                    "-loop",
                    "1",
                    "-t",
                    f"{dur:.3f}",
                    "-i",
                    str(src),
                    "-vf",
                    vf,
                    "-c:v",
                    "libx264",
                    "-preset",
                    "fast",
                    "-crf",
                    "19",
                    "-an",
                    str(seg),
                ]
            else:
                cmd = [
                    "ffmpeg",
                    "-hide_banner",
                    "-n",
                    "-t",
                    f"{dur:.3f}",
                    "-i",
                    str(src),
                    "-vf",
                    vf,
                    "-c:v",
                    "libx264",
                    "-preset",
                    "fast",
                    "-crf",
                    "19",
                    "-an",
                    str(seg),
                ]
            res = run_cmd(cmd)
            if res.returncode != 0:
                print(json.dumps({"ok": False, "error": res.stderr[-400:]}))
                return 1
            normalized.append(seg)

        if len(normalized) == 1:
            shutil.copy2(normalized[0], out_path)
        else:
            cmd = ["ffmpeg", "-hide_banner", "-n"]
            for seg in normalized:
                cmd.extend(["-i", str(seg)])
            fc_parts: List[str] = []
            prev_label = "[0:v]"
            elapsed = durations[0]
            for i in range(1, len(normalized)):
                out_label = f"[v{i}]" if i < len(normalized) - 1 else "[vout]"
                offset = max(0.0, elapsed - xfade)
                fc_parts.append(
                    f"{prev_label}[{i}:v]xfade=transition=fade:duration={xfade:.3f}:offset={offset:.3f}{out_label}"
                )
                elapsed = offset + durations[i]
                prev_label = out_label
            cmd.extend(
                [
                    "-filter_complex",
                    ";".join(fc_parts),
                    "-map",
                    "[vout]",
                    "-c:v",
                    "libx264",
                    "-profile:v",
                    "high",
                    "-crf",
                    "19",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(out_path),
                ]
            )
            res = run_cmd(cmd)
            if res.returncode != 0:
                print(json.dumps({"ok": False, "error": res.stderr[-400:]}))
                return 1

    print(
        json.dumps(
            {
                "ok": True,
                "output": str(out_path),
                "width": width,
                "height": height,
                "fps": fps,
                "duration_sec": round(ffprobe_duration(out_path), 3),
                "segment_count": len(inputs),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def _sec_to_ass_time(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hrs}:{mins:02d}:{secs:05.2f}"


def _parse_srt_timestamp(ts: str) -> float:
    ts = ts.strip().replace(",", ".")
    parts = ts.split(":")
    return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])


def load_cues(src: Path) -> List[Dict[str, Any]]:
    raw = src.read_text(encoding="utf-8")
    if src.suffix.lower() == ".json":
        return json.loads(raw)
    cues: List[Dict[str, Any]] = []
    blocks = re.split(r"\r?\n\r?\n", raw.strip())
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        ts_line = lines[1] if "-->" in lines[1] else lines[0]
        if "-->" not in ts_line:
            continue
        start_s, end_s = ts_line.split("-->", 1)
        text_idx = 2 if ts_line == lines[1] else 1
        text = " ".join(lines[text_idx:]).replace("\n", "\\N")
        cues.append(
            {
                "start": _parse_srt_timestamp(start_s),
                "end": _parse_srt_timestamp(end_s),
                "text": text,
                "style": "ViralPop",
            }
        )
    return cues


def cmd_generate_ass(args: argparse.Namespace) -> int:
    src = Path(args.srt).resolve()
    out_path = Path(args.out).resolve()
    if not src.is_file():
        print(json.dumps({"ok": False, "error": f"Cue file not found: {src}"}))
        return 1
    ensure_output_unused(out_path)

    play_x, play_y = ASPECT_DIMS[args.aspect]
    if args.aspect == "9:16":
        margin_l, margin_r, margin_v, font_size = 48, 190, 480, 74
    else:
        margin_l, margin_r, margin_v, font_size = 80, 80, 90, 56

    cues = load_cues(src)
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {play_x}\n"
        f"PlayResY: {play_y}\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: ViralPop,{args.font},{font_size},&H00FFFFFF,&H0000D7FF,&H00000000,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,6,2,2,{margin_l},{margin_r},{margin_v},1\n"
        f"Style: SpeakerB,{args.font},{font_size},&H00FFE680,&H00FFFFFF,&H00000000,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,6,2,2,{margin_l},{margin_r},{margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    event_lines: List[str] = []
    for cue in cues:
        start_t = _sec_to_ass_time(float(cue["start"]))
        end_t = _sec_to_ass_time(float(cue["end"]))
        style = str(cue.get("style", "ViralPop"))
        text = str(cue.get("text", "")).strip()
        event_lines.append(f"Dialogue: 0,{start_t},{end_t},{style},,0,0,0,,{text}")

    out_path.write_text(header + "\n".join(event_lines) + "\n", encoding="utf-8")
    probe = run_cmd(["ffprobe", "-v", "error", "-show_entries", "format=format_name", "-of", "json", str(out_path)])
    print(
        json.dumps(
            {
                "ok": probe.returncode == 0,
                "output": str(out_path),
                "aspect": args.aspect,
                "safe_zone_margins": {"MarginL": margin_l, "MarginR": margin_r, "MarginV": margin_v},
                "cue_count": len(event_lines),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0 if probe.returncode == 0 else 1


def cmd_mux(args: argparse.Namespace) -> int:
    video = Path(args.video).resolve()
    audio = Path(args.audio).resolve()
    out_path = Path(args.out).resolve()
    if not video.is_file() or not audio.is_file():
        print(json.dumps({"ok": False, "error": "Both --video and --audio must exist."}))
        return 1
    ensure_output_unused(out_path)

    meta_args = ["-map_metadata", "-1"] if args.strip_metadata else []
    sub_mode = "none"
    cwd: Optional[Path] = None

    if args.subtitles:
        sub_path = Path(args.subtitles).resolve()
        if not sub_path.is_file():
            print(json.dumps({"ok": False, "error": f"Subtitles not found: {sub_path}"}))
            return 1
        if check_libass():
            # Windows-safe: run inside subtitle directory with bare filename to avoid C:\ colon parse errors
            sub_mode = "hard_burn_libass"
            cwd = sub_path.parent
            cmd = [
                "ffmpeg",
                "-hide_banner",
                "-n",
                "-i",
                str(video),
                "-i",
                str(audio),
                *meta_args,
                "-vf",
                f"ass={sub_path.name}",
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:v",
                "libx264",
                "-profile:v",
                "high",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-shortest",
                "-movflags",
                "+faststart",
                str(out_path),
            ]
        else:
            sub_mode = "soft_sub_mov_text_fallback"
            cmd = [
                "ffmpeg",
                "-hide_banner",
                "-n",
                "-i",
                str(video),
                "-i",
                str(audio),
                "-i",
                str(sub_path),
                *meta_args,
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-map",
                "2:0",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-c:s",
                "mov_text",
                "-shortest",
                "-movflags",
                "+faststart",
                str(out_path),
            ]
    else:
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-n",
            "-i",
            str(video),
            "-i",
            str(audio),
            *meta_args,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-shortest",
            "-movflags",
            "+faststart",
            str(out_path),
        ]

    res = run_cmd(cmd, cwd=cwd)
    if res.returncode != 0:
        print(json.dumps({"ok": False, "error": res.stderr[-500:]}))
        return 1

    print(
        json.dumps(
            {
                "ok": True,
                "output": str(out_path),
                "subtitle_mode": sub_mode,
                "metadata_stripped": bool(args.strip_metadata),
                "duration_sec": round(ffprobe_duration(out_path), 3),
                "file_size_bytes": out_path.stat().st_size,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def main() -> int:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print(json.dumps({"ok": False, "error": "ffmpeg and ffprobe are required on PATH."}))
        return 1

    parser = argparse.ArgumentParser(description="Local FFmpeg Post-Production Assembler")
    sub = parser.add_subparsers(dest="command", required=True)

    p_aud = sub.add_parser("master-audio", help="Two-pass EBU R128 mastering + optional BGM ducking")
    p_aud.add_argument("--voice", required=True, help="Voiceover input audio path")
    p_aud.add_argument("--bgm", help="Optional background music input audio path")
    p_aud.add_argument("--out", required=True, help="Output mastered audio path")
    p_aud.add_argument("--target-lufs", type=float, default=-14.0, help="Target LUFS (-14 Shorts / -16 Podcast)")
    p_aud.add_argument("--true-peak", type=float, default=-1.0, help="True peak cap in dBTP")
    p_aud.add_argument("--duck-bgm", action="store_true", help="Enable speech-triggered sidechain ducking")
    p_aud.add_argument("--loop-bgm", action="store_true", help="Loop short BGM track to match voice length")
    p_aud.set_defaults(func=cmd_master_audio)

    p_vis = sub.add_parser("concat-visuals", help="Scale & concatenate stills/videos with xfade transitions")
    p_vis.add_argument("--inputs", nargs="+", required=True, help="Ordered image or video paths")
    p_vis.add_argument("--durations", nargs="+", type=float, help="Optional per-segment duration in seconds")
    p_vis.add_argument("--aspect", choices=list(ASPECT_DIMS.keys()), default="9:16")
    p_vis.add_argument("--fps", type=int, default=24)
    p_vis.add_argument("--xfade", type=float, default=0.4, help="Crossfade overlap seconds")
    p_vis.add_argument("--out", required=True, help="Output MP4 path")
    p_vis.set_defaults(func=cmd_concat_visuals)

    p_ass = sub.add_parser("generate-ass", help="Generate safe-zone .ass captions from SRT or JSON")
    p_ass.add_argument("--srt", required=True, help="Input .srt or .json cue file")
    p_ass.add_argument("--out", required=True, help="Output .ass path")
    p_ass.add_argument("--aspect", choices=list(ASPECT_DIMS.keys()), default="9:16")
    p_ass.add_argument("--font", default="Arial", help="Font family name")
    p_ass.set_defaults(func=cmd_generate_ass)

    p_mux = sub.add_parser("mux", help="Mux video + audio + optional subtitles with libass fallback")
    p_mux.add_argument("--video", required=True)
    p_mux.add_argument("--audio", required=True)
    p_mux.add_argument("--subtitles", help="Optional .ass subtitle path")
    p_mux.add_argument("--strip-metadata", action="store_true", help="Strip global metadata (-map_metadata -1)")
    p_mux.add_argument("--out", required=True)
    p_mux.set_defaults(func=cmd_mux)

    args = parser.parse_args()
    try:
        return args.func(args)
    except FileExistsError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
