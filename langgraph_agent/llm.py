"""LLM adapters: mock default, optional OpenAI/Bedrock via env."""

from __future__ import annotations

import os
from typing import Any, Protocol


class LLMClient(Protocol):
    def complete(self, system: str, user: str) -> str: ...


class MockLLM:
    """Deterministic echo planner for local dev."""

    def complete(self, system: str, user: str) -> str:
        return (
            "Plan (mock LLM): analyze repository context, propose incremental changes, "
            "add tests, run governance checks, and summarize risks.\n"
            f"User request: {user[:400]}"
        )


class OpenAILLM:
    """Optional OpenAI adapter (requires OPENAI_API_KEY)."""

    def __init__(self, model: str | None = None) -> None:
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def complete(self, system: str, user: str) -> str:
        import httpx

        key = os.getenv("OPENAI_API_KEY")
        if not key:
            return MockLLM().complete(system, user)
        resp = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
            timeout=60.0,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


def get_llm() -> LLMClient:
    provider = os.getenv("LLM_PROVIDER", "mock").lower()
    if provider == "openai":
        return OpenAILLM()
    return MockLLM()
