"""Persistencia meta:ilustrativo y honestidad en integracion MCP."""

from __future__ import annotations

import json

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.integration.field_mappings_repository import (
    META_ILUSTRATIVO_SOURCE,
    _hash_payload_base,
    _mapping_rows_for_persist,
    load_latest_field_mapping_rows,
    mapping_definition_hash,
    persist_field_mappings,
)
from app.integration.mapping import (
    parse_ilustrativo_meta,
    serialize_ilustrativo_meta,
    load_mapping_yaml,
)
from app.mcp.services import ILUSTRATIVO_ADVERTENCIA, integracion
from app.paths import ROOT
from tests.db_ephemeral import ephemeral_migrated_database
from tests.test_load_mappings import _insert_run_and_cv

BCU_MAPPING = ROOT / "integrations" / "email" / "bcu" / "mapping.yaml"
ITAU_MAPPING = ROOT / "integrations" / "sftp" / "itau_uruguay_pago_sueldos" / "mapping.yaml"


@pytest.fixture(scope="module")
def ilustrativo_db():
    with ephemeral_migrated_database("integration_mapper_ilust_") as conninfo:
        yield conninfo


def test_hash_incluye_ejemplo_ilustrativo() -> None:
    bcu = load_mapping_yaml(BCU_MAPPING)
    itau = load_mapping_yaml(ITAU_MAPPING)
    assert _hash_payload_base(bcu)["ejemplo_ilustrativo"] is True
    assert _hash_payload_base(itau)["ejemplo_ilustrativo"] is False
    assert mapping_definition_hash(bcu) != mapping_definition_hash(itau)


def test_fila_marcadora_meta_ilustrativo() -> None:
    spec = load_mapping_yaml(BCU_MAPPING)
    rows = _mapping_rows_for_persist(spec)
    meta = next(r for r in rows if r[0] == META_ILUSTRATIVO_SOURCE)
    assert json.loads(meta[2]) == {"ilustrativo": True}
    assert parse_ilustrativo_meta(meta[2]) is True
    assert parse_ilustrativo_meta(serialize_ilustrativo_meta(False)) is False


def test_integracion_ilustrativo_true(ilustrativo_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", ilustrativo_db)
    reset_settings_cache()
    get_pool(get_settings())
    spec = load_mapping_yaml(BCU_MAPPING)
    with psycopg.connect(ilustrativo_db, autocommit=True) as conn:
        cv_id = _insert_run_and_cv(
            conn,
            slug="bcu-ilust",
            country="UY",
            kind="financial",
            name="Banco Central del Uruguay (BCU)",
            channel="email",
            subtype="bank",
        )
    persist_field_mappings(channel_version_id=cv_id, spec=spec)
    out = integracion("BCU", "email")
    assert out["ilustrativo"] is True
    assert out["advertencia"] == ILUSTRATIVO_ADVERTENCIA
    assert not any(c.get("source_field") == META_ILUSTRATIVO_SOURCE for c in out["campos"])
    close_pool()


def test_integracion_ilustrativo_false(ilustrativo_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", ilustrativo_db)
    reset_settings_cache()
    get_pool(get_settings())
    spec = load_mapping_yaml(ITAU_MAPPING)
    with psycopg.connect(ilustrativo_db, autocommit=True) as conn:
        cv_id = _insert_run_and_cv(
            conn,
            slug="itau-ilust",
            country="UY",
            kind="financial",
            name="Itau",
            channel="sftp",
            subtype="bank",
        )
    persist_field_mappings(channel_version_id=cv_id, spec=spec)
    rows = load_latest_field_mapping_rows(cv_id)
    meta = next(r for r in rows if r["source_field"] == META_ILUSTRATIVO_SOURCE)
    assert parse_ilustrativo_meta(str(meta["transform"])) is False
    out = integracion("Itau", "sftp")
    assert out["ilustrativo"] is False
    assert "advertencia" not in out
    close_pool()


def test_integracion_mapeo_viejo_sin_meta(ilustrativo_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", ilustrativo_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(ilustrativo_db, autocommit=True) as conn:
        cv_id = _insert_run_and_cv(
            conn,
            slug="legacy-meta",
            country="UY",
            kind="financial",
            name="Legacy Ilust",
            channel="email",
            subtype="bank",
        )
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO field_mappings
                    (channel_version_id, source_field, target_field, transform, notes)
                VALUES (%s, 'col_a', 'fecha', NULL, 'mapping_hash:legacy-ilust')
                """,
                (cv_id,),
            )
    out = integracion("Legacy Ilust", "email")
    assert out["ilustrativo"] is None
    assert "advertencia" not in out
    close_pool()