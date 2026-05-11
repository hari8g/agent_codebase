"""Build a simple import graph from Python files in a manifest."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

from indexer.symbol_extractor import extract_python_symbols


def build_import_graph(repo_root: str, manifest_files: list[dict[str, Any]]) -> dict[str, list[str]]:
    graph: dict[str, list[str]] = defaultdict(list)
    root = Path(repo_root)
    for entry in manifest_files:
        path = root / entry["path"]
        if path.suffix != ".py" or not path.exists():
            continue
        syms = extract_python_symbols(path.read_text(encoding="utf-8", errors="ignore"))
        for imp in syms.get("imports", []):
            graph[str(path.relative_to(root))].append(imp)
    return dict(graph)
