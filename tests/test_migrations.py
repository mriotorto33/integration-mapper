"""Aplica migraciones en base temporal (solo si TEST_DATABASE_URL)."""

from __future__ import annotations

import os
import uuid
from pathlib import Path
from urllib.parse import quote, unquote, urlparse, urlunparse

import psycopg
import pytest
from psycopg import sql

MIGRATIONS_DIR = Path(__file__).resolve().parents[1] / "migrations"


def _admin_conninfo(db_url: str) -> tuple[str, dict]:
    parsed = urlparse(db_url)
    admin_path = "/postgres" if parsed.path in ("", "/") else parsed.path
    admin = parsed._replace(path=admin_path)
    conninfo = urlunparse(admin)
    return conninfo, {
        "host": parsed.hostname,
        "port": parsed.port or 5432,
        "user": unquote(parsed.username or ""),
        "password": unquote(parsed.password or ""),
    }


def _build_db_url(base_url: str, dbname: str) -> str:
    parsed = urlparse(base_url)
    user = quote(parsed.username or "", safe="")
    password = quote(parsed.password or "", safe="")
    host = parsed.hostname or "localhost"
    port = parsed.port or 5432
    auth = f"{user}:{password}@" if user else ""
    return f"postgresql://{auth}{host}:{port}/{dbname}"


def _ensure_schema_migrations(cur: psycopg.Cursor) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version TEXT PRIMARY KEY,
            applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        """
    )


def _apply_sql_files(conninfo: str) -> list[str]:
    applied: list[str] = []
    files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    with psycopg.connect(conninfo, autocommit=True) as conn:
        with conn.cursor() as cur:
            _ensure_schema_migrations(cur)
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
                applied.append(version)
    return applied


def _integration_guides_has_flow_columns(conninfo: str) -> bool:
    with psycopg.connect(conninfo, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND table_name = 'integration_guides'
                """
            )
            cols = {row[0] for row in cur.fetchall()}
    required = {
        "channel_version_id",
        "flow_markdown",
        "code_python",
        "created_at",
        "source_id",
        "spec_version",
        "content_hash",
        "slug",
    }
    return required.issubset(cols)


@pytest.fixture(scope="module")
def temp_migrations_db() -> str:
    base = os.environ.get("TEST_DATABASE_URL")
    if not base:
        pytest.skip("TEST_DATABASE_URL no configurada")
    dbname = f"integration_mapper_mig_{uuid.uuid4().hex[:12]}"
    admin_conninfo, _ = _admin_conninfo(base)
    with psycopg.connect(admin_conninfo, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)),
            )
    conninfo = _build_db_url(base, dbname)
    try:
        yield conninfo
    finally:
        with psycopg.connect(admin_conninfo, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    sql.SQL(
                        "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                        "WHERE datname = %s AND pid <> pg_backend_pid()"
                    ),
                    (dbname,),
                )
                cur.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(dbname)))


def test_migrations_001_to_007_on_empty_db(temp_migrations_db: str) -> None:
    applied = _apply_sql_files(temp_migrations_db)
    assert "001_init.sql" in applied
    assert "007_integration_guides.sql" in applied
    assert _integration_guides_has_flow_columns(temp_migrations_db)


def test_migration_007_is_idempotent(temp_migrations_db: str) -> None:
    sql_007 = (MIGRATIONS_DIR / "007_integration_guides.sql").read_text(encoding="utf-8")
    with psycopg.connect(temp_migrations_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(sql_007)
            cur.execute(sql_007)