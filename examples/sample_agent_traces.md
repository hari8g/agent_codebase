# Sample agent trace (local mock)

Each graph node emits structured JSON to stdout when `LANGFUSE_ENABLED=false`.

Example events:

- `trace_start` / `trace_end`
- `graph_node` for `identity_context`, `intent_recognition`, …
- `memory_retrieval` for short-term, long-term, codebase stores
- `tool:<name>` spans for registry invocations
- `governance_decision` for pre/post checks

Enable Langfuse by setting `LANGFUSE_ENABLED=true` and providing keys.
