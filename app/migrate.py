"""Aplica migrations/*.sql en orden y registra versiones en schema_migrations."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from app.config import get_settings
from app.db import close_pool, connection, get_pool
from app.logging import setup_logging

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"

logger = logging.getLogger(__name__)


def ensure_schema_migrations_table() -> None:
    sql = """
    CREATE TABLE IF NOT EXISTS schema_migrations (
        version TEXT PRIMARY KEY,
        applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
    );
    """
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()


def applied_versions() -> set[str]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version FROM schema_migrations ORDER BY version")
            rows = cur.fetchall()
    return {row["version"] for row in rows}


def apply_migration(version: str, sql: str) -> None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            cur.execute(
                "INSERT INTO schema_migrations (version) VALUES (%s)",
                (version,),
            )
        conn.commit()
    logger.info("Migración aplicada", extra={"version": version})


def run_migrations() -> int:
    ensure_schema_migrations_table()
    done = applied_versions()
    files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    applied = 0
    for path in files:
        version = path.name
        if version in done:
            logger.info("Migración ya aplicada, omitiendo", extra={"version": version})
            continue
        sql = path.read_text(encoding="utf-8")
        apply_migration(version, sql)
        applied += 1
    return applied


def main() -> int:
    settings = get_settings()
    setup_logging(settings.log_level)
    get_pool(settings)
    try:
        count = run_migrations()
        logger.info("Migraciones completadas", extra={"nuevas": count})
        return 0
    finally:
        close_pool()


if __name__ == "__main__":
    sys.exit(main())