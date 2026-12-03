"""buscar_contrapartes (tool MCP): normalización de país, tipo y canal."""

from __future__ import annotations

import json
import uuid

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import get_pool
from app.mcp.server import tool_buscar_contrapartes
from tests.db_ephemeral import ephemeral_migrated_database


@pytest.fixture(scope="module")
def buscar_case_db():
    with ephemeral_migrated_database("integration_mapper_mcp_buscar_case_") as conninfo:
        yield conninfo


def _seed_mx_bank_api(conn) -> None:
    slug = f"banco-case-mx-{uuid.uuid4().hex[:8]}"
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO survey_runs (status, finished_at, config)
            VALUES ('success', now(), '{}'::jsonb)
            RETURNING id
            """
        )
        run_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparties (slug, country, kind)
            VALUES (%s, 'MX', 'financial')
            RETURNING id
            """,
            (slug,),
        )
        cp_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
            VALUES (%s, %s, %s, 'bank')
            """,
            (cp_id, run_id, "Banco Case México"),
        )
        cur.execute(
            "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'api') RETURNING id",
            (cp_id,),
        )
        ch_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO channel_versions (channel_id, run_id, status, details)
            VALUES (%s, %s, 'active', '{}'::jsonb)
            """,
            (ch_id, run_id),
        )


def test_buscar_acepta_pais_y_canal_en_distinta_capitulacion(
    buscar_case_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", buscar_case_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(buscar_case_db, autocommit=True) as conn:
        _seed_mx_bank_api(conn)

    for pais in ("mx", "MX", "Mx"):
        payload = json.loads(tool_buscar_contrapartes(pais=pais, tipo="BANK", canal="API", limite=10))
        assert payload.get("error") is not True
        assert payload["total"] == 1
        assert payload["items"][0]["nombre"] == "Banco Case México"


def test_buscar_rechaza_pais_invalido_con_mensaje_claro() -> None:
    payload = json.loads(tool_buscar_contrapartes(pais="  ar ", limite=5))
    assert payload["error"] is True
    assert "UY" in payload["mensaje"] or "MX" in payload["mensaje"]
    assert payload["como_corregir"]