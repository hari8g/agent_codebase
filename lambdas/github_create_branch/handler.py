"""Lambda handler: create GitHub branch (mock unless credentials configured)."""

from __future__ import annotations

from typing import Any

from lambdas.common.response import ok


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    body = event.get("body") or {}
    return ok({"ok": True, "branch": body.get("branch_name", "feature/mock"), "mock": True})
