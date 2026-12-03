"""Apply de consolidación usa la misma canónica que el plan imprime."""

from __future__ import annotations

import os
import uuid
from pathlib import Path
from urllib.parse import quote, urlparse

import psycopg
import pytest
from psycopg import sql
from psycopg.rows import dict_row

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.discovery.consolidate_core import plan_consolidation
from app.discovery.repository import apply_consolidation_plan, load_counterparty_records

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "migrations"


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
def consolidate_temp_db():
    base = os.environ.get("TEST_DATABASE_URL")
    if not base:
        pytest.skip("TEST_DATABASE_URL no configurada")
    dbname = f"integration_mapper_cons_{uuid.uuid4().hex[:10]}"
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


def test_apply_uses_plan_group_canonical(consolidate_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", consolidate_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    try:
        with psycopg.connect(
            consolidate_temp_db,
            autocommit=True,
            row_factory=dict_row,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO survey_runs (status, finished_at, config)
                    VALUES ('success', now(), '{}'::jsonb)
                    RETURNING id
                    """
                )
                run_id = int(cur.fetchone()["id"])
                cur.execute(
                    """
                    INSERT INTO counterparties (slug, country, kind)
                    VALUES ('aspel-sae', 'MX', 'management_system')
                    RETURNING id
                    """
                )
                cp_sae = int(cur.fetchone()["id"])
                cur.execute(
                    """
                    INSERT INTO counterparties (slug, country, kind)
                    VALUES ('aspel-siigo-nube', 'MX', 'management_system')
                    RETURNING id
                    """
                )
                cp_siigo = int(cur.fetchone()["id"])
                for cp_id, name in ((cp_sae, "Aspel SAE"), (cp_siigo, "Aspel SIIGO Nube")):
                    cur.execute(
                        """
                        INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
                        VALUES (%s, %s, %s, 'erp')
                        """,
                        (cp_id, run_id, name),
                    )

        rows = load_counterparty_records()
        aspel_rows = [r for r in rows if r.id in (cp_sae, cp_siigo)]
        assert len(aspel_rows) == 2
        plan = plan_consolidation(aspel_rows)
        assert len(plan.groups) == 1
        group = plan.groups[0]
        assert group.canonical.id == cp_sae

        apply_consolidation_plan(plan)

        with psycopg.connect(consolidate_temp_db, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT merged_id, canonical_id
                    FROM counterparty_merges_latest
                    WHERE merged_id = %s
                    """,
                    (cp_siigo,),
                )
                row = cur.fetchone()
                assert row is not None
                assert int(row["canonical_id"]) == group.canonical.id

        for merge in plan.merges:
            assert merge.canonical_id == group.canonical.id
    finally:
        close_pool()

