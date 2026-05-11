"""Langfuse-compatible tracing with console fallback when disabled."""

from __future__ import annotations

import json
import logging
import os
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Iterator

from observability.cloudwatch_config import configure_structured_logging

logger = logging.getLogger(__name__)


@dataclass
class TraceSpan:
    """In-memory span representation for console mode."""

    span_id: str
    name: str
    fields: dict[str, Any] = field(default_factory=dict)


class LangfuseTraceClient:
    """Trace client: Langfuse SDK when enabled, else structured console logs."""

    def __init__(self) -> None:
        self.enabled = os.getenv("LANGFUSE_ENABLED", "false").lower() == "true"
        self._langfuse: Any = None
        if self.enabled:
            try:
                from langfuse import Langfuse

                self._langfuse = Langfuse(
                    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
                    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
                    host=os.getenv("LANGFUSE_HOST") or "https://cloud.langfuse.com",
                )
            except Exception as exc:  # pragma: no cover - optional dependency path
                logger.warning("Langfuse init failed; falling back to console: %s", exc)
                self.enabled = False
        if not self.enabled:
            configure_structured_logging()

    def start_trace(
        self,
        *,
        request_id: str,
        session_id: str,
        user_id: str,
        repo: str,
        name: str = "agent_request",
        metadata: dict[str, Any] | None = None,
    ) -> str:
        trace_id = str(uuid.uuid4())
        payload = {
            "event": "trace_start",
            "trace_id": trace_id,
            "request_id": request_id,
            "session_id": session_id,
            "user_id": user_id,
            "repo": repo,
            "name": name,
            "metadata": metadata or {},
        }
        if self.enabled and self._langfuse:
            self._langfuse.trace(
                id=trace_id,
                name=name,
                user_id=user_id,
                session_id=session_id,
                metadata={"request_id": request_id, "repo": repo, **(metadata or {})},
            )
        else:
            print(json.dumps(payload, default=str))
        return trace_id

    def end_trace(self, trace_id: str, *, output_summary: str | None = None) -> None:
        payload = {"event": "trace_end", "trace_id": trace_id, "output_summary": output_summary}
        if self.enabled and self._langfuse:
            # Langfuse Python SDK v2 ends traces implicitly; score optional
            self._langfuse.flush()
        else:
            print(json.dumps(payload, default=str))

    def trace_node(
        self,
        trace_id: str,
        *,
        session_id: str,
        user_id: str,
        repo: str,
        node_name: str,
        input_summary: str,
        output_summary: str,
        latency_ms: float,
        error: str | None = None,
        token_usage: dict[str, Any] | None = None,
        tool_name: str | None = None,
        governance_decision: str | None = None,
    ) -> None:
        fields = {
            "event": "graph_node",
            "trace_id": trace_id,
            "session_id": session_id,
            "user_id": user_id,
            "repo": repo,
            "node_name": node_name,
            "input_summary": input_summary,
            "output_summary": output_summary,
            "latency_ms": latency_ms,
            "error": error,
            "token_usage": token_usage,
            "tool_name": tool_name,
            "governance_decision": governance_decision,
        }
        if self.enabled and self._langfuse:
            try:
                trace = self._langfuse.trace(id=trace_id)
                trace.span(
                    name=node_name,
                    input=input_summary,
                    output=output_summary,
                    metadata={k: v for k, v in fields.items() if v is not None},
                )
            except Exception as exc:  # pragma: no cover
                logger.warning("Langfuse span failed: %s", exc)
                print(json.dumps({k: v for k, v in fields.items() if v is not None}, default=str))
        else:
            print(json.dumps({k: v for k, v in fields.items() if v is not None}, default=str))

    def trace_tool_call(
        self,
        trace_id: str,
        *,
        session_id: str,
        user_id: str,
        repo: str,
        tool_name: str,
        input_summary: str,
        output_summary: str,
        latency_ms: float,
        error: str | None = None,
    ) -> None:
        self.trace_node(
            trace_id,
            session_id=session_id,
            user_id=user_id,
            repo=repo,
            node_name=f"tool:{tool_name}",
            input_summary=input_summary,
            output_summary=output_summary,
            latency_ms=latency_ms,
            error=error,
            tool_name=tool_name,
        )

    def trace_memory_retrieval(
        self,
        trace_id: str,
        *,
        session_id: str,
        user_id: str,
        repo: str,
        memory_type: str,
        query: str,
        hits: int,
        latency_ms: float,
    ) -> None:
        fields = {
            "event": "memory_retrieval",
            "trace_id": trace_id,
            "session_id": session_id,
            "user_id": user_id,
            "repo": repo,
            "memory_type": memory_type,
            "query": query,
            "hits": hits,
            "latency_ms": latency_ms,
        }
        if self.enabled and self._langfuse:
            self._langfuse.event(name="memory_retrieval", metadata=fields)
        else:
            print(json.dumps(fields, default=str))

    def trace_governance_decision(
        self,
        trace_id: str,
        *,
        session_id: str,
        user_id: str,
        repo: str,
        decision: str,
        reasons: list[str],
        latency_ms: float,
    ) -> None:
        fields = {
            "event": "governance_decision",
            "trace_id": trace_id,
            "session_id": session_id,
            "user_id": user_id,
            "repo": repo,
            "governance_decision": decision,
            "reasons": reasons,
            "latency_ms": latency_ms,
        }
        if self.enabled and self._langfuse:
            self._langfuse.score(
                trace_id=trace_id,
                name="governance",
                value=1.0 if decision == "allowed" else 0.0,
                comment=", ".join(reasons),
            )
        else:
            print(json.dumps(fields, default=str))

    def trace_error(
        self,
        trace_id: str,
        *,
        session_id: str,
        user_id: str,
        repo: str,
        where: str,
        message: str,
    ) -> None:
        fields = {
            "event": "error",
            "trace_id": trace_id,
            "session_id": session_id,
            "user_id": user_id,
            "repo": repo,
            "where": where,
            "message": message,
        }
        logger.error("%s", json.dumps(fields))
        if self.enabled and self._langfuse:
            self._langfuse.event(name="error", metadata=fields)


_client: LangfuseTraceClient | None = None


def get_trace_client() -> LangfuseTraceClient:
    global _client
    if _client is None:
        _client = LangfuseTraceClient()
    return _client


@contextmanager
def timed_span(
    client: LangfuseTraceClient,
    trace_id: str,
    *,
    session_id: str,
    user_id: str,
    repo: str,
    node_name: str,
    input_summary: str,
) -> Iterator[dict[str, Any]]:
    """Collect output_summary and latency for trace_node."""
    start = time.perf_counter()
    bucket: dict[str, Any] = {"output_summary": "", "error": None}
    try:
        yield bucket
    finally:
        latency_ms = (time.perf_counter() - start) * 1000
        client.trace_node(
            trace_id,
            session_id=session_id,
            user_id=user_id,
            repo=repo,
            node_name=node_name,
            input_summary=input_summary,
            output_summary=str(bucket.get("output_summary", "")),
            latency_ms=latency_ms,
            error=bucket.get("error"),
        )
