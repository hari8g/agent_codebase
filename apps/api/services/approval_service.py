"""Human approval bookkeeping for high-risk tools."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from apps.api.config import Settings


class ApprovalService:
    """Persists approvals to local JSON (replace with DynamoDB in production)."""

    def __init__(self, settings: Settings) -> None:
        self._path = Path(settings.local_memory_path) / "approvals.json"
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def _load(self) -> list[dict[str, Any]]:
        if not self._path.exists():
            return []
        return json.loads(self._path.read_text(encoding="utf-8"))

    def _save(self, rows: list[dict[str, Any]]) -> None:
        self._path.write_text(json.dumps(rows, indent=2), encoding="utf-8")

    def record(self, *, tool: str, user_id: str, repo: str, approved: bool) -> dict[str, Any]:
        rows = self._load()
        record = {
            "approval_id": str(uuid.uuid4()),
            "tool": tool,
            "user_id": user_id,
            "repo": repo,
            "approved": approved,
            "timestamp": datetime.now(tz=UTC).isoformat(),
        }
        rows.append(record)
        self._save(rows)
        return record
