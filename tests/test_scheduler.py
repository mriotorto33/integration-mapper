"""Scheduler: lock, ciclos en DB y orquestación sin red."""

from __future__ import annotations

from unittest.mock import patch

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, connection, get_pool
from app.scheduler import (
    SURVEY_EXIT_COMPLETED_PARTIAL,
    SURVEY_EXIT_CONFIG,
    _run_survey,
    _survey_cycle_notes_and_errors,
    run_scheduler_cycle,
)
from app.scheduler_cycles import SCHEDULER_ADVISORY_LOCK_KEY, get_cycle
from tests.db_ephemeral import ephemeral_migrated_database


@pytest.fixture(scope="module")
def scheduler_db():
    with ephemeral_migrated_database("integration_mapper_scheduler_") as conninfo:
        yield conninfo


def test_advisory_lock_exclusivo(scheduler_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", scheduler_db)
    reset_settings_cache()
    get_pool(get_settings())
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_try_advisory_lock(%s)", (SCHEDULER_ADVISORY_LOCK_KEY,))
            assert cur.fetchone()["pg_try_advisory_lock"] is True
        # la primera conexión sigue tomada: el pool tiene que dar otra sesión
        with connection() as conn2:
            with conn2.cursor() as cur2:
                cur2.execute("SELECT pg_try_advisory_lock(%s)", (SCHEDULER_ADVISORY_LOCK_KEY,))
                assert cur2.fetchone()["pg_try_advisory_lock"] is False
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_unlock(%s)", (SCHEDULER_ADVISORY_LOCK_KEY,))
    with psycopg.connect(scheduler_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_unlock_all()")
    close_pool()


def test_ciclo_sin_anthropic_salta_survey(
    scheduler_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", scheduler_db)
    monkeypatch.setenv("DISCOVERY_OFFLINE", "true")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    reset_settings_cache()
    get_pool(get_settings())

    with patch("app.scheduler._run_generate_api_all", return_value=[]):
        cycle_id = run_scheduler_cycle()
    assert cycle_id is not None
    row = get_cycle(cycle_id)
    assert row is not None
    assert row["status"] == "success"
    assert row["survey_skipped"] is True
    close_pool()


def test_ciclo_registra_parcial_si_generate_falla(
    scheduler_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", scheduler_db)
    monkeypatch.setenv("DISCOVERY_OFFLINE", "true")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-scheduler-only-not-real")
    reset_settings_cache()
    get_pool(get_settings())

    with patch("app.discovery.survey.__main__.main", return_value=0):
        with patch("app.scheduler._run_generate_api_all", return_value=["generate_api x exit=1"]):
            cycle_id = run_scheduler_cycle()
    assert cycle_id is not None
    row = get_cycle(cycle_id)
    assert row["status"] == "partial"
    assert "generate_api" in (row.get("error") or "")
    close_pool()


def test_ciclo_omite_si_lock_ocupado(scheduler_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", scheduler_db)
    reset_settings_cache()
    get_pool(get_settings())
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_lock(%s)", (SCHEDULER_ADVISORY_LOCK_KEY,))
        assert run_scheduler_cycle() is None
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_unlock(%s)", (SCHEDULER_ADVISORY_LOCK_KEY,))
    close_pool()


def test_run_on_start_default_false(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SCHEDULER_RUN_ON_START", raising=False)
    reset_settings_cache()
    assert get_settings().scheduler_run_on_start is False


def test_interval_default_1440(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SCHEDULER_INTERVAL_MINUTES", raising=False)
    reset_settings_cache()
    assert get_settings().scheduler_interval_minutes == 1440


def test_run_survey_omitido_por_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-scheduler-only-not-real")
    monkeypatch.setenv("SCHEDULER_SKIP_SURVEY", "true")
    reset_settings_cache()
    with patch("app.discovery.survey.__main__.main") as survey_main:
        assert _run_survey() is None
        survey_main.assert_not_called()


def test_run_survey_omitido_sin_clave_en_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    monkeypatch.setenv("SCHEDULER_SKIP_SURVEY", "false")
    reset_settings_cache()
    with patch("app.discovery.survey.__main__.main") as survey_main:
        assert _run_survey() is None
        survey_main.assert_not_called()


def test_survey_completed_partial_es_nota_no_error() -> None:
    notes, errors = _survey_cycle_notes_and_errors(SURVEY_EXIT_COMPLETED_PARTIAL)
    assert "relevamiento parcial por tope" in notes
    assert not errors


def test_survey_fallo_real_es_error() -> None:
    notes, errors = _survey_cycle_notes_and_errors(SURVEY_EXIT_CONFIG)
    assert not notes
    assert errors == ["survey exit=2"]


def test_ciclo_survey_parcial_topes_success(
    scheduler_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", scheduler_db)
    monkeypatch.setenv("DISCOVERY_OFFLINE", "true")
    reset_settings_cache()
    get_pool(get_settings())
    with patch("app.scheduler._run_survey", return_value=SURVEY_EXIT_COMPLETED_PARTIAL):
        with patch("app.scheduler._run_generate_api_all", return_value=[]):
            cycle_id = run_scheduler_cycle()
    row = get_cycle(cycle_id)
    assert row["status"] == "success"
    assert "relevamiento parcial por tope" in (row.get("error") or "")
    close_pool()


def test_ciclo_survey_fallo_real_partial(
    scheduler_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", scheduler_db)
    monkeypatch.setenv("DISCOVERY_OFFLINE", "true")
    reset_settings_cache()
    get_pool(get_settings())
    with patch("app.scheduler._run_survey", return_value=SURVEY_EXIT_CONFIG):
        with patch("app.scheduler._run_generate_api_all", return_value=[]):
            cycle_id = run_scheduler_cycle()
    row = get_cycle(cycle_id)
    assert row["status"] == "partial"
    assert "survey exit=2" in (row.get("error") or "")
    close_pool()