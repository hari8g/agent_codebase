"""Recursive repository scanner producing a JSON manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

IGNORED = {
    ".git",
    "node_modules",
    "venv",
    ".venv",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    "cdk.out",
    ".local_memory",
}


def _guess_module_type(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".py"}:
        return "python"
    if suffix in {".ts", ".tsx", ".js", ".jsx"}:
        return "typescript"
    if suffix in {".md"}:
        return "markdown"
    if suffix in {".yaml", ".yml"}:
        return "config"
    return "other"


def scan_repository(repo_path: str, repo_name: str) -> dict[str, Any]:
    """Walk ``repo_path`` and collect file metadata."""

    root = Path(repo_path).resolve()
    files: list[dict[str, Any]] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        parts = set(path.relative_to(root).parts)
        if parts & IGNORED:
            continue
        if any(p in IGNORED for p in path.parts):
            continue
        rel = str(path.relative_to(root))
        stat = path.stat()
        files.append(
            {
                "path": rel,
                "size": stat.st_size,
                "extension": path.suffix,
                "module_type": _guess_module_type(path),
            }
        )
    return {"repo_name": repo_name, "root": str(root), "files": sorted(files, key=lambda f: f["path"])}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-name", required=True)
    parser.add_argument("--repo-path", default=".")
    args = parser.parse_args()
    manifest = scan_repository(args.repo_path, args.repo_name)
    out = Path(".local_memory") / "codebase" / f"{args.repo_name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(out), "files": len(manifest["files"])}, indent=2))


if __name__ == "__main__":
    main()
