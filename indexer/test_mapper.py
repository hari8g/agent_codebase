"""Heuristic mapping from source files to likely test paths."""

from __future__ import annotations

from pathlib import PurePosixPath


def guess_tests_for_file(source_path: str) -> list[str]:
    p = PurePosixPath(source_path)
    parts = list(p.parts)
    candidates: list[str] = []
    if "backend" in parts:
        idx = parts.index("backend")
        tail = PurePosixPath(*parts[idx + 1 :]).with_suffix("")
        candidates.append(str(PurePosixPath("tests") / f"test_{tail.name}.py"))
    candidates.append(str(PurePosixPath("tests") / p.with_name(f"test_{p.name}")))
    return candidates
