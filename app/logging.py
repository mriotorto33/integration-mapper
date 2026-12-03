"""Logging JSON a stdout, con enmascaramiento de secretos."""

from __future__ import annotations

import json
import logging
import re
import sys
from datetime import UTC, datetime
from typing import Any, TextIO

SECRET_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"sk-ant-[A-Za-z0-9_-]+", re.IGNORECASE),
    re.compile(r"sk-[A-Za-z0-9]{20,}", re.IGNORECASE),
    re.compile(r"Bearer\s+[A-Za-z0-9._~+/=-]+", re.IGNORECASE),
    re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[=:]\s*\S+"),
]

MASK = "***REDACTED***"


def mask_secrets(text: str) -> str:
    result = text
    for pattern in SECRET_PATTERNS:
        if pattern.pattern.startswith("(?i)(api"):
            result = pattern.sub(lambda m: f"{m.group(1)}={MASK}", result)
        elif "Bearer" in pattern.pattern:
            result = pattern.sub("Bearer " + MASK, result)
        else:
            result = pattern.sub(MASK, result)
    return result


def _sanitize(value: Any) -> Any:
    if isinstance(value, str):
        return mask_secrets(value)
    if isinstance(value, dict):
        return {k: _sanitize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_sanitize(v) for v in value]
    return value


_LOG_RECORD_SKIP = frozenset(
    {
        "args",
        "asctime",
        "created",
        "exc_info",
        "exc_text",
        "filename",
        "funcName",
        "levelname",
        "levelno",
        "lineno",
        "module",
        "msecs",
        "message",
        "msg",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "stack_info",
        "thread",
        "threadName",
        "taskName",
    }
)


class JsonLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": mask_secrets(record.getMessage()),
        }
        if record.exc_info:
            payload["exception"] = mask_secrets(self.formatException(record.exc_info))
        for key, value in record.__dict__.items():
            if key not in _LOG_RECORD_SKIP:
                payload[key] = _sanitize(value)
        return json.dumps(payload, ensure_ascii=False)


def setup_logging(level: str = "INFO", *, stream: TextIO | None = None) -> None:
    target = stream if stream is not None else sys.stdout
    root = logging.getLogger()
    root.handlers.clear()
    handler = logging.StreamHandler(target)
    handler.setFormatter(JsonLogFormatter())
    root.addHandler(handler)
    root.setLevel(level.upper())
    root.propagate = False


def build_uvicorn_log_config(level: str = "INFO") -> dict[str, Any]:
    """Solo ``uvicorn.access`` usa AccessFormatter; el resto del árbol uvicorn, JSON del repo."""
    level_upper = level.upper()
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {
                "()": "app.logging.JsonLogFormatter",
            },
            "access": {
                "()": "uvicorn.logging.AccessFormatter",
                "fmt": '%(levelprefix)s %(client_addr)s - "%(request_line)s" %(status_code)s',
                "use_colors": None,
            },
        },
        "handlers": {
            "default": {
                "formatter": "json",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stderr",
            },
            "access": {
                "formatter": "access",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stderr",
            },
        },
        "loggers": {
            "uvicorn": {"handlers": ["default"], "level": level_upper, "propagate": False},
            "uvicorn.error": {"level": level_upper, "propagate": True},
            "uvicorn.access": {"handlers": ["access"], "level": level_upper, "propagate": False},
        },
    }


def configure_mcp_stdio_logging(level: str = "WARNING") -> None:
    """Todo el logging (app + mcp.*) va a stderr para no romper JSON-RPC en stdout."""
    setup_logging(level, stream=sys.stderr)
    for logger_name in (
        "mcp",
        "mcp.server",
        "mcp.server.lowlevel",
        "mcp.server.lowlevel.server",
        "mcp.server.fastmcp",
        "uvicorn",
        "uvicorn.error",
        "uvicorn.access",
    ):
        child = logging.getLogger(logger_name)
        child.handlers.clear()
        child.propagate = True
        child.setLevel(level.upper())