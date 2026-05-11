"""Release memory: candidates, changelog fragments, rollback plans."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


class ReleaseMemory:
    """Tracks release metadata per repository."""

    def __init__(self, base_path: str | None = None) -> None:
        root = Path(base_path or os.getenv("LOCAL_MEMORY_PATH", ".local_memory"))
        self._dir = root / "releases"
        self._dir.mkdir(parents=True, exist_ok=True)

    def _path(self, repo: str) -> Path:
        return self._dir / f"{repo.replace('/', '_')}.json"

    def _load(self, repo: str) -> dict[str, Any]:
        path = self._path(repo)
        if not path.exists():
            return {"repo": repo, "versions": {}}
        return json.loads(path.read_text(encoding="utf-8"))

    def _save(self, repo: str, data: dict[str, Any]) -> None:
        self._path(repo).write_text(json.dumps(data, indent=2), encoding="utf-8")

    def get_current_release(self, repo: str) -> dict[str, Any]:
        data = self._load(repo)
        versions = data.get("versions", {})
        if not versions:
            return {"version": "0.0.0", "status": "none"}
        latest = sorted(versions.keys())[-1]
        return {"version": latest, **versions[latest]}

    def create_release_candidate(self, repo: str, version: str, changes: list[str]) -> dict[str, Any]:
        data = self._load(repo)
        data.setdefault("versions", {})[version] = {
            "status": "candidate",
            "changes": changes,
            "rollback_plan": [f"redeploy previous artifact for {repo}"],
        }
        self._save(repo, data)
        return data["versions"][version]

    def add_change_to_release(self, repo: str, version: str, change: str) -> None:
        data = self._load(repo)
        data.setdefault("versions", {}).setdefault(version, {"changes": []})
        data["versions"][version].setdefault("changes", []).append(change)
        self._save(repo, data)

    def get_rollback_plan(self, repo: str, version: str) -> list[str]:
        data = self._load(repo)
        return data.get("versions", {}).get(version, {}).get("rollback_plan", [])
