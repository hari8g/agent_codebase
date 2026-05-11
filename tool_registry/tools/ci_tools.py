"""CI-related tools (tests, lint) — always non-destructive mocks."""

from __future__ import annotations

from typing import Any


def run_tests(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    suite = args.get("suite", "unit")
    return {"passed": True, "suite": suite, "summary": "All tests passed (mock).", "mock": True}


def run_lint(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"passed": True, "issues": [], "mock": True}
