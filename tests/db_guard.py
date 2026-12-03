"""URLs de Postgres seguras para tests que escriben (nunca la base de desarrollo)."""

from __future__ import annotations

import os
from urllib.parse import urlparse

import psycopg
import pytest
from psycopg import sql


def database_name_from_url(url: str) -> str:
    path = urlparse(url).path.strip("/")
    if not path:
        msg = f"URL sin nombre de base de datos: {url!r}"
        raise ValueError(msg)
    return path


def require_writable_test_database_url() -> str:
    """
    URL obligatoria para tests que insertan/actualizan.
    Debe ser distinta de DATABASE_URL y terminar en ``_test``.
    """
    test_url = os.environ.get("TEST_DATABASE_URL")
    if not test_url or not str(test_url).strip():
        pytest.skip(
            "TEST_DATABASE_URL no configurada. "
            "Configurá una base dedicada, por ejemplo …/integration_mapper_test (ver .env.example).",
        )
    prod_url = os.environ.get("DATABASE_URL", "")
    test_name = database_name_from_url(test_url)
    if not test_name.endswith("_test"):
        pytest.skip(
            f"TEST_DATABASE_URL debe apuntar a una base cuyo nombre termine en '_test' "
            f"(actual: {test_name!r}). Ejemplo: postgresql://…/integration_mapper_test",
        )
    if prod_url.strip():
        prod_name = database_name_from_url(prod_url)
        if test_name == prod_name:
            pytest.skip(
                f"TEST_DATABASE_URL y DATABASE_URL apuntan a la misma base ({test_name!r}). "
                "Los tests que escriben no pueden usar la base de desarrollo.",
            )
    return test_url.strip()


def ensure_database_exists_and_migrated(database_url: str) -> None:
    """Crea la base si falta y aplica migraciones pendientes (idempotente)."""
    from tests.db_ephemeral import admin_conninfo, apply_migrations

    dbname = database_name_from_url(database_url)
    admin = admin_conninfo(database_url)
    with psycopg.connect(admin, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
            if not cur.fetchone():
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))
    apply_migrations(database_url)