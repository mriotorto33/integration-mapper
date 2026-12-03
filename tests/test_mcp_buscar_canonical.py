"""buscar_contrapartes: una fila por canonical_id (sin merged duplicados)."""

from __future__ import annotations

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.discovery.counterparty_identity import canonical_slug_for_name
from app.mcp.services import buscar_contrapartes
from tests.db_ephemeral import ephemeral_migrated_database


@pytest.fixture(scope="module")
def buscar_canon_db():
    with ephemeral_migrated_database("integration_mapper_buscar_canon_") as conninfo:
        yield conninfo


def _seed_merged_banks(
    conn,
    *,
    run_id: int,
    cp_canonical: int,
    cp_merged: list[int],
) -> None:
    with conn.cursor() as cur:
        for cp_merged_id in cp_merged:
            cur.execute(
                """
                INSERT INTO counterparty_merges (merged_id, canonical_id, reason, run_id)
                VALUES (%s, %s, 'test buscar canonical', %s)
                """,
                (cp_merged_id, cp_canonical, run_id),
            )


def _insert_financial(conn, slug: str) -> int:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO counterparties (slug, country, kind)
            VALUES (%s, 'UY', 'financial')
            RETURNING id
            """,
            (slug,),
        )
        return int(cur.fetchone()[0])


def test_buscar_una_fila_por_canonical_con_fusiones(
    buscar_canon_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", buscar_canon_db)
    reset_settings_cache()
    get_pool(get_settings())

    name_canon = "Banco Canonico Buscar UY"
    name_m1 = "Banco Fusionado Uno"
    name_m2 = "Banco Fusionado Dos"
    name_solo = "Banco Sin Fusion"
    slug_canon = canonical_slug_for_name(name_canon, country="UY")
    slug_m1 = canonical_slug_for_name(name_m1, country="UY")
    slug_m2 = canonical_slug_for_name(name_m2, country="UY")
    slug_solo = canonical_slug_for_name(name_solo, country="UY")

    with psycopg.connect(buscar_canon_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO survey_runs (status, finished_at, config)
                VALUES ('success', now(), '{}'::jsonb)
                RETURNING id
                """
            )
            run_id = int(cur.fetchone()[0])

        cp_canon = _insert_financial(conn, slug_canon)
        cp_m1 = _insert_financial(conn, slug_m1)
        cp_m2 = _insert_financial(conn, slug_m2)
        cp_solo = _insert_financial(conn, slug_solo)

        with conn.cursor() as cur:
            for cp_id, name in (
                (cp_canon, name_canon),
                (cp_m1, name_m1),
                (cp_m2, name_m2),
                (cp_solo, name_solo),
            ):
                cur.execute(
                    """
                    INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
                    VALUES (%s, %s, %s, 'bank')
                    """,
                    (cp_id, run_id, name),
                )
        _seed_merged_banks(conn, run_id=run_id, cp_canonical=cp_canon, cp_merged=[cp_m1, cp_m2])

    out = buscar_contrapartes(pais="UY", tipo="bank", limite=50, offset=0)
    ids = [int(item["contraparte_id"]) for item in out["items"]]
    assert len(ids) == len(set(ids)), ids
    assert cp_canon in ids
    assert cp_solo in ids
    assert cp_m1 not in ids
    assert cp_m2 not in ids
    assert out["total"] == 2

    out_nombre = buscar_contrapartes(pais="UY", nombre="Fusionado Uno", limite=20)
    nombre_ids = [int(i["contraparte_id"]) for i in out_nombre["items"]]
    assert nombre_ids == [cp_canon]

    close_pool()