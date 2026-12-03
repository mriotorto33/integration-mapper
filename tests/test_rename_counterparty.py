"""CLI de reclasificación manual de contrapartes."""

from __future__ import annotations

import os
import uuid
from pathlib import Path
from unittest.mock import patch
from urllib.parse import quote, urlparse

import psycopg
import pytest
from psycopg import sql
from psycopg.rows import dict_row

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.discovery.rename_counterparty import (
    MANUAL_RECLASS_NOTE,
    apply_counterparty_reclass,
    plan_counterparty_reclass,
)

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
def rename_temp_db():
    base = os.environ.get("TEST_DATABASE_URL")
    if not base:
        pytest.skip("TEST_DATABASE_URL no configurada")
    dbname = f"integration_mapper_rename_{uuid.uuid4().hex[:10]}"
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


def _seed_source(cur, *, url: str, kind: str) -> None:
    cur.execute(
        """
        INSERT INTO sources (url, kind, country)
        VALUES (%s, %s, 'MX')
        ON CONFLICT (url) DO NOTHING
        """,
        (url, kind),
    )


def _attach_evidence(cur, *, version_id: int, source_url: str) -> None:
    cur.execute(
        """
        INSERT INTO evidence
            (subject_type, subject_version_id, claim, source_url, quote, content_hash, quote_verified)
        VALUES ('counterparty_version', %s, 'nombre', %s, 'cita', 'hash', true)
        """,
        (version_id, source_url),
    )


def test_plan_requires_name_or_subtype() -> None:
    snap = {"name": "X", "subtype": "erp", "tax_id": None, "website": None}
    with pytest.raises(ValueError, match="name y/o --subtype"):
        plan_counterparty_reclass(counterparty_id=1, name=None, subtype=None, snapshot=snap)


def test_plan_subtype_only() -> None:
    snap = {"name": "Aspel SIIGO Nube", "subtype": "other", "tax_id": None, "website": None}
    plan = plan_counterparty_reclass(counterparty_id=135, name=None, subtype="erp", snapshot=snap)
    assert plan.after["name"] == "Aspel SIIGO Nube"
    assert plan.after["subtype"] == "erp"
    assert not plan.unchanged


def test_plan_name_and_subtype_unchanged() -> None:
    snap = {"name": "Aspel SAE", "subtype": "erp", "tax_id": None, "website": None}
    plan = plan_counterparty_reclass(
        counterparty_id=135,
        name="Aspel SAE",
        subtype="erp",
        snapshot=snap,
    )
    assert plan.unchanged


def test_apply_writes_manual_note_in_change_log() -> None:
    plan = plan_counterparty_reclass(
        counterparty_id=9,
        name="Aspel SAE",
        subtype="erp",
        snapshot={"name": "Aspel SIIGO Nube", "subtype": "other", "tax_id": None, "website": None},
    )
    with (
        patch(
            "app.discovery.rename_counterparty.latest_display_counterparty_version",
            return_value={"id": 88, "name": "x", "subtype": "other"},
        ),
        patch("app.discovery.rename_counterparty.create_survey_run", return_value=100) as run_mock,
        patch("app.discovery.rename_counterparty.insert_counterparty_version", return_value=501) as ver_mock,
        patch("app.discovery.rename_counterparty.copy_counterparty_version_evidence") as copy_mock,
        patch("app.discovery.rename_counterparty.touch_counterparty_version_valid_at") as touch_mock,
        patch("app.discovery.rename_counterparty.insert_change_log") as log_mock,
        patch("app.discovery.rename_counterparty.finish_survey_run") as finish_mock,
    ):
        vid = apply_counterparty_reclass(plan)
    assert vid == 501
    run_mock.assert_called_once()
    assert run_mock.call_args.args[0]["reason"] == MANUAL_RECLASS_NOTE
    ver_mock.assert_called_once_with(
        counterparty_id=9,
        run_id=100,
        name="Aspel SAE",
        subtype="erp",
        tax_id=None,
        website=None,
    )
    copy_mock.assert_called_once_with(source_version_id=88, target_version_id=501)
    touch_mock.assert_called_once_with(501)
    log_mock.assert_called_once()
    assert log_mock.call_args.kwargs["after"]["nota"] == MANUAL_RECLASS_NOTE
    finish_mock.assert_called_once()


def test_rename_counterparty_cli_dry_run() -> None:
    import app.discovery.rename_counterparty as rename_cli

    with (
        patch("app.discovery.rename_counterparty.get_pool", lambda _s: None),
        patch("app.discovery.rename_counterparty.close_pool", lambda: None),
        patch(
            "app.discovery.rename_counterparty.load_snapshot",
            return_value={"name": "Aspel SIIGO Nube", "subtype": "erp", "tax_id": None, "website": None},
        ),
        patch("app.discovery.rename_counterparty.apply_counterparty_reclass") as apply_mock,
    ):
        code = rename_cli.main(["--id", "135", "--name", "Aspel SAE"])
    assert code == 0
    apply_mock.assert_not_called()


def test_reclass_updates_latest_counterparty_versions(rename_temp_db: str, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", rename_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    try:
        with psycopg.connect(rename_temp_db, autocommit=True, row_factory=dict_row) as conn:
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
                    VALUES ('aspel-one', 'MX', 'management_system')
                    RETURNING id
                    """
                )
                cp_id = int(cur.fetchone()["id"])
                _seed_source(cur, url="https://example.com/evidence", kind="evidence")
                cur.execute(
                    """
                    INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype, valid_at)
                    VALUES (%s, %s, 'Aspel SIIGO Nube', 'other', now() - interval '1 day')
                    RETURNING id
                    """,
                    (cp_id, run_id),
                )
                old_vid = int(cur.fetchone()["id"])
                _attach_evidence(cur, version_id=old_vid, source_url="https://example.com/evidence")

        plan = plan_counterparty_reclass(
            counterparty_id=cp_id,
            name="Aspel SAE",
            subtype="erp",
            snapshot={"name": "Aspel SIIGO Nube", "subtype": "other", "tax_id": None, "website": None},
        )
        apply_counterparty_reclass(plan)

        with psycopg.connect(rename_temp_db, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT name, subtype
                    FROM latest_counterparty_versions
                    WHERE canonical_id = %s
                    """,
                    (cp_id,),
                )
                row = cur.fetchone()
                assert row is not None
                assert row["name"] == "Aspel SAE"
                assert row["subtype"] == "erp"
    finally:
        close_pool()


def test_reclass_merged_group_copies_winning_evidence(rename_temp_db: str, monkeypatch) -> None:
    """La evidencia copiada es la de la versión visible, aunque viva en un merged_id."""
    monkeypatch.setenv("DATABASE_URL", rename_temp_db)
    reset_settings_cache()
    get_pool(get_settings())
    try:
        with psycopg.connect(rename_temp_db, autocommit=True, row_factory=dict_row) as conn:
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
                cp_canonical = int(cur.fetchone()["id"])
                cur.execute(
                    """
                    INSERT INTO counterparties (slug, country, kind)
                    VALUES ('aspel-siigo', 'MX', 'management_system')
                    RETURNING id
                    """
                )
                cp_merged = int(cur.fetchone()["id"])
                _seed_source(cur, url="https://example.com/evidence", kind="evidence")
                _seed_source(cur, url="https://example.com/registry", kind="registry")
                cur.execute(
                    """
                    INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
                    VALUES (%s, %s, 'Aspel SAE', 'erp')
                    RETURNING id
                    """,
                    (cp_canonical, run_id),
                )
                vid_canonical = int(cur.fetchone()["id"])
                _attach_evidence(cur, version_id=vid_canonical, source_url="https://example.com/evidence")
                cur.execute(
                    """
                    INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
                    VALUES (%s, %s, 'Aspel SIIGO Nube', 'other')
                    RETURNING id
                    """,
                    (cp_merged, run_id),
                )
                vid_merged = int(cur.fetchone()["id"])
                _attach_evidence(cur, version_id=vid_merged, source_url="https://example.com/registry")
                cur.execute(
                    """
                    INSERT INTO counterparty_merges (merged_id, canonical_id, reason, run_id)
                    VALUES (%s, %s, 'test', %s)
                    """,
                    (cp_merged, cp_canonical, run_id),
                )

        plan = plan_counterparty_reclass(
            counterparty_id=cp_canonical,
            name="Aspel SAE",
            subtype="erp",
            snapshot={"name": "Aspel SIIGO Nube", "subtype": "other", "tax_id": None, "website": None},
        )
        apply_counterparty_reclass(plan)

        with psycopg.connect(rename_temp_db, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT name, subtype, counterparty_id
                    FROM latest_counterparty_versions
                    WHERE canonical_id = %s
                    """,
                    (cp_canonical,),
                )
                row = cur.fetchone()
                assert row is not None
                assert row["name"] == "Aspel SAE"
                assert row["subtype"] == "erp"
                assert int(row["counterparty_id"]) == cp_canonical
    finally:
        close_pool()


def test_rename_counterparty_cli_both_fields() -> None:
    import app.discovery.rename_counterparty as rename_cli

    with (
        patch("app.discovery.rename_counterparty.get_pool", lambda _s: None),
        patch("app.discovery.rename_counterparty.close_pool", lambda: None),
        patch(
            "app.discovery.rename_counterparty.load_snapshot",
            return_value={"name": "X", "subtype": "other", "tax_id": None, "website": None},
        ),
        patch("app.discovery.rename_counterparty.apply_counterparty_reclass") as apply_mock,
    ):
        code = rename_cli.main(["--id", "1", "--name", "Y", "--subtype", "bank"])
    assert code == 0
    apply_mock.assert_not_called()