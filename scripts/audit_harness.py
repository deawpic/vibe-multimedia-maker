#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Static Harness Compliance Auditor (Zero-Test Friendly).

Checks:
1. Python syntax compilation (py_compile) across harness/ and scripts/.
2. ComfyUI workflow JSON structural validation (non-empty nodes, class_type, inputs, valid links).
3. Google Colab notebook JSON validation (nbformat 4).
4. Strict ASCII ban & Mermaid Unicode safety across ALL Markdown files.
5. AGENTS.md Zero-Test Token Optimization policy compliance.
6. Local FFmpeg / FFprobe binary availability.
"""

from __future__ import annotations

import json
from pathlib import Path
import py_compile
import shutil
import sys
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from harness.document_exporter import audit_document_formatting
from harness.mermaid_guardian import MermaidUnicodeGuardian
from harness.test_guardian import audit_test_policy_compliance


def check_python_compile() -> Dict[str, Any]:
    py_files = sorted(
        p for p in REPO_ROOT.rglob("*.py") if "__pycache__" not in p.parts and "outputs" not in p.parts
    )
    errors: List[str] = []
    for f in py_files:
        try:
            py_compile.compile(str(f), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"{f.relative_to(REPO_ROOT)}: {exc.msg}")
    return {"passed": len(errors) == 0, "checked": len(py_files), "errors": errors}


def check_workflows() -> Dict[str, Any]:
    wf_dir = REPO_ROOT / "workflows"
    wf_files = sorted(wf_dir.glob("*.json"))
    errors: List[str] = []
    for wf in wf_files:
        try:
            graph = json.loads(wf.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{wf.name}: invalid JSON ({exc})")
            continue
        if not isinstance(graph, dict) or not graph:
            errors.append(f"{wf.name}: workflow must be a non-empty JSON object")
            continue
        for node_id, node in graph.items():
            if not isinstance(node, dict) or "class_type" not in node or not isinstance(node.get("inputs"), dict):
                errors.append(f"{wf.name}: node '{node_id}' missing class_type or inputs dict")
                continue
            for key, val in node["inputs"].items():
                if (
                    isinstance(val, list)
                    and len(val) == 2
                    and isinstance(val[0], str)
                    and isinstance(val[1], int)
                ):
                    if val[0] not in graph:
                        errors.append(f"{wf.name}: node '{node_id}'.{key} references missing node '{val[0]}'")
    return {"passed": len(errors) == 0 and len(wf_files) > 0, "checked": len(wf_files), "errors": errors}


def check_notebooks() -> Dict[str, Any]:
    nb_files = sorted((REPO_ROOT / "colab").glob("*.ipynb"))
    errors: List[str] = []
    for nb in nb_files:
        try:
            data = json.loads(nb.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{nb.name}: invalid JSON ({exc})")
            continue
        if data.get("nbformat") != 4 or not isinstance(data.get("cells"), list) or not data["cells"]:
            errors.append(f"{nb.name}: must be valid nbformat 4 with non-empty cells")
    return {"passed": len(errors) == 0 and len(nb_files) > 0, "checked": len(nb_files), "errors": errors}


def check_markdown_files() -> Dict[str, Any]:
    md_files = sorted(
        p for p in REPO_ROOT.rglob("*.md") if "outputs" not in p.parts and "output" not in p.parts
    )
    ascii_errors: List[str] = []
    mermaid_errors: List[str] = []
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        rel = str(md.relative_to(REPO_ROOT)).replace("\\", "/")
        fmt_res = audit_document_formatting(text)
        if not fmt_res["passed"]:
            for v in fmt_res["violations"]:
                ascii_errors.append(f"{rel}:{v['line']} ({v['type']}): {v['content'][:80]}")
        m_res = MermaidUnicodeGuardian.audit_markdown_text(text)
        if not m_res["passed"]:
            for rep in m_res["reports"]:
                for err in rep["validation"]["errors"]:
                    mermaid_errors.append(f"{rel}: {err['rule']} - {err['message']}")
    return {
        "passed": not ascii_errors and not mermaid_errors,
        "checked": len(md_files),
        "ascii_errors": ascii_errors,
        "mermaid_errors": mermaid_errors,
    }


def check_agents_policy() -> Dict[str, Any]:
    agents_md = REPO_ROOT / "AGENTS.md"
    if not agents_md.is_file():
        return {"passed": False, "score": 0, "missing_rules": ["AGENTS.md missing"]}
    return audit_test_policy_compliance(agents_md.read_text(encoding="utf-8"))


def check_binaries() -> Dict[str, Any]:
    ffmpeg_ok = shutil.which("ffmpeg") is not None
    ffprobe_ok = shutil.which("ffprobe") is not None
    return {"passed": ffmpeg_ok and ffprobe_ok, "ffmpeg": ffmpeg_ok, "ffprobe": ffprobe_ok}


def main() -> int:
    report = {
        "python_compile": check_python_compile(),
        "workflows": check_workflows(),
        "colab_notebook": check_notebooks(),
        "markdown_and_mermaid": check_markdown_files(),
        "agents_test_policy": check_agents_policy(),
        "media_binaries": check_binaries(),
    }
    all_passed = all(section.get("passed", False) for section in report.values())
    report["all_passed"] = all_passed
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
