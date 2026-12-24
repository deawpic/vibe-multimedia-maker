# -*- coding: utf-8 -*-
"""
Markdown-Native Document & Report Exporter.
Adapted from HarnessMaster production reference (MedMate & thlawdeka).

- Native UTF-8 (no BOM) Markdown (.md) export into ./output/.
- Strict Prohibition of ASCII tables, ASCII trees, and Unicode box-drawing chars.
- Clean File Gate: PDF/print guidance stays chat-only unless explicitly requested.
- Multi-OS subprocess execution helper using sys.executable + NamedTemporaryFile.
"""

from __future__ import annotations

import logging
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional

logger = logging.getLogger("VibeMultimedia.DocumentExporter")

BOX_DRAWING_REGEX = re.compile(r"[\u2500-\u257F]")
ASCII_BOX_BORDER_REGEX = re.compile(r"^\s*(?:\+[=\-+]{2,}\+\s*)+$")
ASCII_FLOWCHART_ARROW_REGEX = re.compile(r"(?:\[.+?\]|\|.+?\|)\s*(?:-{2,}>|={2,}>)\s*(?:\[.+?\]|\|.+?\|)")
ASCII_TREE_REGEX = re.compile(r"[\u251C\u2514\u2502\u2500]?\s*[├└][─\-]+")
MARKDOWN_TABLE_SEPARATOR_REGEX = re.compile(r"^\s*\|(?:\s*:?-+:?\s*\|)+\s*$")
MERMAID_BLOCK_REGEX = re.compile(r"```mermaid\s*\n.*?```", re.DOTALL | re.IGNORECASE)


def detect_ascii_tables_or_diagrams(text: str) -> List[Dict[str, Any]]:
    """Scan markdown (outside mermaid blocks and inline code) for banned ASCII art/tables."""
    violations: List[Dict[str, Any]] = []
    in_mermaid = False

    for idx, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.lower().startswith("```mermaid"):
            in_mermaid = True
            continue
        if in_mermaid and stripped.startswith("```"):
            in_mermaid = False
            continue
        if in_mermaid:
            continue

        # Mask inline code snippets (`...`) so rule documentation does not self-flag.
        clean_line = re.sub(r"`[^`\n]+`", "", stripped)
        if not clean_line:
            continue

        if ASCII_BOX_BORDER_REGEX.match(clean_line):
            violations.append(
                {
                    "line": idx,
                    "content": stripped,
                    "type": "ascii_table_border",
                    "recommendation": "Replace ASCII border table with GFM Markdown table (| ... |).",
                }
            )
        elif ASCII_TREE_REGEX.search(clean_line):
            violations.append(
                {
                    "line": idx,
                    "content": stripped,
                    "type": "ascii_tree_diagram",
                    "recommendation": "Use Mermaid flowchart or GFM Markdown table instead of ASCII tree.",
                }
            )
        elif BOX_DRAWING_REGEX.search(clean_line):
            violations.append(
                {
                    "line": idx,
                    "content": stripped,
                    "type": "box_drawing_characters",
                    "recommendation": "Use Mermaid diagram or Markdown table instead of box-drawing chars.",
                }
            )
        elif ASCII_FLOWCHART_ARROW_REGEX.search(clean_line):
            violations.append(
                {
                    "line": idx,
                    "content": stripped,
                    "type": "ascii_flowchart_arrow",
                    "recommendation": "Convert ASCII arrow flowchart into a Mermaid flowchart.",
                }
            )

    return violations


def audit_document_formatting(markdown_text: str) -> Dict[str, Any]:
    mermaid_matches = MERMAID_BLOCK_REGEX.findall(markdown_text)
    table_separator_count = sum(
        1 for line in markdown_text.splitlines() if MARKDOWN_TABLE_SEPARATOR_REGEX.match(line)
    )
    violations = detect_ascii_tables_or_diagrams(markdown_text)
    passed = len(violations) == 0

    return {
        "passed": passed,
        "has_mermaid": len(mermaid_matches) > 0,
        "mermaid_block_count": len(mermaid_matches),
        "has_markdown_table": table_separator_count > 0,
        "markdown_table_count": table_separator_count,
        "violations": violations,
        "violation_count": len(violations),
        "summary": (
            "Document formatting compliant (Mermaid & Markdown tables)."
            if passed
            else f"Found {len(violations)} ASCII formatting violation(s)."
        ),
    }


def get_pdf_export_guidance() -> str:
    """Chat-only PDF export advisory. Never write into saved files by default."""
    return (
        "> **คำแนะนำสำหรับการพิมพ์หรือแปลงเป็น PDF (Chat-Only Export Guide):**\n"
        "> 1. **Obsidian**: เปิดไฟล์ `.md` แล้วเลือก `Export to PDF` (รองรับภาษาไทย, Mermaid และ LaTeX)\n"
        "> 2. **VS Code**: ใช้ส่วนขยาย *Markdown PDF* หรือ *Markdown Preview Enhanced*\n"
        "> 3. **Typora**: เลือก `File -> Export -> PDF`\n"
        "> 4. **Web Browser**: เปิดผ่าน GitHub หรือ *Markdown Viewer* แล้วกด `Ctrl + P` -> Save as PDF\n"
    )


def export_markdown_document(
    title: str,
    markdown_content: str,
    filename: str,
    output_dir: Optional[Path] = None,
    include_pdf_guidance: bool = False,
) -> Path:
    base_dir = output_dir or (Path.cwd() / "output")
    base_dir.mkdir(parents=True, exist_ok=True)
    if not filename.endswith(".md"):
        filename += ".md"
    target_file = base_dir / filename

    audit = audit_document_formatting(markdown_content)
    if not audit["passed"]:
        logger.warning(
            "ASCII violations detected in %s (%d): %s",
            filename,
            audit["violation_count"],
            [v["type"] for v in audit["violations"]],
        )

    parts = [f"# {title}", markdown_content.strip()]
    if include_pdf_guidance:
        parts.extend(["---", get_pdf_export_guidance().strip()])
    full_text = "\n\n".join(parts) + "\n"
    target_file.write_text(full_text, encoding="utf-8")
    return target_file


def run_safe_python_script(
    script_code: str,
    args: Optional[List[str]] = None,
    timeout: int = 30,
) -> subprocess.CompletedProcess[str]:
    """Run multi-line Python via sys.executable and a temporary file."""
    with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8", delete=False) as f:
        f.write(script_code)
        temp_path = Path(f.name)
    try:
        cmd = [sys.executable, str(temp_path), *(args or [])]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    finally:
        temp_path.unlink(missing_ok=True)
