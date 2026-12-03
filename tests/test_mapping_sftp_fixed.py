"""Tests de mapeo SFTP ancho fijo."""

from __future__ import annotations

import os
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
from app.integration.mapping import load_and_normalize, load_mapping_yaml

ROOT = Path(__file__).resolve().parents[1]
BBVA_MAPPING = ROOT / "integrations" / "sftp" / "bbva" / "mapping.yaml"
BBVA_TXT = ROOT / "integrations" / "sftp" / "bbva" / "testdata" / "sftp_bbva_ejemplo.txt"
MIGRATIONS = ROOT / "migrations"


@pytest.fixture
def bbva_spec():
    return load_mapping_yaml(BBVA_MAPPING)


def test_bbva_ilustrativo_y_formato(bbva_spec) -> None:
    assert bbva_spec.ejemplo_ilustrativo is True
    assert bbva_spec.format == "fixed_width"
    assert bbva_spec.channel == "sftp"
    codes = {rt.code: rt.role for rt in bbva_spec.record_types}
    assert codes == {"11": "header", "22": "movement", "88": "continuation", "33": "trailer"}


def test_bbva_parseo_y_normalizacion() -> None:
    result = load_and_normalize(BBVA_TXT, BBVA_MAPPING)
    assert len(result.transactions) == 2
    assert len(result.invalid) == 2
    assert any("largo" in r.reason.lower() for r in result.invalid)
    assert any("desconocido" in r.reason.lower() for r in result.invalid)
    m1 = next(t for t in result.transactions if t.id_externo.startswith("MOV0000000000000001"))
    assert "complemento" in (m1.concepto or "").lower()
    assert m1.debe == Decimal("1234.56")
    assert m1.moneda == "MXN"
    m2 = next(t for t in result.transactions if t.id_externo.startswith("MOV0000000000000002"))
    assert m2.haber == Decimal("500.00")
    assert result.trailer_report == []


def test_importes_decimales_implicitos_exactos(bbva_spec) -> None:
    from app.integration.mapping import _parse_fw_value, FixedWidthField

    fw = FixedWidthField(name="x", start=0, length=15, type="amount", decimals=2)
    value = _parse_fw_value("000000000123456", fw)
    assert value == Decimal("1234.56")
    assert isinstance(value, Decimal)


def test_trailer_informa_sin_abortar(bbva_spec, tmp_path: Path) -> None:
    from app.integration.mapping import normalize_fixed_width_file

    bad_trailer = tmp_path / "bad.txt"
    lines = BBVA_TXT.read_text(encoding="latin-1").splitlines()
    lines[-1] = "3300003000000000173456" + (" " * 58)
    bad_trailer.write_text("\n".join(lines) + "\n", encoding="latin-1")
    result = normalize_fixed_width_file(bad_trailer, bbva_spec)
    assert len(result.transactions) == 2
    assert result.trailer_report
    assert any("conteo" in msg for msg in result.trailer_report)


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
    dbname = f"integration_mapper_sftp_{uuid.uuid4().hex[:10]}"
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


def test_persist_bbva_sftp_idempotent(mapping_temp_db: str, bbva_spec, monkeypatch) -> None:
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
                VALUES ('bbva', 'MX', 'financial')
                RETURNING id
                """
            )
            cp_id = int(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'sftp') RETURNING id",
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

    first = persist_field_mappings(channel_version_id=cv_id, spec=bbva_spec)
    second = persist_field_mappings(channel_version_id=cv_id, spec=bbva_spec)
    assert first is not None
    assert second is None
    assert mapping_definition_hash(bbva_spec)

    close_pool()