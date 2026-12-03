"""Tests de mapeo declarativo canal base de datos (Aspel ilustrativo)."""

from __future__ import annotations

import os
import sqlite3
import uuid
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote, urlparse

import psycopg
import pytest
from psycopg import sql

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.integration.field_mappings_repository import mapping_definition_hash, persist_field_mappings
from tests.conftest import count_field_mappings_sin_meta
from app.integration.mapping import (
    fetch_database_rows,
    load_and_normalize_database,
    load_mapping_yaml,
    normalize_database_query,
    validate_readonly_select,
)

ROOT = Path(__file__).resolve().parents[1]
ASPEL_MAPPING = ROOT / "integrations" / "db" / "aspel" / "mapping.yaml"
ASPEL_SQL = ROOT / "integrations" / "db" / "aspel" / "testdata" / "aspel_ejemplo.sql"
MIGRATIONS = ROOT / "migrations"

PARAMS = {"desde": "01/06/2025", "hasta": "30/06/2025"}


@pytest.fixture
def aspel_spec():
    return load_mapping_yaml(ASPEL_MAPPING)


@pytest.fixture
def sqlite_conn():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(ASPEL_SQL.read_text(encoding="utf-8"))
    yield conn
    conn.close()


def test_aspel_yaml_ilustrativo(aspel_spec) -> None:
    assert aspel_spec.ejemplo_ilustrativo is True
    assert aspel_spec.format == "database"
    assert aspel_spec.channel == "db"
    assert aspel_spec.dialect == "firebird"
    assert aspel_spec.counterparty == "Aspel SAE"
    assert aspel_spec.convencion_signo == "normal"
    assert any(c.target == "moneda" and c.nota == "supuesto" for c in aspel_spec.constantes)


def test_validate_readonly_select_rejects_writes() -> None:
    with pytest.raises(ValueError, match="SELECT"):
        validate_readonly_select("INSERT INTO t VALUES (1)")
    with pytest.raises(ValueError, match="SELECT"):
        validate_readonly_select("DELETE FROM t WHERE id = 1")
    with pytest.raises(ValueError, match="no permitidas"):
        validate_readonly_select("SELECT 1 FROM t WHERE EXISTS (DELETE FROM u)")
    with pytest.raises(ValueError, match="una sentencia"):
        validate_readonly_select("SELECT 1; DROP TABLE t")


def test_validate_readonly_select_rejects_tricky_comments() -> None:
    with pytest.raises(ValueError, match="comentario"):
        validate_readonly_select("SELECT CVE_DOC FROM FACTF /* ; DROP TABLE FACTF */")
    with pytest.raises(ValueError, match="comentario"):
        validate_readonly_select("SELECT CVE_DOC FROM FACTF -- DELETE FROM FACTF\n")


def test_validate_readonly_select_accepts_select() -> None:
    q = validate_readonly_select("  SELECT id FROM mov WHERE x = :p;  ")
    assert q.upper().startswith("SELECT")


def test_normalize_aspel_ejemplo(sqlite_conn, aspel_spec) -> None:
    result = normalize_database_query(sqlite_conn, aspel_spec, PARAMS)
    assert len(result.invalid) == 2
    reasons = " ".join(r.reason for r in result.invalid).lower()
    assert "concepto" in reasons or "importe" in reasons
    assert result.duplicates_ignored == 1
    assert len(result.transactions) == 5
    by_id = {t.id_externo: t for t in result.transactions}
    assert by_id["FAC-001"].haber == Decimal("1234.56")
    assert by_id["FAC-001"].moneda == "MXN"
    assert by_id["FAC-002"].haber == Decimal("500.00")
    assert all(t.origen == "aspel|db" for t in result.transactions)
    assert all(t.referencia == t.id_externo for t in result.transactions)


def test_load_and_normalize_database(sqlite_conn) -> None:
    result = load_and_normalize_database(sqlite_conn, ASPEL_MAPPING, PARAMS)
    assert len(result.transactions) == 5


def test_fetch_requires_query_params(sqlite_conn, aspel_spec) -> None:
    with pytest.raises(ValueError, match="desde"):
        fetch_database_rows(sqlite_conn, aspel_spec, {"hasta": "30/06/2025"})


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
    dbname = f"integration_mapper_db_{uuid.uuid4().hex[:10]}"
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


def test_persist_aspel_db_idempotent(mapping_temp_db: str, aspel_spec, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", mapping_temp_db)
    reset_settings_cache()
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
                VALUES ('aspel-sae', 'MX', 'management_system')
                RETURNING id
                """
            )
            cp_id = int(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'db') RETURNING id",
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

    first = persist_field_mappings(channel_version_id=cv_id, spec=aspel_spec)
    second = persist_field_mappings(channel_version_id=cv_id, spec=aspel_spec)
    assert first is not None
    assert second is None
    assert mapping_definition_hash(aspel_spec)

    expected_rows = len(aspel_spec.columnas) + len(aspel_spec.constantes)
    with psycopg.connect(mapping_temp_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            count = count_field_mappings_sin_meta(cur, cv_id)
    assert count == expected_rows

    close_pool()
