"""Long-term project memory (patterns, incidents) as JSON."""

from __future__ import annotations

import json
import os
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class LongTermMemory:
    """Durable project knowledge keyed by repository name."""

    def __init__(self, base_path: str | None = None) -> None:
        root = Path(base_path or os.getenv("LOCAL_MEMORY_PATH", ".local_memory"))
        self._dir = root / "long_term"
        self._dir.mkdir(parents=True, exist_ok=True)

    def _path(self, repo: str) -> Path:
        safe = repo.replace("/", "_")
        return self._dir / f"{safe}.json"

    def get_project_memory(self, repo: str) -> dict[str, Any]:
        path = self._path(repo)
        if not path.exists():
            return {"repo": repo, "facts": []}
        return json.loads(path.read_text(encoding="utf-8"))

    def add_project_fact(
        self, repo: str, fact_type: str, content: str, metadata: dict[str, Any] | None = None
    ) -> str:
        doc = self.get_project_memory(repo)
        fid = str(uuid.uuid4())
        doc.setdefault("facts", []).append(
            {
                "id": fid,
                "type": fact_type,
                "content": content,
                "metadata": metadata or {},
                "created_at": datetime.now(tz=UTC).isoformat(),
            }
        )
        self._path(repo).write_text(json.dumps(doc, indent=2), encoding="utf-8")
        return fid

    def search_project_memory(self, repo: str, query: str) -> list[dict[str, Any]]:
        q = query.lower()
        facts = self.get_project_memory(repo).get("facts", [])
        return [f for f in facts if q in f.get("content", "").lower()]
