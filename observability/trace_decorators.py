"""Reusable tracing helpers for graph nodes and services."""

from __future__ import annotations

import functools
import time
from collections.abc import Callable
from typing import Any, TypeVar

from observability.langfuse_client import LangfuseTraceClient, get_trace_client

F = TypeVar("F", bound=Callable[..., Any])


def trace_graph_node(node_name: str) -> Callable[[F], F]:
    """Wrap a callable(state) -> partial_update dict and emit Langfuse-compatible traces."""

    def decorator(fn: F) -> F:
        @functools.wraps(fn)
        def wrapper(state: dict[str, Any], *args: Any, **kwargs: Any) -> dict[str, Any]:
            client: LangfuseTraceClient = get_trace_client()
            trace_id = state.get("trace_id") or "no-trace"
            session_id = state.get("session_id", "")
            user_ctx = state.get("user_context") or {}
            user_id = user_ctx.get("user_id", "")
            repo = state.get("repo", "")
            input_summary = (state.get("user_message") or "")[:500]
            start = time.perf_counter()
            err: str | None = None
            out: dict[str, Any] = {}
            try:
                out = fn(state, *args, **kwargs)
            except Exception as exc:  # pragma: no cover - defensive
                err = str(exc)
                out = {"errors": state.get("errors", []) + [err]}
                raise
            finally:
                latency_ms = (time.perf_counter() - start) * 1000
                client.trace_node(
                    trace_id,
                    session_id=session_id,
                    user_id=user_id,
                    repo=repo,
                    node_name=node_name,
                    input_summary=input_summary,
                    output_summary=str(list(out.keys())[:20]),
                    latency_ms=latency_ms,
                    error=err,
                )
            return out

        return wrapper  # type: ignore[return-value]

    return decorator
