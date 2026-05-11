# Sample feature request flow

User message:

> Add CSV export to the downtime report and prepare it for next release.

Expected behavior in local mock mode:

1. Intent resolves to `new_feature_request` with secondary `release_prepare`.
2. Memory router pulls short-term, codebase, governance, and release slices.
3. Codebase retrieval surfaces report and exporter paths (sample manifest when not indexed).
4. Planning enumerates API, RBAC, injection defenses, tests, docs, and changelog tasks.
5. Governance precheck validates CSV export controls when CSV work is present.
6. Tool selection proposes governed tools (search, read, branch, tests, security, PR, changelog, RC).
7. Tool registry executes mocks and writes audit JSONL under `.local_memory/tool_audit.jsonl`.
8. Release memory records a mock candidate without deploying anywhere.
9. Final response reminds operators that PR creation is simulated without `GITHUB_TOKEN`.
