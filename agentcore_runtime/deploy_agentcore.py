"""Non-destructive scaffold for packaging and publishing the AgentCore runtime.

Steps to complete for a real deployment (TODO placeholders only):

1. Package ``agentcore_runtime`` + ``langgraph_agent`` + dependencies into a wheel or zip.
2. Upload artifact to your private artifact repository (S3/CodeArtifact).
3. Create or update the AgentCore runtime with the published artifact version.
4. Configure environment variables from AWS Secrets Manager / SSM Parameter Store.
5. Attach IAM execution roles with least-privilege access to the tool registry endpoint.

This script intentionally performs **no** network calls and **no** destructive actions.
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path


def package_placeholder() -> Path:
    """Create a temporary directory layout mirroring a deployable bundle."""

    tmp = Path(tempfile.mkdtemp(prefix="agentcore_pkg_"))
    (tmp / "README.txt").write_text("TODO: add packaged runtime wheel here.\n", encoding="utf-8")
    return tmp


def main() -> None:
    out = package_placeholder()
    print(f"Prepared placeholder package directory at: {out}")
    print("TODO: upload package, update AgentCore runtime, configure secrets.")
    shutil.rmtree(out, ignore_errors=True)


if __name__ == "__main__":
    main()
