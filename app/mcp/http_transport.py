"""Transporte streamable HTTP de FastMCP con token Bearer."""

from __future__ import annotations

import sys

from starlette.requests import Request
from starlette.responses import JSONResponse

from app.config import get_settings
from app.mcp.http_auth import BearerTokenMiddleware
from app.mcp.server import mcp

_http_routes_registered = False
_http_app_token: str | None = None


def resolve_mcp_token_from_settings() -> str | None:
    raw = get_settings().mcp_http_token
    if raw is None:
        return None
    token = raw.strip()
    if not token or token.upper().startswith("REEMPLAZAR"):
        return None
    return token


def require_mcp_token_or_exit() -> str:
    token = resolve_mcp_token_from_settings()
    if token is None:
        print(
            "MCP_TOKEN no configurado: definí MCP_TOKEN en .env "
            "(mínimo 8 caracteres; no uses el placeholder de .env.example).",
            file=sys.stderr,
        )
        raise SystemExit(2)
    if len(token) < 8:
        print("MCP_TOKEN demasiado corto (mínimo 8 caracteres).", file=sys.stderr)
        raise SystemExit(2)
    return token


def _register_public_routes() -> None:
    global _http_routes_registered
    if _http_routes_registered:
        return

    @mcp.custom_route("/health", methods=["GET"])
    async def health_check(_request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok"})

    _http_routes_registered = True


def build_streamable_http_app(*, token: str, reset_session_manager: bool = False):
    """ASGI app: FastMCP streamable HTTP + /health pública + Bearer en el resto."""
    global _http_app_token
    _register_public_routes()
    mcp.settings.json_response = True
    if reset_session_manager:
        mcp._session_manager = None
    inner = mcp.streamable_http_app()
    _http_app_token = token
    return BearerTokenMiddleware(inner, token)


def configure_bind(host: str, port: int) -> None:
    mcp.settings.host = host
    mcp.settings.port = port


def run_http(*, host: str, port: int, token: str, log_level: str = "INFO") -> None:
    import uvicorn

    from app.logging import build_uvicorn_log_config

    configure_bind(host, port)
    app = build_streamable_http_app(token=token)
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level=log_level.lower(),
        access_log=True,
        log_config=build_uvicorn_log_config(log_level),
    )