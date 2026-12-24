#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComfyUI Remote Bridge CLI Client (Pure Python 3.10+ Stdlib).

Features:
- Built-in .env parser (no python-dotenv required).
- --check: GET /system_stats health check (5s default) with GPU tier detection & caching.
- --list-workflows: Lists workflows in workflows/*.json with node counts.
- --upload <file>: Uploads reference image/audio via POST /upload/image (multipart/form-data).
- --workflow <path> --set "6.inputs.text=..." --out-dir <dir> [--dry-run]:
  Validates node/input paths via MultimediaGroundingOracle, preserves JSON types,
  locks batch_size <= 1 unless --allow-batch, queues POST /prompt, polls GET /history/{id},
  handles HTTP 429/503 with exponential backoff, exits 52 on HTTP 502/504 tunnel drop,
  and downloads media non-destructively via GET /view.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Optional, Tuple
import urllib.error
import urllib.parse
import urllib.request
import uuid

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from harness.cache import DualLayerCache, MAX_HEALTH_PROBES, exponential_backoff_delay
from harness.grounding_oracle import MultimediaGroundingOracle

WORKFLOWS_DIR = REPO_ROOT / "workflows"
ENV_FILE = REPO_ROOT / ".env"

EXIT_OK = 0
EXIT_BAD_INPUT = 1
EXIT_UNREACHABLE = 2
EXIT_TUNNEL_DROP = 52
EXIT_TIMEOUT = 124


def load_dotenv_file(env_path: Path = ENV_FILE) -> Dict[str, str]:
    """Minimal stdlib .env parser; never overrides explicit process env vars."""
    loaded: Dict[str, str] = {}
    if not env_path.is_file():
        return loaded
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            loaded[key] = value
            os.environ.setdefault(key, value)
    return loaded


def resolve_comfy_url(cli_url: Optional[str]) -> str:
    load_dotenv_file()
    url = (cli_url or os.environ.get("COMFYUI_URL", "")).strip().rstrip("/")
    return url


def classify_gpu_tier(device_name: str, vram_total_bytes: int) -> str:
    name_up = (device_name or "").upper()
    vram_gb = vram_total_bytes / (1024 ** 3) if vram_total_bytes > 0 else 0.0
    if "A100" in name_up or "H100" in name_up or vram_gb >= 36:
        return "A100"
    if "L4" in name_up or "A10" in name_up or vram_gb >= 20:
        return "L4"
    if "T4" in name_up or "V100" in name_up or vram_gb >= 12:
        return "T4"
    return "CPU/OTHER"


def parse_typed_value(raw: str) -> Any:
    """Preserve numeric and boolean types when applying --set overrides."""
    low = raw.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low == "null" or low == "none":
        return None
    if raw.startswith(("[", "{")) and raw.endswith(("]", "}")):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
    try:
        if "." not in raw and "e" not in low:
            return int(raw)
        return float(raw)
    except ValueError:
        return raw


def parse_set_args(items: List[str]) -> Tuple[Dict[str, Any], Optional[str]]:
    overrides: Dict[str, Any] = {}
    for entry in items:
        if "=" not in entry:
            return {}, f"Invalid --set argument '{entry}'. Expected 'node_id.inputs.param=value'."
        path_key, raw_val = entry.split("=", 1)
        path_key = path_key.strip()
        if not path_key:
            return {}, f"Empty target key in --set '{entry}'."
        overrides[path_key] = parse_typed_value(raw_val)
    return overrides, None


def http_request_json(
    url: str,
    method: str = "GET",
    payload: Optional[Dict[str, Any]] = None,
    timeout: float = 15.0,
) -> Tuple[int, Optional[Dict[str, Any]], str]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Accept": "application/json", "User-Agent": "vibe-multimedia-maker/1.0"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            try:
                return resp.status, json.loads(body), ""
            except json.JSONDecodeError:
                return resp.status, None, f"Non-JSON response: {body[:200]}"
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        return exc.code, None, f"HTTP {exc.code}: {body[:300]}"
    except urllib.error.URLError as exc:
        return 0, None, f"URL error: {exc.reason}"
    except TimeoutError:
        return 0, None, f"Request timed out after {timeout}s"


def upload_multipart_file(base_url: str, file_path: Path, timeout: float = 60.0) -> Tuple[int, Optional[Dict[str, Any]], str]:
    boundary = f"----VibeBoundary{uuid.uuid4().hex}"
    mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    file_bytes = file_path.read_bytes()

    parts = [
        f"--{boundary}\r\n".encode("utf-8"),
        f'Content-Disposition: form-data; name="overwrite"\r\n\r\nfalse\r\n'.encode("utf-8"),
        f"--{boundary}\r\n".encode("utf-8"),
        (
            f'Content-Disposition: form-data; name="image"; filename="{file_path.name}"\r\n'
            f"Content-Type: {mime_type}\r\n\r\n"
        ).encode("utf-8"),
        file_bytes,
        f"\r\n--{boundary}--\r\n".encode("utf-8"),
    ]
    body = b"".join(parts)
    headers = {
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Content-Length": str(len(body)),
        "User-Agent": "vibe-multimedia-maker/1.0",
    }
    req = urllib.request.Request(f"{base_url}/upload/image", data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(text), ""
    except urllib.error.HTTPError as exc:
        err_text = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        return exc.code, None, f"HTTP {exc.code}: {err_text[:300]}"
    except urllib.error.URLError as exc:
        return 0, None, f"URL error: {exc.reason}"


def cmd_list_workflows() -> int:
    entries: List[Dict[str, Any]] = []
    if WORKFLOWS_DIR.is_dir():
        for wf in sorted(WORKFLOWS_DIR.glob("*.json")):
            data = json.loads(wf.read_text(encoding="utf-8"))
            node_types = sorted({v.get("class_type", "unknown") for v in data.values() if isinstance(v, dict)})
            entries.append(
                {
                    "name": wf.name,
                    "path": str(wf.relative_to(REPO_ROOT)).replace("\\", "/"),
                    "node_count": len(data),
                    "node_types": node_types,
                }
            )
    print(json.dumps({"count": len(entries), "workflows": entries}, indent=2, ensure_ascii=False))
    return EXIT_OK


def cmd_check(base_url: str, timeout: float) -> int:
    if not base_url or "your-ephemeral-tunnel" in base_url:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "COMFYUI_URL is missing or still set to placeholder in .env.",
                    "action": "Start colab/Colab_ComfyUI_Multimedia_Server.ipynb and copy the trycloudflare.com URL into .env.",
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return EXIT_UNREACHABLE

    cache = DualLayerCache()
    last_err = ""
    for attempt in range(MAX_HEALTH_PROBES):
        status, data, err = http_request_json(f"{base_url}/system_stats", timeout=timeout)
        if status == 200 and isinstance(data, dict):
            devices = data.get("devices", []) or []
            primary = devices[0] if devices else {}
            dev_name = str(primary.get("name", "unknown"))
            vram_total = int(primary.get("vram_total", 0) or 0)
            vram_free = int(primary.get("vram_free", 0) or 0)
            tier = classify_gpu_tier(dev_name, vram_total)
            result = {
                "ok": True,
                "gpu_name": dev_name,
                "gpu_tier": tier,
                "vram_total_gb": round(vram_total / (1024 ** 3), 2),
                "vram_free_gb": round(vram_free / (1024 ** 3), 2),
                "comfyui_version": data.get("system", {}).get("comfyui_version", "unknown"),
                "probe_attempts": attempt + 1,
            }
            cache_key = cache.generate_cache_key("comfyui", "system_stats", {"url": base_url})
            cache.set(cache_key, result, tag="health", query_raw="system_stats", ttl_seconds=60.0)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return EXIT_OK

        last_err = err
        if status in (429, 503) and attempt + 1 < MAX_HEALTH_PROBES:
            time.sleep(exponential_backoff_delay(attempt))
            continue
        break

    print(
        json.dumps(
            {
                "ok": False,
                "error": last_err or "Unable to reach ComfyUI /system_stats.",
                "action": "Verify Google Colab runtime is running and update COMFYUI_URL in .env if tunnel expired.",
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return EXIT_UNREACHABLE


def unique_dest_path(out_dir: Path, filename: str) -> Path:
    """Never overwrite existing raw/ files; append _v2, _v3... if needed."""
    clean_name = Path(filename).name
    target = out_dir / clean_name
    if not target.exists():
        return target
    stem, suffix = target.stem, target.suffix
    idx = 2
    while True:
        candidate = out_dir / f"{stem}_v{idx}{suffix}"
        if not candidate.exists():
            return candidate
        idx += 1


def extract_output_files(history_entry: Dict[str, Any]) -> List[Dict[str, str]]:
    found: List[Dict[str, str]] = []
    outputs = history_entry.get("outputs", {})
    if not isinstance(outputs, dict):
        return found
    for _, node_out in outputs.items():
        if not isinstance(node_out, dict):
            continue
        for key in ("images", "audio", "gifs", "videos"):
            items = node_out.get(key)
            if not isinstance(items, list):
                continue
            for item in items:
                if isinstance(item, dict) and item.get("filename"):
                    found.append(
                        {
                            "filename": str(item["filename"]),
                            "subfolder": str(item.get("subfolder", "")),
                            "type": str(item.get("type", "output")),
                            "kind": key,
                        }
                    )
    return found


def download_asset(base_url: str, meta: Dict[str, str], out_dir: Path, timeout: float = 120.0) -> Path:
    query = urllib.parse.urlencode(
        {
            "filename": meta["filename"],
            "subfolder": meta["subfolder"],
            "type": meta["type"],
        }
    )
    url = f"{base_url}/view?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "vibe-multimedia-maker/1.0"})
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = unique_dest_path(out_dir, meta["filename"])
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dest.write_bytes(resp.read())
    return dest


def cmd_run_workflow(args: argparse.Namespace, base_url: str) -> int:
    wf_path = Path(args.workflow)
    if not wf_path.is_file():
        candidate = REPO_ROOT / args.workflow
        if candidate.is_file():
            wf_path = candidate
        else:
            print(json.dumps({"ok": False, "error": f"Workflow not found: {args.workflow}"}))
            return EXIT_BAD_INPUT

    overrides, parse_err = parse_set_args(args.set or [])
    if parse_err:
        print(json.dumps({"ok": False, "error": parse_err}))
        return EXIT_BAD_INPUT

    validation = MultimediaGroundingOracle.verify_workflow_set_overrides(wf_path, overrides)
    if not validation["passed"]:
        print(json.dumps({"ok": False, "validation": validation}, indent=2, ensure_ascii=False))
        return EXIT_BAD_INPUT

    graph: Dict[str, Any] = json.loads(wf_path.read_text(encoding="utf-8"))
    for path_key, value in overrides.items():
        node_id, _, param = path_key.split(".")
        graph[node_id]["inputs"][param] = value

    # Compute Unit Guard: lock batch_size <= 1 unless explicitly allowed
    if not args.allow_batch:
        for node_id, node in graph.items():
            if not isinstance(node, dict):
                continue
            inputs = node.get("inputs", {})
            if isinstance(inputs, dict) and isinstance(inputs.get("batch_size"), (int, float)):
                if inputs["batch_size"] > 1:
                    print(
                        json.dumps(
                            {
                                "ok": False,
                                "error": (
                                    f"batch_size={inputs['batch_size']} on node '{node_id}' blocked by "
                                    "Compute Unit Guard. Use batch_size=1 or pass --allow-batch after user approval."
                                ),
                            },
                            indent=2,
                        )
                    )
                    return EXIT_BAD_INPUT

    if args.dry_run:
        print(
            json.dumps(
                {
                    "ok": True,
                    "dry_run": True,
                    "workflow": wf_path.name,
                    "node_count": len(graph),
                    "applied_overrides": overrides,
                    "payload_preview": graph,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return EXIT_OK

    if not base_url or "your-ephemeral-tunnel" in base_url:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "COMFYUI_URL is not configured in .env.",
                    "action": "Update COMFYUI_URL in .env before dispatching live Colab jobs.",
                }
            )
        )
        return EXIT_UNREACHABLE

    client_id = f"vibe_{uuid.uuid4().hex[:12]}"
    status, queue_resp, err = http_request_json(
        f"{base_url}/prompt",
        method="POST",
        payload={"prompt": graph, "client_id": client_id},
        timeout=30.0,
    )
    if status in (502, 504):
        print(
            json.dumps(
                {
                    "ok": False,
                    "tunnel_dropped": True,
                    "status": status,
                    "error": err,
                    "action": "Pause state as PAUSED_TUNNEL_DROP, keep raw/ files, and ask user for a refreshed COMFYUI_URL.",
                },
                indent=2,
            )
        )
        return EXIT_TUNNEL_DROP
    if status != 200 or not isinstance(queue_resp, dict) or not queue_resp.get("prompt_id"):
        print(json.dumps({"ok": False, "status": status, "error": err or str(queue_resp)}, indent=2))
        return EXIT_UNREACHABLE

    prompt_id = str(queue_resp["prompt_id"])
    deadline = time.time() + float(args.timeout)
    backoff_attempt = 0

    while time.time() < deadline:
        time.sleep(float(args.poll))
        h_status, h_data, h_err = http_request_json(f"{base_url}/history/{prompt_id}", timeout=15.0)
        if h_status in (502, 504):
            print(
                json.dumps(
                    {
                        "ok": False,
                        "tunnel_dropped": True,
                        "prompt_id": prompt_id,
                        "status": h_status,
                        "error": h_err,
                        "action": "Tunnel dropped while polling. Refresh COMFYUI_URL and resume only unfinished assets.",
                    },
                    indent=2,
                )
            )
            return EXIT_TUNNEL_DROP
        if h_status in (429, 503):
            time.sleep(exponential_backoff_delay(backoff_attempt))
            backoff_attempt += 1
            continue
        backoff_attempt = 0

        if h_status == 200 and isinstance(h_data, dict) and prompt_id in h_data:
            entry = h_data[prompt_id]
            run_status = entry.get("status", {})
            if isinstance(run_status, dict) and run_status.get("status_str") == "error":
                print(
                    json.dumps(
                        {
                            "ok": False,
                            "prompt_id": prompt_id,
                            "error": "ComfyUI execution failed.",
                            "details": run_status.get("messages", []),
                        },
                        indent=2,
                        ensure_ascii=False,
                    )
                )
                return EXIT_BAD_INPUT

            files = extract_output_files(entry)
            if files:
                out_dir = Path(args.out_dir)
                downloaded: List[str] = []
                for meta in files:
                    local_path = download_asset(base_url, meta, out_dir)
                    downloaded.append(str(local_path))
                print(
                    json.dumps(
                        {
                            "ok": True,
                            "prompt_id": prompt_id,
                            "workflow": wf_path.name,
                            "downloaded_files": downloaded,
                        },
                        indent=2,
                        ensure_ascii=False,
                    )
                )
                return EXIT_OK

    print(
        json.dumps(
            {
                "ok": False,
                "prompt_id": prompt_id,
                "error": f"Polling timed out after {args.timeout}s. Server may still be rendering.",
            },
            indent=2,
        )
    )
    return EXIT_TIMEOUT


def main() -> int:
    load_dotenv_file()
    parser = argparse.ArgumentParser(description="Google Colab ComfyUI HTTP Bridge CLI (stdlib-only)")
    parser.add_argument("--url", help="Override COMFYUI_URL from .env")
    parser.add_argument("--check", action="store_true", help="Health-check GET /system_stats")
    parser.add_argument("--list-workflows", action="store_true", help="List available workflows in workflows/")
    parser.add_argument("--upload", help="Upload reference image/audio file to ComfyUI input folder")
    parser.add_argument("--workflow", help="Path to ComfyUI API-format workflow JSON")
    parser.add_argument("--set", action="append", default=[], help="Override input: '6.inputs.text=hello'")
    parser.add_argument("--out-dir", default="outputs/latest/raw", help="Local directory for downloaded outputs")
    parser.add_argument("--dry-run", action="store_true", help="Validate payload locally without network calls")
    parser.add_argument("--allow-batch", action="store_true", help="Allow batch_size > 1 (requires user sign-off)")
    parser.add_argument(
        "--timeout",
        type=int,
        default=int(os.environ.get("COMFYUI_TIMEOUT_SEC", "600")),
        help="Max polling wait seconds (default: 600)",
    )
    parser.add_argument(
        "--poll",
        type=float,
        default=float(os.environ.get("COMFYUI_POLL_INTERVAL_SEC", "3")),
        help="Polling interval seconds (default: 3)",
    )
    args = parser.parse_args()

    if args.list_workflows:
        return cmd_list_workflows()

    base_url = resolve_comfy_url(args.url)
    health_timeout = float(os.environ.get("COMFYUI_HEALTH_TIMEOUT_SEC", "5"))

    if args.check:
        return cmd_check(base_url, health_timeout)

    if args.upload:
        src = Path(args.upload)
        if not src.is_file():
            print(json.dumps({"ok": False, "error": f"Upload file not found: {src}"}))
            return EXIT_BAD_INPUT
        if not base_url or "your-ephemeral-tunnel" in base_url:
            print(json.dumps({"ok": False, "error": "COMFYUI_URL is not configured in .env."}))
            return EXIT_UNREACHABLE
        status, resp, err = upload_multipart_file(base_url, src)
        if status == 200 and isinstance(resp, dict):
            print(json.dumps({"ok": True, "upload": resp}, indent=2, ensure_ascii=False))
            return EXIT_OK
        print(json.dumps({"ok": False, "status": status, "error": err}, indent=2))
        return EXIT_TUNNEL_DROP if status in (502, 504) else EXIT_UNREACHABLE

    if args.workflow:
        return cmd_run_workflow(args, base_url)

    parser.print_help()
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
