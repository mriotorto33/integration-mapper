"""Servidor MCP provisional por HTTP (health + autenticación por token)."""

from __future__ import annotations

import hmac

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings
from app.logging import setup_logging

security = HTTPBearer(auto_error=False)

app = FastAPI(title="integration-mapper-mcp", version="0.1.0")


def verify_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> None:
    settings = get_settings()
    expected = settings.mcp_http_token
    if expected is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="MCP no configurado")
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No autorizado")
    provided = credentials.credentials
    if not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No autorizado")


@app.on_event("startup")
def _startup() -> None:
    import sys

    settings = get_settings()
    setup_logging(settings.log_level, stream=sys.stderr)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root(_: None = Depends(verify_token)) -> dict[str, str]:
    return {"service": "mcp", "message": "provisorio — usar py -m app.mcp --http para MCP real"}