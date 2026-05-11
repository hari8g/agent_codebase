"""Security scanning tools (mock results; integrate real scanners in prod)."""

from __future__ import annotations

from typing import Any


def run_security_scan(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    severity = args.get("severity_threshold", "medium")
    findings = [{"id": "S100", "severity": "low", "title": "Example finding"}]
    return {"findings": findings, "passed": True, "threshold": severity, "mock": True}


def run_dependency_scan(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"vulnerabilities": [], "passed": True, "mock": True}
