"""Governance policy loader and intent-scoped rule retrieval."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

_REPO_ROOT = Path(__file__).resolve().parents[2]


class GovernanceMemory:
    """Machine-readable governance policies."""

    def __init__(self, policies_dir: Path | None = None) -> None:
        self._dir = policies_dir or (_REPO_ROOT / "policies")

    def load_code_policy(self) -> dict[str, Any]:
        return yaml.safe_load((self._dir / "code_governance.yaml").read_text(encoding="utf-8"))

    def load_release_policy(self) -> dict[str, Any]:
        return yaml.safe_load((self._dir / "release_policy.yaml").read_text(encoding="utf-8"))

    def load_security_policy(self) -> dict[str, Any]:
        return yaml.safe_load((self._dir / "security_policy.yaml").read_text(encoding="utf-8"))

    def load_tool_permissions(self) -> dict[str, Any]:
        return yaml.safe_load((self._dir / "tool_permissions.yaml").read_text(encoding="utf-8"))

    def get_relevant_rules(self, intent: str, change_type: str | None = None) -> dict[str, Any]:
        """Return slices of policies relevant to intent/change."""

        code = self.load_code_policy().get("code_governance", {})
        release = self.load_release_policy().get("release_policy", {})
        security = self.load_security_policy().get("security_policy", {})
        out: dict[str, Any] = {
            "forbidden_patterns": code.get("forbidden_patterns", []),
            "architecture_rules": code.get("architecture_rules", []),
            "security_forbidden": security.get("forbidden", []),
        }
        if intent in ("new_feature_request", "documentation_update"):
            out["minimum_tests"] = code.get("minimum_test_requirements", {})
        if intent == "release_prepare" or change_type == "release":
            out["release_gates"] = release.get("gates", {})
        if "csv" in (change_type or "").lower() or intent == "new_feature_request":
            out["csv_export_requirements"] = code.get("required_for_csv_export", [])
        return out
