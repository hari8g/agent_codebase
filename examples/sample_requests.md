# Sample API requests

## Health

`GET /health`

## Invoke agent

`POST /agent/invoke`

```json
{
  "session_id": "sess_123",
  "repo": "fms-platform",
  "message": "Add CSV export to the downtime report and prepare it for next release."
}
```

## Governance review

`POST /governance/review`

```json
{
  "intent": "governance_review",
  "plan_text": "Add CSV export with RBAC, row limits, csv injection protection, audit log, integration tests."
}
```

## Release prepare

`POST /releases/prepare`

```json
{
  "session_id": "sess_123",
  "repo": "fms-platform",
  "notes": "Prepare next release with changelog updates."
}
```
