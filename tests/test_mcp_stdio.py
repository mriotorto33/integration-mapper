"""Subproceso MCP stdio: stdout solo JSON-RPC (logs en stderr)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time

import pytest

from tests.db_ephemeral import ephemeral_migrated_database


def _read_stdout_lines(pipe, bucket: list[str], stop: threading.Event) -> None:
    try:
        for line in pipe:
            line = line.rstrip("\n\r")
            if line:
                bucket.append(line)
            if stop.is_set():
                break
    finally:
        pipe.close()


def _send(proc: subprocess.Popen[str], msg: dict) -> None:
    assert proc.stdin is not None
    proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
    proc.stdin.flush()


def _wait_for_id(stdout_lines: list[str], req_id: int, timeout: float = 15.0) -> dict:
    deadline = time.monotonic() + timeout
    seen = 0
    while time.monotonic() < deadline:
        while seen < len(stdout_lines):
            line = stdout_lines[seen]
            seen += 1
            obj = json.loads(line)
            assert "jsonrpc" in obj
            if obj.get("id") == req_id and "result" in obj:
                return obj
            if obj.get("id") == req_id and "error" in obj:
                pytest.fail(f"MCP error id={req_id}: {obj['error']}")
        time.sleep(0.05)
    pytest.fail(f"Sin respuesta JSON-RPC para id={req_id} en {timeout}s")


@pytest.fixture(scope="module")
def mcp_stdio_db():
    with ephemeral_migrated_database("integration_mapper_mcp_stdio_") as conninfo:
        yield conninfo


def test_stdio_stdout_solo_jsonrpc(mcp_stdio_db: str) -> None:
    if not os.environ.get("TEST_DATABASE_URL"):
        pytest.skip("TEST_DATABASE_URL no configurada")

    env = {
        **os.environ,
        "DATABASE_URL": mcp_stdio_db,
        "LOG_LEVEL": "DEBUG",
    }
    proc = subprocess.Popen(
        [sys.executable, "-m", "app.mcp", "--stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True,
        bufsize=1,
    )
    stdout_lines: list[str] = []
    stop = threading.Event()
    reader = threading.Thread(
        target=_read_stdout_lines,
        args=(proc.stdout, stdout_lines, stop),
        daemon=True,
    )
    reader.start()

    try:
        _send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "pytest", "version": "1.0"},
                },
            },
        )
        _wait_for_id(stdout_lines, 1)

        _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})

        _send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "buscar_contrapartes",
                    "arguments": {"pais": "UY", "limite": 1},
                },
            },
        )
        _wait_for_id(stdout_lines, 2)

        for line in stdout_lines:
            obj = json.loads(line)
            assert "jsonrpc" in obj, f"stdout no es JSON-RPC: {line[:200]!r}"
            assert "level" not in obj and "logger" not in obj, f"parece log JSON en stdout: {line[:200]!r}"
    finally:
        stop.set()
        if proc.stdin:
            proc.stdin.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)