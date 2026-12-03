"""Tests de mapeo declarativo email/CSV."""

from __future__ import annotations

import os
import uuid
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote, unquote, urlparse, urlunparse

import psycopg
import pytest
from psycopg import sql

from app.config import reset_settings_cache
from app.integration.field_mappings_repository import (
    mapping_definition_hash,
    persist_field_mappings,
)
from app.integration.mapping import load_and_normalize, load_mapping_yaml
from tests.conftest import count_field_mappings_sin_meta

ROOT = Path(__file__).resolve().parents[1]
BCU_MAPPING = ROOT / "integrations" / "email" / "bcu" / "mapping.yaml"
BCU_CSV = ROOT / "integrations" / "email" / "bcu" / "testdata" / "email_bcu_ejemplo.csv"
MIGRATIONS = ROOT / "migrations"


@pytest.fixture
def bcu_spec():
    return load_mapping_yaml(BCU_MAPPING)


def test_load_mapping_ejemplo_ilustrativo(bcu_spec) -> None:
    assert bcu_spec.ejemplo_ilustrativo is True
    assert bcu_spec.channel == "email"
    assert bcu_spec.counterparty == "BCU"


def test_normalize_bcu_ejemplo() -> None:
    result = load_and_normalize(BCU_CSV, BCU_MAPPING)
    assert len(result.invalid) == 2
    reasons = " ".join(r.reason for r in result.invalid)
    assert "moneda" in reasons.lower()
    assert "concepto" in reasons.lower() or "importe" in reasons.lower()
    assert result.duplicates_ignored == 1
    assert len(result.transactions) == 5
    by_id = {t.id_externo: t for t in result.transactions}
    assert by_id["MOV-001"].debe == Decimal("1234.56")
    assert by_id["MOV-001"].haber is None
    assert by_id["MOV-002"].haber == Decimal("500.00")
    assert by_id["MOV-002"].debe is None
    assert all(t.origen == "bcu|email" for t in result.transactions)


def test_convencion_signo_cargo_abono(bcu_spec) -> None:
    from app.integration.mapping import normalize_file

    rows = [
        {
            "Fecha": "01/01/2025",
            "Concepto": "Cargo",
            "Importe": "10,00",
            "Moneda": "UYU",
            "Referencia": "R1",
            "Tipo": "cargo",
            "IdMovimiento": "X1",
        },
        {
            "Fecha": "02/01/2025",
            "Concepto": "Abono",
            "Importe": "20,00",
            "Moneda": "UYU",
            "Referencia": "R2",
            "Tipo": "abono",
            "IdMovimiento": "X2",
        },
    ]
    out = normalize_file(rows, spec=bcu_spec, start_line=2)
    assert out.transactions[0].debe == Decimal("10.00")
    assert out.transactions[1].haber == Decimal("20.00")


def _admin_conninfo(db_url: str) -> str:
    parsed = urlparse(db_url)
    admin_path = "/postgres" if parsed.path in ("", "/") else parsed.path
    return urlparse(db_url)._replace(path=admin_path).geturl()


def _build_db_url(base_url: str, dbname: str) -> str:
    parsed = urlparse(base_url)
    user = quote(parsed.username or "", safe="")
    password = quote(parsed.password or "", safe="")
    host = parsed.hostname or "localhost"
    port = parsed.port or 5432
    auth = f"{user}:{password}@" if user else ""
    return f"postgresql://{auth}{host}:{port}/{dbname}"


def _apply_migrations(conninfo: str) -> None:
    files = sorted(MIGRATIONS.glob("*.sql"))
    with psycopg.connect(conninfo, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version TEXT PRIMARY KEY,
                    applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
                );
                """
            )
            for path in files:
                version = path.name
                cur.execute(
                    "SELECT 1 FROM schema_migrations WHERE version = %s",
                    (version,),
                )
                if cur.fetchone():
                    continue
                cur.execute(path.read_text(encoding="utf-8"))
                cur.execute(
                    "INSERT INTO schema_migrations (version) VALUES (%s)",
                    (version,),
                )


@pytest.fixture(scope="module")
def mapping_temp_db():
    base = os.environ.get("TEST_DATABASE_URL")
    if not base:
        pytest.skip("TEST_DATABASE_URL no configurada")
    dbname = f"integration_mapper_map_{uuid.uuid4().hex[:10]}"
    admin = _admin_conninfo(base)
    with psycopg.connect(admin, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))
    conninfo = _build_db_url(base, dbname)
    try:
        _apply_migrations(conninfo)
        yield conninfo
    finally:
        with psycopg.connect(admin, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    sql.SQL(
                        "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                        "WHERE datname = %s AND pid <> pg_backend_pid()"
                    ),
                    (dbname,),
                )
                cur.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(dbname)))


def test_persist_field_mappings_idempotent(mapping_temp_db: str, bcu_spec, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mapping_temp_db)
    reset_settings_cache()
    from app.db import close_pool, get_pool
    from app.config import get_settings

    get_pool(get_settings())

    with psycopg.connect(mapping_temp_db, autocommit=True) as conn:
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
                "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'email') RETURNING id",
                (cp_id,),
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
            cv_id = int(cur.fetchone()[0])

    first = persist_field_mappings(channel_version_id=cv_id, spec=bcu_spec)
    second = persist_field_mappings(channel_version_id=cv_id, spec=bcu_spec)
    assert first is not None
    assert second is None

    with psycopg.connect(mapping_temp_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            count = count_field_mappings_sin_meta(cur, cv_id)
    assert count == len(bcu_spec.columnas)
    assert mapping_definition_hash(bcu_spec) is not None

    close_pool()