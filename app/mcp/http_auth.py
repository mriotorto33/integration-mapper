"""Autenticación Bearer por token compartido (MCP HTTP)."""

from __future__ import annotations

import hmac
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from starlette.types import ASGIApp, Message, Receive, Scope, Send

_UNAUTHORIZED_BODY = b'{"detail":"No autorizado"}'
_HEALTH_PATH = "/health"


def _parse_bearer(scope: Scope) -> str | None:
    for raw_key, raw_val in scope.get("headers") or []:
        if raw_key.lower() == b"authorization":
            value = raw_val.decode("latin-1")
            scheme, _, token = value.partition(" ")
            if scheme.lower() == "bearer" and token.strip():
                return token.strip()
            return None
    return None


async def _send_401(send: Send) -> None:
    await send(
        {
            "type": "http.response.start",
            "status": 401,
            "headers": [
                [b"content-type", b"application/json; charset=utf-8"],
                [b"www-authenticate", b'Bearer realm="integration-mapper-mcp"'],
            ],
        }
    )
    await send({"type": "http.response.body", "body": _UNAUTHORIZED_BODY})


class BearerTokenMiddleware:
    """Exige Bearer token en todas las rutas salvo GET /health."""

    def __init__(self, app: ASGIApp, expected_token: str) -> None:
        self.app = app
        self._expected = expected_token.encode("utf-8")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        method = scope.get("method", "GET").upper()
        if path == _HEALTH_PATH and method == "GET":
            await self.app(scope, receive, send)
            return

        provided = _parse_bearer(scope)
        if provided is None:
            await _send_401(send)
            return
        if not hmac.compare_digest(provided.encode("utf-8"), self._expected):
            await _send_401(send)
            return

        await self.app(scope, receive, send)