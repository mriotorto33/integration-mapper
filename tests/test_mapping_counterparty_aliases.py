"""Resolución de nombres YAML vía config/aliases.yaml."""

from __future__ import annotations

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import get_pool
from app.discovery.alias_catalog import reset_alias_catalog_cache
from app.discovery.counterparty_identity import canonical_slug_for_name
from app.integration.mapping_counterparty import (
    find_mapping_counterparty_candidates,
    resolve_mapping_counterparty_detail,
)
from tests.db_ephemeral import ephemeral_migrated_database


@pytest.fixture(scope="module")
def bcu_alias_temp_db():
    with ephemeral_migrated_database("integration_mapper_bcu_alias_") as conninfo:
        yield conninfo


def _seed_bcu_canonical(conn) -> int:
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
            VALUES ('banco-central-del-uruguay-bcu', 'UY', 'financial')
            RETURNING id
            """
        )
        cp_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
            VALUES (%s, %s, %s, 'bank')
            """,
            (cp_id, run_id, "Banco Central del Uruguay (BCU)"),
        )
        return cp_id


def test_bcu_alias_resolves_to_canonical_display_name(
    bcu_alias_temp_db: str,
    monkeypatch,
) -> None:
    reset_alias_catalog_cache()
    monkeypatch.setenv("DATABASE_URL", bcu_alias_temp_db)
    reset_settings_cache()
    get_pool(get_settings())

    with psycopg.connect(bcu_alias_temp_db, autocommit=True) as conn:
        cp_id = _seed_bcu_canonical(conn)

    found = resolve_mapping_counterparty_detail(country="UY", counterparty_name="BCU")
    assert found is not None
    assert found.counterparty_id == cp_id
    assert found.canonical_name == "Banco Central del Uruguay (BCU)"


def test_fusion_devuelve_id_canonico_si_el_miembro_fusionado_tiene_id_menor(
    bcu_alias_temp_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """El match puede ocurrir en la fila del merged_id; el id devuelto es canonical_id."""
    reset_alias_catalog_cache()
    monkeypatch.setenv("DATABASE_URL", bcu_alias_temp_db)
    reset_settings_cache()
    get_pool(get_settings())

    name_canon = "Banco Canonico Merge Mapping UY"
    name_merged = "Banco Fusionado Merge Mapping UY"
    slug_merged = canonical_slug_for_name(name_merged, country="UY")
    slug_canon = canonical_slug_for_name(name_canon, country="UY")

    with psycopg.connect(bcu_alias_temp_db, autocommit=True) as conn:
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
                (slug_merged,),
            )
            cp_merged = int(cur.fetchone()[0])
            cur.execute(
                """
                INSERT INTO counterparties (slug, country, kind)
                VALUES (%s, 'UY', 'financial')
                RETURNING id
                """,
                (slug_canon,),
            )
            cp_canonical = int(cur.fetchone()[0])
            assert cp_merged < cp_canonical
            for cp_id, name in ((cp_merged, name_merged), (cp_canonical, name_canon)):
                cur.execute(
                    """
                    INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
                    VALUES (%s, %s, %s, 'bank')
                    """,
                    (cp_id, run_id, name),
                )
            cur.execute(
                """
                INSERT INTO counterparty_merges (merged_id, canonical_id, reason, run_id)
                VALUES (%s, %s, 'test mapping canonical id', %s)
                """,
                (cp_merged, cp_canonical, run_id),
            )

    found = resolve_mapping_counterparty_detail(country="UY", counterparty_name=name_merged)
    assert found is not None
    assert found.counterparty_id == cp_canonical
    assert found.counterparty_id != cp_merged

    candidates = find_mapping_counterparty_candidates(name_merged, limit=3)
    uy_hits = [hit for country, hit in candidates if country == "UY"]
    assert uy_hits
    assert uy_hits[0].counterparty_id == cp_canonical