from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from app.config import reset_settings_cache
from app.integration.extract_api_spec.__main__ import main

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "integration"
SOURCES = FIXTURES / "sources_extract_cli.yaml"


@pytest.fixture(autouse=True)
def _offline_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DISCOVERY_OFFLINE", "true")
    reset_settings_cache()


def test_main_dry_run_offline(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(
        [
            "--dry-run",
            "--source-ids",
            "uy-prometeo-pypi,missing-fixture",
            "--sources-path",
            str(SOURCES),
        ]
    )
    out = capsys.readouterr().out
    assert code == 0
    assert "Costo estimado USD:" in out
    assert "Fuentes fallidas:" in out
    assert "missing-fixture" in out
    assert "fixture ausente" in out


def test_main_normal_offline(capsys: pytest.CaptureFixture[str]) -> None:
    with (
        patch("app.integration.extract_api_spec.__main__.get_pool", lambda _s: None),
        patch("app.integration.extract_api_spec.__main__.close_pool", lambda: None),
        patch(
            "app.integration.extract_api_spec.runner.insert_api_spec",
        ) as insert_mock,
    ):
        code = main(
            [
                "--source-ids",
                "uy-prometeo-pypi,missing-fixture",
                "--sources-path",
                str(SOURCES),
            ]
        )
    out = capsys.readouterr().out
    assert code == 0
    assert "DISCOVERY_OFFLINE, sin PostgreSQL" in out
    assert "uy-prometeo-pypi" in out
    insert_mock.assert_not_called()
    assert "Fuentes fallidas:" in out
    assert "missing-fixture" in out