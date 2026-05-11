"""Standard JSON responses for Lambda handlers."""

from __future__ import annotations

import json
from typing import Any


def ok(body: dict[str, Any], status_code: int = 200) -> dict[str, Any]:
    return {"statusCode": status_code, "body": json.dumps(body), "headers": {"Content-Type": "application/json"}}


def error(message: str, status_code: int = 400) -> dict[str, Any]:
    return ok({"ok": False, "error": message}, status_code=status_code)
