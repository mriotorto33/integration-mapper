"""Último lote de field_mappings (created_at) e integración MCP."""

from __future__ import annotations

import os
from pathlib import Path

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, connection, get_pool
from app.discovery.repository import find_channel_id
from app.integration.field_mappings_repository import (
    FUENTE_BLOQUE_SOURCE,
    META_ILUSTRATIVO_SOURCE,
    _mapping_rows_for_persist,
    load_latest_field_mapping_rows,
    mapping_definition_hash,
    persist_field_mappings,
)
from app.integration.mapping import load_mapping_yaml
from app.integration.mapping_counterparty import resolve_mapping_counterparty_id
from app.mcp.errors import McpToolError
from app.mcp.services import integracion
from app.paths import ROOT
from tests.db_ephemeral import ephemeral_migrated_database
from tests.test_load_mappings import _insert_run_and_cv

ASPEL_MAPPING = ROOT / "integrations" / "db" / "aspel" / "mapping.yaml"
BCU_MAPPING = ROOT / "integrations" / "email" / "bcu" / "mapping.yaml"
BBVA_MAPPING = ROOT / "integrations" / "sftp" / "bbva" / "mapping.yaml"
ITAU_MAPPING = ROOT / "integrations" / "sftp" / "itau_uruguay_pago_sueldos" / "mapping.yaml"


def _split_mapping_rows(rows: list[dict]) -> tuple[list[dict], list[dict], bool]:
    campos: list[dict] = []
    constantes: list[dict] = []
    has_fuente = False
    for row in rows:
        src = str(row["source_field"])
        if src in (FUENTE_BLOQUE_SOURCE, META_ILUSTRATIVO_SOURCE):
            if src == FUENTE_BLOQUE_SOURCE:
                has_fuente = True
            continue
        if src.startswith("constante:"):
            constantes.append(row)
        else:
            campos.append(row)
    return campos, constantes, has_fuente


def _channel_version_id(country: str, counterparty: str, channel: str) -> int | None:
    cp_id = resolve_mapping_counterparty_id(country=country, counterparty_name=counterparty)
    if cp_id is None:
        return None
    ch_id = find_channel_id(cp_id, channel)
    if ch_id is None:
        return None
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id FROM latest_channel_versions
                WHERE channel_id = %s
                LIMIT 1
                """,
                (ch_id,),
            )
            row = cur.fetchone()
    return int(row["id"]) if row else None


def _canonical_name_for_channel_version(channel_version_id: int) -> str | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT lcv.name
                FROM channel_versions cv
                JOIN channels ch ON ch.id = cv.channel_id
                JOIN counterparties c ON c.id = ch.counterparty_id
                JOIN counterparties_canonical cc ON cc.id = c.id
                JOIN latest_counterparty_versions lcv ON lcv.canonical_id = cc.canonical_id
                WHERE cv.id = %s
                LIMIT 1
                """,
                (channel_version_id,),
            )
            row = cur.fetchone()
    return str(row["name"]) if row and row.get("name") else None


def _integracion_para_channel_version(
    *,
    channel_version_id: int,
    spec_counterparty: str,
    channel: str,
) -> dict:
    """Solo lectura: spec.counterparty, luego nombre canónico del cv_id si hace falta."""
    intentos: list[str] = [spec_counterparty.strip()]
    canon = _canonical_name_for_channel_version(channel_version_id)
    if canon and canon not in intentos:
        intentos.append(canon)

    ultimo: McpToolError | None = None
    for nombre in intentos:
        try:
            return integracion(nombre, channel)
        except McpToolError as exc:
            if "ambiguo" not in exc.mensaje.lower():
                raise
            ultimo = exc
    assert ultimo is not None
    pytest.fail(
        f"integracion({spec_counterparty!r}, {channel!r}) sigue ambigua tras intentar "
        f"nombres {intentos!r}. mensaje={ultimo.mensaje!r} "
        f"candidatos={ultimo.candidatos!r} como_corregir={ultimo.como_corregir!r}"
    )


@pytest.fixture(scope="module")
def latest_batch_temp_db():
    with ephemeral_migrated_database("integration_mapper_fm_batch_") as conninfo:
        yield conninfo


def test_load_latest_batch_dos_versiones_sin_filas_antiguas(
    latest_batch_temp_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", latest_batch_temp_db)
    reset_settings_cache()
    get_pool(get_settings())

    spec_v1 = load_mapping_yaml(ITAU_MAPPING)
    with psycopg.connect(latest_batch_temp_db, autocommit=True) as conn:
        cv_id = _insert_run_and_cv(
            conn,
            slug="itau-batch",
            country="UY",
            kind="financial",
            name="Itau",
            channel="sftp",
            subtype="bank",
        )

    assert persist_field_mappings(channel_version_id=cv_id, spec=spec_v1) is not None
    v1_rows = load_latest_field_mapping_rows(cv_id)
    assert len(v1_rows) == len(_mapping_rows_for_persist(spec_v1))

    first_rt = spec_v1.record_types[0]
    first_field = first_rt.fields[0].model_copy(update={"target": "fecha_v2"})
    rt_mut = first_rt.model_copy(update={"fields": (first_field, *first_rt.fields[1:])})
    spec_v2 = spec_v1.model_copy(
        update={"record_types": (rt_mut, *spec_v1.record_types[1:])},
    )
    assert mapping_definition_hash(spec_v2) != mapping_definition_hash(spec_v1)
    assert persist_field_mappings(channel_version_id=cv_id, spec=spec_v2) is not None

    latest = load_latest_field_mapping_rows(cv_id)
    assert len(latest) == len(_mapping_rows_for_persist(spec_v2))
    campos, constantes, has_fuente = _split_mapping_rows(latest)
    assert has_fuente
    assert any(str(r.get("target_field")) == "fecha_v2" for r in campos)
    assert not any(str(r.get("target_field")) == "fecha_v2" for r in _split_mapping_rows(v1_rows)[0])

    out = integracion("Itau", "sftp")
    assert len(out["campos"]) == len(campos)
    assert len(out["constantes"]) == len(constantes)
    assert out.get("fuente") is not None

    with psycopg.connect(latest_batch_temp_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*)::int FROM field_mappings
                WHERE channel_version_id = %s
                """,
                (cv_id,),
            )
            total = int(cur.fetchone()[0])
    assert total == len(v1_rows) + len(latest)

    close_pool()


@pytest.fixture(scope="module")
def real_mappings_db():
    url = os.environ.get("DATABASE_URL")
    if not url:
        pytest.skip("Sin DATABASE_URL para verificación en base real")
    try:
        with psycopg.connect(url, connect_timeout=3):
            pass
    except psycopg.Error:
        pytest.skip("PostgreSQL no disponible")
    yield url
    close_pool()


@pytest.mark.parametrize(
    "mapping_path",
    [ASPEL_MAPPING, BCU_MAPPING, BBVA_MAPPING, ITAU_MAPPING],
)
def test_integracion_coincide_con_ultimo_lote_base_real(
    real_mappings_db: str,
    monkeypatch: pytest.MonkeyPatch,
    mapping_path: Path,
) -> None:
    monkeypatch.setenv("DATABASE_URL", real_mappings_db)
    reset_settings_cache()
    get_pool(get_settings())

    spec = load_mapping_yaml(mapping_path)
    label = spec.counterparty
    cv_id = _channel_version_id(spec.country, spec.counterparty, spec.channel)
    if cv_id is None:
        pytest.skip(f"Sin canal/versión para {label!r}")

    db_rows = load_latest_field_mapping_rows(cv_id)
    if not db_rows:
        pytest.skip(f"Sin field_mappings para {label!r}")

    campos_db, const_db, _ = _split_mapping_rows(db_rows)
    out = _integracion_para_channel_version(
        channel_version_id=cv_id,
        spec_counterparty=spec.counterparty,
        channel=spec.channel,
    )
    assert out.get("mapeo_disponible") is True
    assert len(out["campos"]) == len(campos_db), (
        f"{label}: integracion devolvió {len(out['campos'])} campos, "
        f"último lote tiene {len(campos_db)}"
    )
    assert len(out["constantes"]) == len(const_db)
    meta_en_lote = sum(1 for r in db_rows if str(r["source_field"]) == META_ILUSTRATIVO_SOURCE)
    fuente_en_lote = sum(1 for r in db_rows if str(r["source_field"]) == FUENTE_BLOQUE_SOURCE)
    assert (
        len(out["campos"]) + len(out["constantes"]) + fuente_en_lote + meta_en_lote
    ) == len(db_rows)