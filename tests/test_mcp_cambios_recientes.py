"""cambios_recientes: prioridad canal, totales y truncado."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.mcp.pagination import MAX_LIMITE
from app.mcp.services import cambios_recientes
from tests.db_ephemeral import ephemeral_migrated_database

DESDE = datetime(2026, 11, 18, tzinfo=timezone.utc)


@pytest.fixture
def cambios_db():
    with ephemeral_migrated_database("integration_mapper_cambios_") as conninfo:
        yield conninfo


def _insert_run(cur) -> int:
    cur.execute(
        """
        INSERT INTO survey_runs (status, finished_at, config)
        VALUES ('success', now(), '{}'::jsonb)
        RETURNING id
        """
    )
    return int(cur.fetchone()[0])


def _seed_canales_antes_que_contrapartes(conn) -> None:
    with conn.cursor() as cur:
        run_id = _insert_run(cur)
        canal_at = DESDE + timedelta(hours=2)
        cp_nuevo = DESDE + timedelta(days=2)
        cur.execute(
            """
            INSERT INTO change_log (
                run_id, subject_type, subject_id, change_type, before, after, detected_at
            )
            VALUES (%s, 'channel', 1, 'added', NULL, '{}'::jsonb, %s)
            """,
            (run_id, canal_at),
        )
        cur.execute(
            """
            INSERT INTO change_log (
                run_id, subject_type, subject_id, change_type, before, after, detected_at
            )
            VALUES (%s, 'counterparty', 99, 'modified', NULL, '{}'::jsonb, %s)
            """,
            (run_id, cp_nuevo),
        )


def _seed_muchos_canales(conn, n: int) -> None:
    with conn.cursor() as cur:
        run_id = _insert_run(cur)
        for i in range(n):
            detected = DESDE + timedelta(minutes=i)
            cur.execute(
                """
                INSERT INTO change_log (
                    run_id, subject_type, subject_id, change_type, before, after, detected_at
                )
                VALUES (%s, 'channel_version', %s, 'added', NULL, '{}'::jsonb, %s)
                """,
                (run_id, 10_000 + i, detected),
            )


def test_canales_antes_que_contrapartes_y_total(
    cambios_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", cambios_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(cambios_db, autocommit=True) as conn:
        _seed_canales_antes_que_contrapartes(conn)

    out = cambios_recientes("2026-11-18")
    assert out["total"] == 2
    assert out["devueltos"] == 2
    assert out["truncado"] is False
    assert out["items"][0]["subject_type"] in ("channel", "channel_version")
    assert out["items"][1]["subject_type"] == "counterparty"
    close_pool()


def test_truncado_y_sugerencia_con_tope_de_canales(
    cambios_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", cambios_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(cambios_db, autocommit=True) as conn:
        _seed_muchos_canales(conn, MAX_LIMITE + 3)

    out = cambios_recientes("2026-11-18")
    assert out["total"] == MAX_LIMITE + 3
    assert out["devueltos"] == MAX_LIMITE
    assert out["truncado"] is True
    assert "sugerencia" in out
    assert all(i["subject_type"] in ("channel", "channel_version") for i in out["items"])
    close_pool()


def test_incluir_contrapartes_false_excluye_del_total(
    cambios_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", cambios_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(cambios_db, autocommit=True) as conn:
        _seed_canales_antes_que_contrapartes(conn)

    out = cambios_recientes("2026-11-18", incluir_contrapartes=False)
    assert out["total"] == 1
    assert out["devueltos"] == 1
    assert out["items"][0]["subject_type"] in ("channel", "channel_version")
    close_pool()