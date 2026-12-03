"""MCP streamable HTTP: auth Bearer, /health y tools/list."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time

import httpx
import pytest
from starlette.testclient import TestClient

from app.config import get_settings, reset_settings_cache
import psycopg

from app.mcp.http_transport import build_streamable_http_app, resolve_mcp_token_from_settings

TOKEN = "test-mcp-token-local-only-32chars"
MCP_PATH = "/mcp"
HEADERS_JSON = {
    "Accept": "application/json, text/event-stream",
    "Content-Type": "application/json",
}


@pytest.fixture(scope="module")
def mcp_client():
    app = build_streamable_http_app(token=TOKEN, reset_session_manager=True)
    with TestClient(app, base_url="http://127.0.0.1:8000") as client:
        yield client


def test_health_sin_token(mcp_client: TestClient) -> None:
    assert mcp_client.get("/health").json() == {"status": "ok"}


def test_mcp_401_sin_token(mcp_client: TestClient) -> None:
    r = mcp_client.post(MCP_PATH, json={"jsonrpc": "2.0", "id": 1, "method": "ping"})
    assert r.status_code == 401
    assert TOKEN not in (r.text or "")
    assert "Bearer" not in (r.text or "")


def test_mcp_401_token_incorrecto(mcp_client: TestClient) -> None:
    headers = {**HEADERS_JSON, "Authorization": "Bearer token-incorrecto-demo"}
    r = mcp_client.post(MCP_PATH, headers=headers, json={"jsonrpc": "2.0", "id": 1, "method": "ping"})
    assert r.status_code == 401
    assert "token-incorrecto" not in (r.text or "")


def test_tools_list_cuatro_herramientas(mcp_client: TestClient) -> None:
    auth = {**HEADERS_JSON, "Authorization": f"Bearer {TOKEN}"}
    init = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "1.0"},
        },
    }
    r1 = mcp_client.post(MCP_PATH, headers=auth, json=init)
    assert r1.status_code == 200, r1.text
    session_id = r1.headers.get("mcp-session-id")
    assert session_id

    session_headers = {
        **auth,
        "mcp-session-id": session_id,
        "mcp-protocol-version": "2024-11-05",
    }
    mcp_client.post(
        MCP_PATH,
        headers=session_headers,
        json={"jsonrpc": "2.0", "method": "notifications/initialized"},
    )

    r3 = mcp_client.post(
        MCP_PATH,
        headers=session_headers,
        json={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    )
    assert r3.status_code == 200, r3.text
    body = r3.json()
    tools = body["result"]["tools"]
    names = sorted(t["name"] for t in tools)
    assert names == [
        "buscar_contrapartes",
        "cambios_recientes",
        "canales",
        "integracion",
    ]


def test_arranque_http_falla_sin_token() -> None:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("MCP_TOKEN", "MCP_HTTP_TOKEN")
    }
    env["DATABASE_URL"] = os.environ["DATABASE_URL"]
    # Vacío en el entorno del hijo anula un MCP_TOKEN definido solo en .env local.
    env["MCP_TOKEN"] = ""
    env["MCP_HTTP_TOKEN"] = ""
    result = subprocess.run(
        [sys.executable, "-m", "app.mcp", "--http"],
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 2
    assert "MCP_TOKEN" in result.stderr
    assert TOKEN not in result.stderr


def test_token_desde_get_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MCP_TOKEN", TOKEN)
    monkeypatch.delenv("MCP_HTTP_TOKEN", raising=False)
    reset_settings_cache()
    assert resolve_mcp_token_from_settings() == TOKEN


def test_settings_mcp_host_port_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MCP_TOKEN", TOKEN)
    reset_settings_cache()
    s = get_settings()
    assert s.mcp_host == "127.0.0.1"
    assert s.mcp_port == 8000


def _free_tcp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_until_ok(url: str, *, timeout: float = 30.0) -> None:
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            r = httpx.get(url, timeout=1.0)
            if r.status_code == 200:
                return
        except httpx.HTTPError as exc:
            last_error = exc
        time.sleep(0.15)
    msg = f"Sin respuesta 200 en {url} tras {timeout}s"
    if last_error:
        msg += f" (último error: {last_error})"
    pytest.fail(msg)


def _postgres_reachable(db_url: str) -> bool:
    try:
        with psycopg.connect(db_url, connect_timeout=2):
            pass
        return True
    except psycopg.Error:
        return False


def test_http_live_subproceso_auth() -> None:
    db_url = os.environ.get("TEST_DATABASE_URL") or os.environ.get("DATABASE_URL")
    if not db_url or not _postgres_reachable(db_url):
        pytest.skip("PostgreSQL no disponible para levantar el pool del subproceso HTTP")

    port = _free_tcp_port()
    base = f"http://127.0.0.1:{port}"
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("MCP_TOKEN", "MCP_HTTP_TOKEN", "MCP_PORT", "MCP_HOST")
    }
    env.update(
        {
            "DATABASE_URL": db_url,
            "MCP_TOKEN": TOKEN,
            "MCP_HOST": "127.0.0.1",
            "MCP_PORT": str(port),
            "LOG_LEVEL": "WARNING",
        }
    )
    proc = subprocess.Popen(
        [sys.executable, "-m", "app.mcp", "--http"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        _wait_until_ok(f"{base}/health")
        r_health = httpx.get(f"{base}/health", timeout=3.0)
        assert r_health.status_code == 200
        assert r_health.json() == {"status": "ok"}

        init = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "live-test", "version": "1"},
            },
        }
        r_no = httpx.post(f"{base}{MCP_PATH}", json=init, timeout=3.0)
        assert r_no.status_code == 401

        bad_headers = {"Authorization": "Bearer token-incorrecto-demo"}
        r_bad = httpx.post(f"{base}{MCP_PATH}", headers=bad_headers, json=init, timeout=3.0)
        assert r_bad.status_code == 401
        assert TOKEN not in r_bad.text

        good_headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
        }
        r_ok = httpx.post(f"{base}{MCP_PATH}", headers=good_headers, json=init, timeout=5.0)
        assert r_ok.status_code == 200, r_ok.text
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)