"""Pure governance helpers shared by graph nodes and unit tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

_REPO_ROOT = Path(__file__).resolve().parents[1]


def _code_policy() -> dict[str, Any]:
    path = _REPO_ROOT / "policies" / "code_governance.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))["code_governance"]


def csv_export_required_controls() -> set[str]:
    return set(_code_policy().get("required_for_csv_export", []))


def plan_covers_csv_export_controls(plan_text: str) -> dict[str, Any]:
    """Check whether plan text mentions required CSV export controls."""

    required = csv_export_required_controls()
    mentioned: set[str] = set()
    lower = plan_text.lower()
    mapping = {
        "rbac_check": ["rbac", "role", "permission"],
        "row_limit": ["row limit", "pagination", "limit rows"],
        "csv_injection_protection": ["csv injection", "formula injection", "=escape"],
        "audit_log": ["audit"],
        "integration_test": ["integration test", "integration tests"],
    }
    for req in required:
        keys = mapping.get(req, [req.replace("_", " ")])
        if any(k in lower for k in keys):
            mentioned.add(req)
    missing = sorted(required - mentioned)
    return {"ok": not missing, "missing": missing, "required": sorted(required)}


def is_forbidden_planning_pattern(plan_text: str) -> list[str]:
    """Return forbidden patterns detected in free-text plans."""

    forbidden = _code_policy().get("forbidden_patterns", [])
    hits: list[str] = []
    lower = plan_text.lower()
    for pattern in forbidden:
        normalized = pattern.lower().replace("_", " ")
        if normalized in lower or pattern in plan_text:
            hits.append(pattern)
    # explicit phrases
    if "push to main" in lower or "direct push" in lower:
        hits.append("direct_push_to_main")
    if "api_key=" in lower or "aws_secret" in lower or "hardcoded secret" in lower:
        hits.append("hardcoded_secret")
    return sorted(set(hits))


def governance_precheck_summary(plan_text: str, *, intent: str) -> dict[str, Any]:
    """Aggregate governance precheck used by graph and API."""

    blocked_reasons = is_forbidden_planning_pattern(plan_text)
    csv_check = {"ok": True, "missing": []}
    if "csv" in plan_text.lower():
        csv_check = plan_covers_csv_export_controls(plan_text)
        if not csv_check["ok"]:
            blocked_reasons.append("csv_export_controls_incomplete")

    allowed = not blocked_reasons
    required_gates = []
    if "csv" in plan_text.lower():
        required_gates.extend(csv_export_required_controls())
    return {
        "allowed": allowed,
        "blocked": not allowed,
        "reasons": blocked_reasons,
        "required_gates": sorted(set(required_gates)),
        "required_tests": _code_policy().get("minimum_test_requirements", {}).get("new_feature", []),
        "approval_required": any("production" in r for r in blocked_reasons),
    }
