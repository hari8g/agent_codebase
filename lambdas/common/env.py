"""Environment access helpers for Lambda."""

from __future__ import annotations

import os
from typing import Any


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def optional_env(name: str, default: Any = None) -> Any:
    return os.getenv(name, default)
