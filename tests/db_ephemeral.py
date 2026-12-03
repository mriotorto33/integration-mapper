"""Base PostgreSQL efímera para tests de integración (migraciones + teardown seguro)."""

from __future__ import annotations

import os
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from urllib.parse import quote, urlparse

import psycopg
import pytest
from psycopg import sql

from app.config import reset_settings_cache
from app.db import close_pool
from app.paths import ROOT
from tests.db_guard import ensure_database_exists_and_migrated, require_writable_test_database_url

MIGRATIONS = ROOT / "migrations"


def admin_conninfo(db_url: str) -> str:
    """Conexión al catálogo ``postgres`` (crear/eliminar bases efímeras)."""
    parsed = urlparse(db_url)
    return parsed._replace(path="/postgres").geturl()


def build_db_url(base_url: str, dbname: str) -> str:
    parsed = urlparse(base_url)
    user = quote(parsed.username or "", safe="")
    password = quote(parsed.password or "", safe="")
    host = parsed.hostname or "localhost"
    port = parsed.port or 5432
    auth = f"{user}:{password}@" if user else ""
    return f"postgresql://{auth}{host}:{port}/{dbname}"


def apply_migrations(conninfo: str) -> None:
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


@contextmanager
def ephemeral_migrated_database(dbname_prefix: str) -> Iterator[str]:
    """
    Crea DB temporal, aplica migraciones y al salir cierra el pool global,
    restaura DATABASE_URL y elimina la base.
    """
    base = require_writable_test_database_url()
    ensure_database_exists_and_migrated(base)
    saved_database_url = os.environ.get("DATABASE_URL")
    dbname = f"{dbname_prefix}{uuid.uuid4().hex[:10]}"
    admin = admin_conninfo(base)
    with psycopg.connect(admin, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))
    conninfo = build_db_url(base, dbname)
    try:
        apply_migrations(conninfo)
        yield conninfo
    finally:
        close_pool()
        reset_settings_cache()
        if saved_database_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = saved_database_url
        reset_settings_cache()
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