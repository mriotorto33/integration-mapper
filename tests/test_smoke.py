import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings, reset_settings_cache
from app.logging import mask_secrets
from app.mock_source import app as mock_app


def test_settings_load_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MCP_TOKEN", "test-mcp-token-local-only-32chars")
    reset_settings_cache()
    settings = get_settings()
    assert isinstance(settings, Settings)
    assert settings.mcp_http_token is not None
    assert settings.mcp_http_token.startswith("test-mcp")


def test_mask_secrets_redacts_patterns() -> None:
    raw = "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.testtoken and sk-ant-api03-abcdefghijklmnopqrstuvwxyz"
    masked = mask_secrets(raw)
    assert "eyJhbGci" not in masked
    assert "sk-ant-api03" not in masked
    assert "***REDACTED***" in masked


def test_mock_source_health() -> None:
    client = TestClient(mock_app)
    assert client.get("/health").json()["status"] == "ok"


def test_check_secrets_script_passes_on_repo() -> None:
    import subprocess
    import sys
    from pathlib import Path

    script = Path(__file__).resolve().parent.parent / "scripts" / "check_secrets.py"
    result = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr