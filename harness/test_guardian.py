# -*- coding: utf-8 -*-
"""
Strict Token Optimization & Test Control Guardian.
Adapted from HarnessMaster production reference.

Enforces:
1. Zero-Test Policy by default (Implementation-Only Mode).
2. Explicit Opt-In Trigger Verification.
3. Minimal Scope & Traceback Log Suppression flags.
4. Hard Auto-Fix Loop Limit (Max 2 attempts).
5. Lightweight Static Checker alternatives.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

TRIGGER_KEYWORDS: List[str] = [
    "write test",
    "unit test",
    "test this",
    "run tests",
    "generate test suite",
    "run test",
    "เขียนเทส",
    "รันเทส",
    "ทดสอบระบบ",
]

SUPPRESSED_COMMANDS: Dict[str, str] = {
    "python": "pytest {path} -q --tb=short --maxfail=1",
    "typescript": "npx vitest run {path} --reporter=compact",
    "javascript": "npm test -- {path} --bail",
    "go": "go test -v -run {test_name} {pkg}",
    "rust": "cargo test {test_name} -- --nocapture",
}

STATIC_CHECKERS: Dict[str, List[str]] = {
    "python": ["python -m py_compile", "ruff check .", "mypy --quick ."],
    "typescript": ["npx tsc --noEmit"],
    "javascript": ["npm run lint"],
    "go": ["golangci-lint run"],
    "rust": ["cargo check"],
}

MAX_AUTO_FIX_ATTEMPTS: int = 2


class TestControlGuardian:
    """Guardian enforcing Zero-Test by default and bounded retries."""

    def __init__(self, max_auto_fix_attempts: int = MAX_AUTO_FIX_ATTEMPTS) -> None:
        self.max_auto_fix_attempts = max_auto_fix_attempts
        self.current_attempt = 0

    @staticmethod
    def is_testing_triggered(prompt: str) -> bool:
        prompt_lower = prompt.lower()
        return any(kw.lower() in prompt_lower for kw in TRIGGER_KEYWORDS)

    @staticmethod
    def get_suppressed_command(
        language: str,
        path: str = "",
        test_name: str = "",
        pkg: str = "",
    ) -> str:
        template = SUPPRESSED_COMMANDS.get(language.lower(), SUPPRESSED_COMMANDS["python"])
        return template.format(
            path=path or "<path>",
            test_name=test_name or "<test_name>",
            pkg=pkg or "<pkg>",
        )

    @staticmethod
    def get_static_checkers(language: str) -> List[str]:
        return STATIC_CHECKERS.get(language.lower(), [])

    def record_attempt(self) -> Dict[str, Any]:
        self.current_attempt += 1
        allowed = self.current_attempt <= self.max_auto_fix_attempts
        return {
            "attempt": self.current_attempt,
            "max_allowed": self.max_auto_fix_attempts,
            "allowed": allowed,
            "must_stop": not allowed,
            "message": (
                f"Attempt {self.current_attempt} of {self.max_auto_fix_attempts}"
                if allowed
                else f"Hard stop triggered: max {self.max_auto_fix_attempts} attempts reached."
            ),
        }

    def reset_attempts(self) -> None:
        self.current_attempt = 0

    @staticmethod
    def format_concise_failure(raw_output: str, max_lines: int = 5) -> str:
        lines = [line.strip() for line in raw_output.splitlines() if line.strip()]
        if not lines:
            return "Command failed with no output."
        error_lines: List[str] = []
        for line in reversed(lines):
            if any(term in line.lower() for term in ("failed", "error", "assert", "exception", "fail")):
                error_lines.insert(0, line)
                if len(error_lines) >= max_lines:
                    break
        return "\n".join((error_lines or lines[-max_lines:])[:max_lines])

    @staticmethod
    def audit_file_access(file_path: str, is_testing_mode: bool) -> Dict[str, Any]:
        is_test_file = bool(
            re.search(r"(^|[\\/])(test_|.*_test\.|__tests__[\\/]|tests[\\/]|.*\.spec\.|.*\.test\.)", file_path)
        )
        if is_test_file and not is_testing_mode:
            return {
                "allowed": False,
                "reason": (
                    f"Zero-Test Policy Violation: '{file_path}' is a test file. "
                    "Access prohibited in Implementation-Only Mode."
                ),
            }
        return {"allowed": True, "reason": "Access allowed"}


def audit_test_policy_compliance(agents_md_content: str) -> Dict[str, Any]:
    """Audit whether AGENTS.md incorporates the Strict Token Optimization directive."""
    indicators = [
        ("zero_test_policy", r"(zero-test|implementation-only|ห้ามเขียน.*test|ห้ามรัน.*test)", "Strict Zero-Test Policy"),
        ("explicit_opt_in", r"(opt-in|trigger words|write test|unit test)", "Explicit Opt-In Triggers"),
        ("log_suppression", r"(--tb=short|-q|--reporter=compact|ระงับ.*log)", "Test Log Suppression Flags"),
        ("auto_fix_limit", r"(max.*2|ไม่เกิน 2|2 attempts|auto-fix)", "Max 2 Auto-Fix Attempts Limit"),
        ("static_checks", r"(static|linter|ruff|mypy|tsc)", "Lightweight Static Verification Alternative"),
    ]
    found: List[str] = []
    missing: List[str] = []
    for _, pattern, label in indicators:
        if re.search(pattern, agents_md_content, re.IGNORECASE):
            found.append(label)
        else:
            missing.append(label)
    score = int((len(found) / len(indicators)) * 100)
    return {
        "passed": len(missing) == 0,
        "score": score,
        "found_rules": found,
        "missing_rules": missing,
    }
