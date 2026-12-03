"""Logging MCP HTTP: uvicorn.access con AccessFormatter; mcp.server.* con JSON."""

from __future__ import annotations

import json
import logging
import logging.config

import pytest

from app.logging import build_uvicorn_log_config, configure_mcp_stdio_logging


def test_mcp_server_logger_no_access_formatter_error(capsys: pytest.CaptureFixture[str]) -> None:
    configure_mcp_stdio_logging("INFO")
    logging.config.dictConfig(build_uvicorn_log_config("INFO"))
    logger = logging.getLogger("mcp.server.streamable_http_manager")
    message = "StreamableHTTP session manager started"
    logger.info(message)

    captured = capsys.readouterr()
    assert captured.err
    payload = json.loads(captured.err.strip().splitlines()[-1])
    assert payload["logger"] == "mcp.server.streamable_http_manager"
    assert payload["message"] == message
    assert "--- Logging error ---" not in captured.err