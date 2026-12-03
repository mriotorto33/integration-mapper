"""Tests herramientas MCP (solo lectura) con base efímera."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import get_pool
from app.mcp.errors import McpToolError
from app.mcp.pagination import MAX_LIMITE
from app.mcp.resolver import resolve_contraparte
from app.mcp.services import buscar_contrapartes, cambios_recientes, canales, integracion
from tests.db_ephemeral import ephemeral_migrated_database


@pytest.fixture(scope="module")
def mcp_tools_temp_db():
    with ephemeral_migrated_database("integration_mapper_mcp_") as conninfo:
        yield conninfo


def _seed_mx_bank_api(conn, *, slug: str | None = None) -> int:
    slug = slug or f"banco-demo-mx-{uuid.uuid4().hex[:8]}"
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
            RETURNING id
            """,
            (cp_id, run_id, "Banco Demo México"),
        )
        cv_id = int(cur.fetchone()[0])
        cur.execute(
            "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'api') RETURNING id",
            (cp_id,),
        )
        ch_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO channel_versions (channel_id, run_id, status, details)
            VALUES (%s, %s, 'active', '{"proposito": "extractos"}'::jsonb)
            RETURNING id
            """,
            (ch_id, run_id),
        )
        cur.execute(
            """
            INSERT INTO evidence (subject_type, subject_version_id, claim, source_url, quote, quote_verified)
            VALUES ('counterparty_version', %s, 'nombre', 'https://example.test/banco', 'Banco Demo México', true)
            """,
            (cv_id,),
        )
    return cp_id


def _seed_uy_erp(conn) -> None:
    slug = f"erp-uy-{uuid.uuid4().hex[:8]}"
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
            VALUES (%s, 'UY', 'management_system')
            RETURNING id
            """,
            (slug,),
        )
        cp2 = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
            VALUES (%s, %s, %s, 'erp')
            """,
            (cp2, run_id, "ERP Uruguay S.A."),
        )


def test_buscar_filtros_combinados_mx_bank_api(mcp_tools_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mcp_tools_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(mcp_tools_temp_db, autocommit=True) as conn:
        _seed_mx_bank_api(conn)
        _seed_uy_erp(conn)

    out = buscar_contrapartes(pais="MX", tipo="bank", canal="api", limite=10, offset=0)
    assert out["total"] == 1
    assert out["items"][0]["nombre"] == "Banco Demo México"
    assert out["items"][0]["procedencia"]["source_url"] == "https://example.test/banco"

    out2 = buscar_contrapartes(pais="UY", tipo="erp", canal="api")
    assert out2["total"] == 0


def test_resolve_bcu_alias(mcp_tools_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mcp_tools_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(mcp_tools_temp_db, autocommit=True) as conn:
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
                VALUES ('bcu', 'UY', 'financial')
                RETURNING id
                """
            )
            cp_id = int(cur.fetchone()[0])
            cur.execute(
                """
                INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
                VALUES (%s, %s, 'Banco Central del Uruguay (BCU)', 'bank')
                """,
                (cp_id, run_id),
            )
            cur.execute(
                "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'email') RETURNING id",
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

    resolved = resolve_contraparte("BCU")
    assert resolved.canonical_name == "Banco Central del Uruguay (BCU)"
    ch = canales("BCU")
    assert ch["canales"][0]["tipo"] == "email"


def test_integracion_api_sin_guia(mcp_tools_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mcp_tools_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(mcp_tools_temp_db, autocommit=True) as conn:
        _seed_mx_bank_api(conn)

    out = integracion("Banco Demo México", "api")
    assert out["guia_disponible"] is False
    assert "No hay guía" in out["mensaje"]


def test_paginacion_y_tope(mcp_tools_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mcp_tools_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(mcp_tools_temp_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO survey_runs (status, finished_at, config)
                VALUES ('success', now(), '{}'::jsonb)
                RETURNING id
                """
            )
            run_id = int(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    """
                    INSERT INTO counterparties (slug, country, kind)
                    VALUES (%s, 'UY', 'financial')
                    RETURNING id
                    """,
                    (f"cp-pag-{i}",),
                )
                cp = int(cur.fetchone()[0])
                cur.execute(
                    """
                    INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
                    VALUES (%s, %s, %s, 'bank')
                    """,
                    (cp, run_id, f"Paginación UY {i}"),
                )

    page0 = buscar_contrapartes(pais="UY", limite=2, offset=0)
    assert page0["limite"] == 2
    assert page0["hay_mas"] is True
    assert len(page0["items"]) == 2

    big = buscar_contrapartes(pais="UY", limite=999, offset=0)
    assert big["limite"] == MAX_LIMITE


def test_cambios_recientes_formato(mcp_tools_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mcp_tools_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(mcp_tools_temp_db, autocommit=True) as conn:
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
                INSERT INTO change_log (run_id, subject_type, subject_id, change_type, before, after, detected_at)
                VALUES (%s, 'channel_version', 1, 'added', NULL, '{"status":"active"}'::jsonb, %s)
                """,
                (run_id, datetime(2026, 11, 5, tzinfo=timezone.utc)),
            )

    out = cambios_recientes("2026-11-01")
    assert out["total"] >= 1
    assert out["items"][0]["change_type"] == "added"


def test_canales_nota_y_afirmacion(mcp_tools_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mcp_tools_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    nota = "archivo cargado por el portal Itaú Link"
    with psycopg.connect(mcp_tools_temp_db, autocommit=True) as conn:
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
                VALUES ('itau-nota', 'UY', 'financial')
                RETURNING id
                """
            )
            cp_id = int(cur.fetchone()[0])
            cur.execute(
                """
                INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
                VALUES (%s, %s, 'Itaú Uruguay Nota Test', 'bank')
                """,
                (cp_id, run_id),
            )
            cur.execute(
                "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'sftp') RETURNING id",
                (cp_id,),
            )
            ch_id = int(cur.fetchone()[0])
            cur.execute(
                """
                INSERT INTO channel_versions (channel_id, run_id, status, details)
                VALUES (%s, %s, 'active', %s::jsonb)
                """,
                (
                    ch_id,
                    run_id,
                    json.dumps(
                        {
                            "proposito": "pago de sueldos",
                            "notes": nota,
                        }
                    ),
                ),
            )

    out = canales("Itaú Uruguay Nota Test")
    ch = next(c for c in out["canales"] if c["tipo"] == "sftp")
    assert ch["nota"] == nota
    assert "pago de sueldos" in ch["afirmacion"]
    assert nota in ch["afirmacion"]
    assert "cita" in ch


def test_buscar_sugerencia_sin_resultados(mcp_tools_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mcp_tools_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(mcp_tools_temp_db, autocommit=True) as conn:
        _seed_mx_bank_api(conn)
        _seed_uy_erp(conn)

    out = buscar_contrapartes(pais="UY", tipo="erp", canal="api")
    assert out["total"] == 0
    assert "sugerencia" in out
    sug = out["sugerencia"]
    assert sug["conteos_por_filtro_activo"]["pais"]["total"] >= 1
    assert sug["conteos_por_filtro_activo"]["tipo"]["total"] >= 1
    assert sug["conteos_por_filtro_activo"]["canal"]["total"] >= 1
    assert sug["ejemplo"] is not None
    assert "mensaje" in sug


def test_resolver_sin_match_candidatos(mcp_tools_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mcp_tools_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    with pytest.raises(McpToolError) as err:
        resolve_contraparte("Entidad Inexistente XYZ")
    assert err.value.candidatos == [] or isinstance(err.value.candidatos, list)