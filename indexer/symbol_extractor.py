"""Extract symbols from Python (AST) and JS/TS (regex heuristics)."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any


def extract_python_symbols(source: str) -> dict[str, Any]:
    tree = ast.parse(source)
    classes: list[str] = []
    functions: list[str] = []
    imports: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            classes.append(node.name)
        elif isinstance(node, ast.FunctionDef):
            functions.append(node.name)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                imports.append(f"{module}.{alias.name}" if module else alias.name)
    return {"classes": classes, "functions": functions, "imports": imports}


_TS_FUNC = re.compile(r"function\s+([A-Za-z0-9_]+)\s*\(")
_TS_EXPORT = re.compile(r"export\s+(?:function|const)\s+([A-Za-z0-9_]+)")
_TS_IMPORT = re.compile(r"import\s+.*?from\s+['\"]([^'\"]+)['\"]")


def extract_js_ts_symbols(source: str) -> dict[str, Any]:
    functions = _TS_FUNC.findall(source) + _TS_EXPORT.findall(source)
    imports = _TS_IMPORT.findall(source)
    return {"functions": functions, "imports": imports, "classes": []}


def extract_file_symbols(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix == ".py":
        return extract_python_symbols(text)
    if path.suffix in {".ts", ".tsx", ".js", ".jsx"}:
        return extract_js_ts_symbols(text)
    return {"functions": [], "imports": [], "classes": []}
