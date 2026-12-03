"""Canales MCP visibles vía id canónico cuando hay fusiones."""

from __future__ import annotations

import uuid

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.discovery.counterparty_identity import canonical_slug_for_name
from app.mcp.resolver import resolve_contraparte
from app.mcp.services import canales, integracion
from tests.db_ephemeral import ephemeral_migrated_database


@pytest.fixture(scope="module")
def merge_channels_db():
    with ephemeral_migrated_database("integration_mapper_mcp_merge_") as conninfo:
        yield conninfo


def _seed_canonical_with_merged_and_sftp(conn) -> tuple[int, int, str, str]:
    name_a = "Entidad Canónica Cluster UY"
    name_b = "Entidad Fusionada Cluster UY"
    slug_a = canonical_slug_for_name(name_a, country="UY")
    slug_b = canonical_slug_for_name(name_b, country="UY")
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
            VALUES (%s, 'UY', 'financial')
            RETURNING id
            """,
            (slug_a,),
        )
        cp_a = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparties (slug, country, kind)
            VALUES (%s, 'UY', 'financial')
            RETURNING id
            """,
            (slug_b,),
        )
        cp_b = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
            VALUES (%s, %s, %s, 'bank')
            """,
            (cp_a, run_id, name_a),
        )
        cur.execute(
            """
            INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
            VALUES (%s, %s, %s, 'bank')
            """,
            (cp_b, run_id, name_b),
        )
        cur.execute(
            """
            INSERT INTO counterparty_merges (merged_id, canonical_id, reason, run_id)
            VALUES (%s, %s, 'test mcp cluster', %s)
            """,
            (cp_b, cp_a, run_id),
        )
        cur.execute(
            "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'sftp') RETURNING id",
            (cp_a,),
        )
        ch_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO channel_versions (channel_id, run_id, status, details)
            VALUES (%s, %s, 'active', '{"proposito": "extractos"}'::jsonb)
            """,
            (ch_id, run_id),
        )
    return cp_a, cp_b, name_a, name_b


def test_canales_e_integracion_resuelven_cluster_fusionado(
    merge_channels_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", merge_channels_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(merge_channels_db, autocommit=True) as conn:
        cp_a, cp_b, name_a, name_b = _seed_canonical_with_merged_and_sftp(conn)

    for label in (name_b, name_a):
        resolved = resolve_contraparte(label)
        assert resolved.counterparty_id == cp_a
        out_ch = canales(label)
        assert out_ch["contraparte_id"] == cp_a
        tipos = [c["tipo"] for c in out_ch["canales"]]
        assert tipos == ["sftp"]

        out_int = integracion(label, "sftp")
        assert out_int["contraparte_id"] == cp_a
        assert out_int.get("mapeo_disponible") is False
        assert "field_mappings" in (out_int.get("mensaje") or "").lower()

    assert resolve_contraparte(name_b).counterparty_id != cp_b
    close_pool()