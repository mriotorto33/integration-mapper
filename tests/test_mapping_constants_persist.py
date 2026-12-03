"""Persistencia JSON de constantes en field_mappings e integración MCP."""

from __future__ import annotations

import hashlib
import json

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.integration.field_mappings_repository import (
    _hash_payload_base,
    load_latest_field_mapping_rows,
    mapping_definition_hash,
    persist_field_mappings,
)
from app.integration.mapping import (
    FIELD_MAPPING_PERSIST_SCHEMA,
    ConstantFieldMapping,
    load_mapping_yaml,
    parse_constant_transform,
    serialize_constant_transform,
)
from app.mcp.services import integracion
from app.paths import ROOT
from tests.db_ephemeral import ephemeral_migrated_database
from tests.test_load_mappings import _insert_run_and_cv

ITAU_MAPPING = ROOT / "integrations" / "sftp" / "itau_uruguay_pago_sueldos" / "mapping.yaml"


def test_serialize_constant_transform_incluye_valor_y_nota() -> None:
    const = ConstantFieldMapping(target="concepto", valor="Pago de sueldos", nota="supuesto")
    raw = serialize_constant_transform(const)
    data = json.loads(raw)
    assert data == {"nota": "supuesto", "valor": "Pago de sueldos"}
    valor, nota = parse_constant_transform(raw)
    assert valor == "Pago de sueldos"
    assert nota == "supuesto"


def test_serialize_constant_transform_sin_nota() -> None:
    const = ConstantFieldMapping(target="tipo_transaccion", valor="pago_sueldos", nota=None)
    raw = serialize_constant_transform(const)
    assert json.loads(raw) == {"valor": "pago_sueldos"}
    valor, nota = parse_constant_transform(raw)
    assert valor == "pago_sueldos"
    assert nota is None


def test_parse_constant_transform_formato_viejo() -> None:
    valor, nota = parse_constant_transform("supuesto")
    assert valor is None
    assert nota == "supuesto"


def test_mapping_hash_incluye_persist_schema() -> None:
    spec = load_mapping_yaml(ITAU_MAPPING)
    payload = _hash_payload_base(spec)
    assert payload["persist_schema"] == FIELD_MAPPING_PERSIST_SCHEMA
    sin_schema = {k: v for k, v in payload.items() if k != "persist_schema"}
    hash_viejo = hashlib.sha256(
        json.dumps(sin_schema, sort_keys=True, ensure_ascii=False).encode("utf-8"),
    ).hexdigest()
    assert mapping_definition_hash(spec) != hash_viejo


@pytest.fixture(scope="module")
def constants_persist_db():
    with ephemeral_migrated_database("integration_mapper_const_persist_") as conninfo:
        yield conninfo


def test_persist_guarda_json_en_constantes(constants_persist_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", constants_persist_db)
    reset_settings_cache()
    get_pool(get_settings())

    spec = load_mapping_yaml(ITAU_MAPPING)
    with psycopg.connect(constants_persist_db, autocommit=True) as conn:
        cv_id = _insert_run_and_cv(
            conn,
            slug="itau-const",
            country="UY",
            kind="financial",
            name="Itau",
            channel="sftp",
            subtype="bank",
        )

    assert persist_field_mappings(channel_version_id=cv_id, spec=spec) is not None
    rows = load_latest_field_mapping_rows(cv_id)
    concepto = next(r for r in rows if str(r["source_field"]) == "constante:concepto")
    valor, nota = parse_constant_transform(str(concepto["transform"]))
    assert valor == "Pago de sueldos"
    assert nota == "supuesto"
    close_pool()


def test_integracion_expone_valor_y_nota(constants_persist_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", constants_persist_db)
    reset_settings_cache()
    get_pool(get_settings())

    spec = load_mapping_yaml(ITAU_MAPPING)
    with psycopg.connect(constants_persist_db, autocommit=True) as conn:
        cv_id = _insert_run_and_cv(
            conn,
            slug="itau-int",
            country="UY",
            kind="financial",
            name="Itau Integracion",
            channel="sftp",
            subtype="bank",
        )
    persist_field_mappings(channel_version_id=cv_id, spec=spec)

    out = integracion("Itau Integracion", "sftp")
    concepto = next(c for c in out["constantes"] if c["target"] == "concepto")
    assert concepto["valor"] == "Pago de sueldos"
    assert concepto["nota"] == "supuesto"

    tipo = next(c for c in out["constantes"] if c["target"] == "tipo_transaccion")
    assert tipo["valor"] == "pago_sueldos"
    assert tipo.get("nota") is None

    close_pool()


def test_integracion_formato_viejo_sin_romper(constants_persist_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", constants_persist_db)
    reset_settings_cache()
    get_pool(get_settings())

    with psycopg.connect(constants_persist_db, autocommit=True) as conn:
        cv_id = _insert_run_and_cv(
            conn,
            slug="legacy-const",
            country="UY",
            kind="financial",
            name="Legacy Const",
            channel="sftp",
            subtype="bank",
        )
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO field_mappings
                    (channel_version_id, source_field, target_field, transform, notes)
                VALUES (%s, 'constante:concepto', 'concepto', 'supuesto', 'mapping_hash:legacy-test')
                """,
                (cv_id,),
            )

    out = integracion("Legacy Const", "sftp")
    concepto = next(c for c in out["constantes"] if c["target"] == "concepto")
    assert concepto["valor"] is None
    assert concepto["nota"] == "supuesto"
    close_pool()