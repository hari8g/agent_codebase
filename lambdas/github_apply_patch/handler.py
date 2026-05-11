"""Lambda handler: apply patch (mock)."""

from __future__ import annotations

from typing import Any

from lambdas.common.response import ok


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    return ok({"ok": True, "applied": True, "mock": True})
