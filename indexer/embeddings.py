"""Embedding and vector-store interface (keyword fallback for local mode)."""

from __future__ import annotations

from typing import Protocol


class VectorStore(Protocol):
    def upsert(self, doc_id: str, text: str, metadata: dict) -> None: ...

    def search(self, query: str, k: int = 5) -> list[dict]: ...


class KeywordVectorStore:
    """Naive keyword bag search for local development."""

    def __init__(self) -> None:
        self._docs: dict[str, tuple[str, dict]] = {}

    def upsert(self, doc_id: str, text: str, metadata: dict) -> None:
        self._docs[doc_id] = (text, metadata)

    def search(self, query: str, k: int = 5) -> list[dict]:
        tokens = set(query.lower().split())
        scored: list[tuple[int, str, dict]] = []
        for doc_id, (text, meta) in self._docs.items():
            words = set(text.lower().split())
            score = len(tokens & words)
            if score:
                scored.append((score, doc_id, meta | {"text": text}))
        scored.sort(reverse=True)
        return [m for _, _, m in scored[:k]]
