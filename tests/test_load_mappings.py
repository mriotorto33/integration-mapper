"""Carga batch de integrations/**/mapping.yaml."""

from __future__ import annotations

from pathlib import Path

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import get_pool
from app.integration.field_mappings_repository import (
    load_latest_fuente_block,
    mapping_definition_hash,
    persist_field_mappings,
)
from app.integration.load_mappings.runner import (
    LoadMappingStatus,
    discover_mapping_yaml_files,
    load_all_mappings,
    load_one_mapping,
)
from app.integration.mapping import FileMappingSpec, load_mapping_yaml
from app.integration.mapping_counterparty import resolve_mapping_counterparty_id
from app.paths import ROOT
from tests.conftest import count_field_mappings_sin_meta
from tests.db_ephemeral import ephemeral_migrated_database

ASPEL_MAPPING = ROOT / "integrations" / "db" / "aspel" / "mapping.yaml"
ITAU_MAPPING = ROOT / "integrations" / "sftp" / "itau_uruguay_pago_sueldos" / "mapping.yaml"


def _insert_run_and_cv(
    conn,
    *,
    slug: str,
    country: str,
    kind: str,
    name: str,
    channel: str,
    subtype: str = "erp",
) -> int:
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
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (slug, country, kind),
        )
        cp_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
            VALUES (%s, %s, %s, %s)
            """,
            (cp_id, run_id, name, subtype),
        )
        cur.execute(
            "INSERT INTO channels (counterparty_id, type) VALUES (%s, %s) RETURNING id",
            (cp_id, channel),
        )
        ch_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO channel_versions (channel_id, run_id, status, details)
            VALUES (%s, %s, 'active', '{}'::jsonb)
            RETURNING id
            """,
            (ch_id, run_id),
        )
        return int(cur.fetchone()[0])


@pytest.fixture(scope="module")
def load_mappings_temp_db():
    with ephemeral_migrated_database("integration_mapper_load_map_") as conninfo:
        yield conninfo


def test_discover_mapping_yaml_files() -> None:
    paths = discover_mapping_yaml_files()
    rels = {p.relative_to(ROOT).as_posix() for p in paths}
    assert "integrations/sftp/bbva/mapping.yaml" in rels
    assert "integrations/sftp/itau_uruguay_pago_sueldos/mapping.yaml" in rels
    assert len(paths) >= 4


def test_counterparty_unresolved_without_seed(load_mappings_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", load_mappings_temp_db)
    reset_settings_cache()
    get_pool(get_settings())

    assert resolve_mapping_counterparty_id(country="MX", counterparty_name="BBVA") is None
    assert resolve_mapping_counterparty_id(country="UY", counterparty_name="Itau") is None
    assert resolve_mapping_counterparty_id(country="MX", counterparty_name="Aspel SAE") is None

    result = load_one_mapping(ASPEL_MAPPING, apply=False)
    assert result.status == LoadMappingStatus.CONTRAPARTE_NO_RESUELTA


def test_dry_run_all_reports_unresolved(load_mappings_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", load_mappings_temp_db)
    reset_settings_cache()
    get_pool(get_settings())

    results = load_all_mappings(apply=False)
    for item in results:
        if item.path == ASPEL_MAPPING or item.path == ITAU_MAPPING:
            assert item.status == LoadMappingStatus.CONTRAPARTE_NO_RESUELTA


def test_load_apply_idempotent_and_fuente(load_mappings_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", load_mappings_temp_db)
    reset_settings_cache()
    get_pool(get_settings())

    with psycopg.connect(load_mappings_temp_db, autocommit=True) as conn:
        aspel_cv = _insert_run_and_cv(
            conn,
            slug="aspel",
            country="MX",
            kind="management_system",
            name="Aspel SAE",
            channel="db",
        )
        _insert_run_and_cv(
            conn,
            slug="itau",
            country="UY",
            kind="financial",
            name="Itau",
            channel="sftp",
            subtype="bank",
        )

    assert resolve_mapping_counterparty_id(country="MX", counterparty_name="Aspel SAE") is not None
    assert resolve_mapping_counterparty_id(country="UY", counterparty_name="Itau") is not None

    first = load_one_mapping(ASPEL_MAPPING, apply=True)
    assert first.status == LoadMappingStatus.NUEVO
    assert first.counterparty_id is not None
    assert first.channel_id is not None

    second = load_one_mapping(ASPEL_MAPPING, apply=True)
    assert second.status == LoadMappingStatus.SIN_CAMBIOS

    itau = load_one_mapping(ITAU_MAPPING, apply=True)
    assert itau.status == LoadMappingStatus.NUEVO
    assert itau.channel_version_id is not None

    spec = load_mapping_yaml(ITAU_MAPPING)
    assert spec.fuente is not None
    stored = load_latest_fuente_block(itau.channel_version_id)
    assert stored == spec.fuente

    dry = load_one_mapping(ITAU_MAPPING, apply=False)
    assert dry.status == LoadMappingStatus.SIN_CAMBIOS

    with psycopg.connect(load_mappings_temp_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            count1 = count_field_mappings_sin_meta(cur, aspel_cv)
            count2 = count_field_mappings_sin_meta(cur, itau.channel_version_id)

    spec_aspel = load_mapping_yaml(ASPEL_MAPPING)
    expected_aspel = len(spec_aspel.columnas) + len(spec_aspel.constantes)
    assert count1 == expected_aspel
    assert count2 > expected_aspel

    cols = list(spec_aspel.columnas)
    cols[0] = cols[0].model_copy(update={"transform": ["strip", "upper"]})
    mutated = spec_aspel.model_copy(update={"columnas": cols})
    assert mapping_definition_hash(mutated) != mapping_definition_hash(spec_aspel)
    third = persist_field_mappings(channel_version_id=aspel_cv, spec=mutated)
    assert third is not None