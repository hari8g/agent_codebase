"""Detect FastAPI-style routes from source text."""

from __future__ import annotations

import re
from typing import Any


_ROUTE_DECORATOR = re.compile(
    r"@(?:app|router)\.(get|post|put|delete|patch)\(\s*['\"]([^'\"]+)['\"]",
    re.IGNORECASE,
)


def extract_fastapi_routes(source: str) -> list[str]:
    routes: list[str] = []
    for method, path in _ROUTE_DECORATOR.findall(source):
        routes.append(f"{method.upper()} {path}")
    return routes


def extract_routes_from_file(path: str) -> list[str]:
    from pathlib import Path

    p = Path(path)
    if not p.exists():
        return []
    return extract_fastapi_routes(p.read_text(encoding="utf-8", errors="ignore"))
