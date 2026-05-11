"""Lambda handler: prepare release candidate (mock)."""

from __future__ import annotations

from typing import Any

from lambdas.common.response import ok


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    return ok({"ok": True, "candidate": "0.0.0-rc1", "mock": True})
