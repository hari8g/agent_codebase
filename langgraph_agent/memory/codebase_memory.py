"""Codebase memory backed by indexer manifests and keyword search."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from indexer.api_extractor import extract_fastapi_routes
from indexer.test_mapper import guess_tests_for_file


class CodebaseMemory:
    """Searchable codebase memory per logical repository name."""

    def __init__(self, base_path: str | None = None) -> None:
        self._root = Path(base_path or os.getenv("LOCAL_MEMORY_PATH", ".local_memory")) / "codebase"
        self._root.mkdir(parents=True, exist_ok=True)
        self._indexes: dict[str, dict[str, Any]] = {}

    def _manifest_path(self, repo_name: str) -> Path:
        return self._root / f"{repo_name}.json"

    def index_repo(self, repo_name: str, repo_path: str) -> dict[str, Any]:
        """Persist a manifest; for heavy indexing use ``indexer.scan_repo`` separately."""

        from indexer.scan_repo import scan_repository

        manifest = scan_repository(repo_path, repo_name)
        self._manifest_path(repo_name).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        self._indexes[repo_name] = manifest
        return manifest

    def _load(self, repo_name: str) -> dict[str, Any]:
        if repo_name in self._indexes:
            return self._indexes[repo_name]
        path = self._manifest_path(repo_name)
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            self._indexes[repo_name] = data
            return data
        return {}

    def search(self, repo_name: str, query: str) -> list[dict[str, Any]]:
        manifest = self._load(repo_name)
        files = manifest.get("files", [])
        q = query.lower()
        hits: list[dict[str, Any]] = []
        for f in files:
            path = f.get("path", "")
            if q in path.lower():
                hits.append(f)
        return hits[:50]

    def get_file_context(self, repo_name: str, file_path: str) -> dict[str, Any]:
        manifest = self._load(repo_name)
        for f in manifest.get("files", []):
            if f.get("path") == file_path:
                return f
        return {"path": file_path, "note": "not_indexed"}

    def get_related_tests(self, repo_name: str, file_path: str) -> list[str]:
        return guess_tests_for_file(file_path)

    def get_api_routes(self, repo_name: str) -> list[str]:
        manifest = self._load(repo_name)
        routes: list[str] = []
        for f in manifest.get("files", []):
            if f.get("path", "").endswith(".py"):
                # Lazy read from disk if content not embedded
                p = Path(f["path"])
                if p.exists():
                    routes.extend(extract_fastapi_routes(p.read_text(encoding="utf-8")))
        return routes
