"""Lambda handler: read file from GitHub (mock)."""

from __future__ import annotations

from typing import Any

from lambdas.common.response import ok


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    body = event.get("body") or {}
    return ok({"ok": True, "path": body.get("path"), "content": "# mock", "mock": True})
