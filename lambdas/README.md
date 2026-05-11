# Lambda-style tool execution layer

Each subdirectory contains a handler entrypoint that mirrors how AWS Lambda would execute a governed tool action.

In local development the ``tool_registry`` invokes these handlers in-process (see ``tool_registry/tools``). In AWS, API Gateway or EventBridge would route to these functions with least-privilege IAM roles.

Security notes:

- Do not embed secrets in code; use environment variables and AWS Secrets Manager.
- Production deploy and rollback handlers must remain approval-gated at the registry layer.
