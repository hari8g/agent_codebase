"""CloudWatch-style structured log configuration for local and AWS runtimes."""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any


def cloudwatch_formatter(record: logging.LogRecord) -> str:
    """Format log record as a JSON line compatible with CloudWatch Logs Insights."""
    payload: dict[str, Any] = {
        "timestamp": datetime.now(tz=UTC).isoformat(),
        "level": record.levelname,
        "logger": record.name,
        "message": record.getMessage(),
    }
    if record.exc_info:
        payload["exception"] = logging.Formatter().formatException(record.exc_info)
    return json.dumps(payload, default=str)


class JsonStreamHandler(logging.StreamHandler):
    """Emit JSON lines to stdout for agent and API processes."""

    def format(self, record: logging.LogRecord) -> str:  # type: ignore[override]
        return cloudwatch_formatter(record)


def configure_structured_logging(level: int = logging.INFO) -> None:
    """Attach JSON stdout handler to root logger (idempotent for local dev)."""
    root = logging.getLogger()
    root.setLevel(level)
    if not any(isinstance(h, JsonStreamHandler) for h in root.handlers):
        handler = JsonStreamHandler(sys.stdout)
        handler.setLevel(level)
        root.addHandler(handler)
