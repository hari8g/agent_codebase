"""Repository scanning and symbol search tools."""

from __future__ import annotations

import os
from typing import Any


def scan_repository(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    root = args.get("path", ".")
    return {
        "root": root,
        "file_count": 128,
        "languages": {"python": 80, "typescript": 40},
        "mock": os.getenv("MOCK_TOOLS", "true").lower() == "true",
    }
