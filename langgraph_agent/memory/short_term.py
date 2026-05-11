"""Short-term (session) memory stored as JSON per session."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


class ShortTermMemory:
    """Session-scoped memory for follow-ups and active work context."""

    def __init__(self, base_path: str | None = None) -> None:
        root = Path(base_path or os.getenv("LOCAL_MEMORY_PATH", ".local_memory"))
        self._dir = root / "short_term"
        self._dir.mkdir(parents=True, exist_ok=True)

    def _path(self, session_id: str) -> Path:
        safe = session_id.replace("/", "_")
        return self._dir / f"{safe}.json"

    def get_session(self, session_id: str) -> dict[str, Any]:
        path = self._path(session_id)
        if not path.exists():
            return {"session_id": session_id, "messages": [], "metadata": {}}
        return json.loads(path.read_text(encoding="utf-8"))

    def update_session(self, session_id: str, data: dict[str, Any]) -> None:
        current = self.get_session(session_id)
        meta = current.get("metadata", {})
        meta.update(data)
        current["metadata"] = meta
        self._path(session_id).write_text(json.dumps(current, indent=2), encoding="utf-8")

    def append_message(self, session_id: str, role: str, content: str) -> None:
        current = self.get_session(session_id)
        current.setdefault("messages", []).append({"role": role, "content": content})
        self._path(session_id).write_text(json.dumps(current, indent=2), encoding="utf-8")

    def get_recent_messages(self, session_id: str, limit: int = 10) -> list[dict[str, Any]]:
        messages = self.get_session(session_id).get("messages", [])
        return messages[-limit:]

    def clear_session(self, session_id: str) -> None:
        path = self._path(session_id)
        if path.exists():
            path.unlink()
