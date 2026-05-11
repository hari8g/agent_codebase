# Agentic Codebase Governance

This framework turns software engineering from a manual ticket-to-code-to-release process into a governed agentic workflow where every feature request is interpreted, planned, implemented, tested, reviewed, documented, released, and audited through reusable AI infrastructure.

## What this framework does

`agentic-codebase-governance` is a reusable **AI-native software engineering control plane** that combines:

- A **conversational engineering UI** (React/Vite) for developers, PMs, release managers, and leads.
- A **FastAPI backend** with Cognito-style JWT verification (mockable locally).
- An **AgentCore-compatible runtime wrapper** that hosts a single `invoke_agent` entrypoint.
- A **LangGraph** engineering agent modeled as an explicit graph with governance gates.
- An **MCP-style tool registry** that validates permissions, schemas, risk, approvals, and audits calls.
- A **Lambda-style execution layer** (handlers under `lambdas/`, CDK placeholders) for GitHub/CI/security/docs/release side effects.
- **Multi-store memory** (short-term, long-term, codebase, governance, release) with local JSON/SQLite-friendly implementations.
- **Langfuse-compatible observability** hooks with safe console fallback.

## Why this is not just a coding assistant

Traditional assistants mutate files or call APIs opportunistically. This system **forces external impact** through a **registry + execution plane**, couples **policy and memory** to every turn, and makes **human approvals** a first-class transition in the graph. Agents never touch databases or Git hosts directly; they only see tool results.

## Full architecture diagram

```mermaid
flowchart TD
  U[User / PO / Lead / Release mgr] --> UI[Web UI]
  UI --> API[FastAPI API]
  API --> AUTH[JWT verification]
  AUTH --> INV[Agent invocation service]
  INV --> AC[AgentCore wrapper invoke_agent]
  AC --> LG[LangGraph agent]
  LG --> TR[Tool registry]
  TR --> LM[Lambda-style tools]
  LM --> EXT[GitHub / CI / scanners / docs / release systems]
  LG --> MEM[(Memory stores)]
  LG --> OBS[Langfuse / structured logs]
```

## Request flow

1. UI posts `/agent/invoke` with session, repo, and natural language message.
2. API authenticates (mock user in `MOCK_AUTH=true`, otherwise Cognito JWT).
3. `invoke_agent` normalizes payload and runs LangGraph.
4. Nodes build the **context tower**, classify intent, route memory, plan, and run governance prechecks.
5. Tool selection proposes governed tools; registry enforces RBAC, schema, risk, and approvals.
6. Validation and security review interpret mock or real tool outputs.
7. Release and documentation nodes prepare artifacts **without** production deploy.
8. Memory updates persist safe, non-secret summaries.
9. Structured response returns to UI with trace steps for the Trace panel.

## AgentCore runtime role

`agentcore_runtime/agent.py` exposes `invoke_agent(payload: dict) -> dict`, the single function an AgentCore (or similar) host should import. `agentcore_config.yaml` documents packaging metadata; `deploy_agentcore.py` is a **non-destructive** scaffold describing upload and configuration steps.

## LangGraph runtime role

`langgraph_agent/graph.py` compiles a `StateGraph` over `AgentState`. Nodes live under `langgraph_agent/nodes/` and implement identity, intent, memory routing, context tower construction, retrieval, planning, governance, tool execution, validation, security, release, documentation, post-governance scoring, memory updates, and final response synthesis. If compilation ever fails, `run_agent_graph` falls back to a sequential executor with identical semantics.

## Context tower explained

The context tower (`langgraph_agent/schemas.py`, built in `nodes/context_tower.py`) layers:

- **L1** identity (user, role, permissions, tenant, project access)
- **L2** session (repo, branch, PR, topic, files, approvals)
- **L3** task (intent, confidence, risk, objective)
- **L4** codebase (files, APIs, tests)
- **L5** architecture (approved/forbidden patterns)
- **L6** governance (policy excerpts)
- **L7** historical memory snippets
- **L8** runtime/release snapshot

## Memory architecture

| Store            | Module                                   | Local implementation                     |
|-----------------|-------------------------------------------|------------------------------------------|
| Short-term      | `langgraph_agent/memory/short_term.py`    | JSON per session under `.local_memory` |
| Long-term       | `langgraph_agent/memory/long_term.py`     | JSON facts keyed by repo                 |
| Codebase        | `langgraph_agent/memory/codebase_memory.py` | Manifest + keyword search           |
| Governance      | `langgraph_agent/memory/governance_memory.py` | Loads YAML policies                |
| Release         | `langgraph_agent/memory/release_memory.py` | JSON versions + rollback notes       |
| Router          | `langgraph_agent/memory/memory_router.py` | Chooses stores per intent/utterance  |

Interfaces are plain Python classes so Redis, DynamoDB, OpenSearch, pgvector, or AgentCore Memory can be substituted later.

## Tool registry explained

`tool_registry/registry.py` registers 21 tools with JSON-schema-like inputs, risk levels, RBAC permissions, and approval flags. Each call:

1. Validates arguments.
2. Checks role permissions (`tool_registry/permissions.py`, augmented by `policies/tool_permissions.yaml`).
3. Enforces human approvals for critical operations (`deploy_to_production`, `rollback_release`, `destructive_repo_operation`).
4. Appends JSONL audit records (`tool_registry/audit.py`).
5. Dispatches to Python mock handlers (`tool_registry/tools/*.py`) or, when `GITHUB_TOKEN` is set, could be extended to call real GitHub (still behind the registry boundary).

## Lambda execution layer explained

`lambdas/*/handler.py` modules mirror how AWS Lambda would execute individual tools with tight IAM permissions. CDK stack `LambdaToolsStack` currently provisions **inline stub** functions so `cdk synth` works without bundling the entire monorepo; replace them with asset-based bundles wired to the registry router when moving to AWS.

## Governance model

Policies live in `policies/*.yaml` and are interpreted by `langgraph_agent/governance_policy.py` plus governance nodes. They encode forbidden engineering patterns, CSV export requirements, release/staging/production gates, and security review triggers.

## Release management model

`policies/release_policy.yaml` defines release types and staging/production gates. The graph’s `release` node manipulates `ReleaseMemory` only—no real deploy occurs unless you explicitly replace mocks with governed infrastructure **and** satisfy approval requirements.

## Langfuse observability

`observability/langfuse_client.py` implements `start_trace`, `end_trace`, `trace_node`, `trace_tool_call`, `trace_memory_retrieval`, `trace_governance_decision`, and `trace_error`. With `LANGFUSE_ENABLED=false`, events print as structured JSON (CloudWatch-friendly). With `LANGFUSE_ENABLED=true`, the Langfuse SDK is used when configured.

## Repository structure

See the tree in the project brief; high-signal directories:

- `apps/api` — FastAPI service
- `apps/web` — React/Vite console
- `agentcore_runtime` — hosted entrypoint
- `langgraph_agent` — graph, nodes, memory, prompts
- `tool_registry` — MCP-style registry + tools
- `lambdas` — Lambda handlers
- `indexer` — local repo scanning utilities
- `policies` — machine-readable governance
- `observability` — tracing client
- `infrastructure/cdk` — AWS CDK scaffold
- `examples` — sample flows and payloads
- `tests` — pytest coverage

## Local setup

```bash
cd agentic-codebase-governance
cp .env.example .env
make install
```

### Running the API

```bash
make dev
# http://localhost:8000/health
```

### Running the frontend

```bash
make web-install
make web-dev
# http://localhost:5173
```

The Vite dev server proxies API routes to `http://localhost:8000` (override with `VITE_API_URL`).

### Running tests

```bash
make test
```

### Sample CLI invocation

```bash
make invoke-sample
# equivalent: python -m agentcore_runtime.agent
```

### Indexing a repository

```bash
make index-sample
```

### Docker Compose

```bash
make docker-up
```

Redis/Postgres services use the `full` profile; the API runs with local JSON memory by default.

## Sample request / response

Request (see `examples/sample_requests.md`):

```json
{
  "session_id": "sess_123",
  "repo": "fms-platform",
  "message": "Add CSV export to the downtime report and prepare it for next release."
}
```

Response (abbreviated):

```json
{
  "intent": "new_feature_request",
  "secondary_intents": ["release_prepare"],
  "plan": { "implementation_steps": ["..."] },
  "governance": { "precheck": { "allowed": true }, "postcheck": { "score": 8.5 } },
  "tool_results": [{ "tool": "search_codebase", "ok": true, "data": { "mock": true } }],
  "requires_human_approval": false,
  "final_response": { "summary": "..." }
}
```

## How to add a new tool

1. Implement a handler in `tool_registry/tools/<domain>_tools.py`.
2. Register it inside `_build_default_tools()` in `tool_registry/registry.py` with schemas, risk, permissions, and approval flags.
3. Add optional Lambda handler under `lambdas/<tool_name>/handler.py`.
4. Extend `policies/tool_permissions.yaml` if new scopes are required.
5. Add pytest coverage in `tests/test_tool_permissions.py`.

## How to add a new governance rule

1. Edit the relevant YAML in `policies/`.
2. Teach `langgraph_agent/governance_policy.py` (or downstream nodes) to interpret the new section.
3. Add tests in `tests/test_governance_policy.py`.

## How to add a new LangGraph node

1. Create `langgraph_agent/nodes/<node>.py` exporting `run(state) -> dict`.
2. Register the node in `langgraph_agent/graph.py` (`build_graph` and `_sequential_run`).
3. Extend `langgraph_agent/state.py` if new fields are required.
4. Add observability hooks via `get_trace_client()` inside the node or decorator.

## How to deploy with CDK

```bash
cd infrastructure/cdk
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py        # synthesizes CloudAssembly to cdk.out
# When AWS credentials are configured:
# cdk deploy --all
```

> Note: On macOS system Python you may need a virtual environment (`PEP 668`). The `Makefile` `deploy` target assumes the CDK CLI is installed (`npm install -g aws-cdk`).

## Environment variables

| Variable              | Purpose                                      |
|----------------------|----------------------------------------------|
| `ENV`                | `local`, `dev`, `prod`                       |
| `MOCK_AUTH`          | Skip JWT verification and inject mock user   |
| `MOCK_TOOLS`         | Force mock GitHub/CI responses               |
| `LLM_PROVIDER`       | `mock` (default) or `openai`                 |
| `OPENAI_API_KEY`     | Optional real LLM                            |
| `GITHUB_TOKEN`       | Optional real GitHub access                  |
| `LANGFUSE_ENABLED`   | Toggle Langfuse SDK                          |
| `LANGFUSE_*`         | Langfuse API keys/host                       |
| `MEMORY_BACKEND`     | `local` (default)                            |
| `LOCAL_MEMORY_PATH`  | Root for JSON memory + audits                |
| `AWS_REGION`         | Regional configuration for CDK/runtime       |
| `AGENTCORE_*`        | Placeholders for future AgentCore metadata   |

See `.env.example` for the authoritative list.

## Security guardrails (enforced by design)

- Agents **never** access databases or secret stores directly.
- Agents **never** call GitHub/CI/deploy systems directly—only via tools.
- Tool registry validates **permissions**, **schemas**, **risk**, and **approvals**.
- Critical operations require **human approval tokens** carried in `human_approvals`.
- **Production deploy** tools are approval-gated and return safe mock responses by default.
- Policies are **machine-readable YAML** checked before and after tool runs.
- **Every tool invocation is audited** to `.local_memory/tool_audit.jsonl` locally.

## Roadmap

- Replace mock LLM paths with enterprise model routing (Bedrock, Azure OpenAI, private LLM).
- Wire real GitHub App auth and signed webhooks through Lambda.
- Persist memory in DynamoDB/Redis with TTL policies matching CDK stacks.
- Harden JWT validation with JWKS caching and mTLS between services.
- Expand indexer with tree-sitter and embedding providers.

## Production hardening checklist

- [ ] Disable `MOCK_AUTH` / `MOCK_TOOLS` in real environments.
- [ ] Integrate private API Gateway + Cognito authorizer.
- [ ] Store secrets in AWS Secrets Manager; rotate regularly.
- [ ] Deploy tool Lambdas in a dedicated account with SCP guardrails.
- [ ] Enable centralized logging + metrics (CloudWatch, OpenTelemetry).
- [ ] Connect Langfuse or another OTLP backend with PII scrubbing.
- [ ] Add integration tests hitting a staging registry deployment.
- [ ] Threat-model CSV exports, bulk downloads, and patch application paths.

## License

Apache-2.0 (placeholder — adjust to your organization’s policy).
