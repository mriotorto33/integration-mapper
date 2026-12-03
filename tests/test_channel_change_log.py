"""change_log centralizado para canales y channel_versions."""

from __future__ import annotations

import psycopg
import pytest
from psycopg.rows import dict_row

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.discovery.channel_persist import persist_channel_version_change
from app.discovery.counterparty_identity import canonical_slug_for_name
from app.discovery.models import SourceEntry
from app.integration.api_channel_from_spec import persist_api_spec_and_channel
from app.integration.api_spec_validate import validate_api_spec_draft
from app.integration.api_spec_extract import draft_from_fixture
from tests.db_ephemeral import ephemeral_migrated_database
from tests.test_api_spec_fintoc import FINTOC_URL, SOURCE_ID

FIXTURES = __import__("pathlib").Path(__file__).resolve().parent / "fixtures" / "integration"


@pytest.fixture
def chlog_db():
    with ephemeral_migrated_database("integration_mapper_chlog_") as conninfo:
        yield conninfo


def _seed_cp(conn, *, name: str = "Fintoc", country: str = "MX") -> int:
    slug = canonical_slug_for_name(name, country=country)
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
            VALUES (%s, %s, 'financial')
            RETURNING id
            """,
            (slug, country),
        )
        cp_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparty_versions (counterparty_id, run_id, name, subtype)
            VALUES (%s, %s, %s, 'fintech')
            """,
            (cp_id, run_id, name),
        )
    return cp_id


def _fintoc_source() -> SourceEntry:
    return SourceEntry.model_validate(
        {
            "id": SOURCE_ID,
            "country": "MX",
            "kind": "evidence",
            "url": FINTOC_URL,
            "counterparty": "Fintoc",
            "channel_type": "api",
            "notes": "test",
        }
    )


def _fintoc_spec():
    draft = draft_from_fixture((FIXTURES / f"{SOURCE_ID}.json").read_text(encoding="utf-8"))
    page = (FIXTURES / f"{SOURCE_ID}.txt").read_text(encoding="utf-8")
    return validate_api_spec_draft(
        draft,
        pages={FINTOC_URL: page},
        source_ids=[SOURCE_ID],
        source_urls=[FINTOC_URL],
    )


def test_api_spec_alta_genera_channel_added(chlog_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", chlog_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(chlog_db, autocommit=True) as conn:
        _seed_cp(conn)

    result = persist_api_spec_and_channel(
        source=_fintoc_source(),
        source_id=SOURCE_ID,
        source_url=FINTOC_URL,
        spec=_fintoc_spec(),
    )
    assert result.channel_created is True

    with psycopg.connect(chlog_db, autocommit=True, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT subject_type, change_type, before, after
                FROM change_log
                WHERE subject_type = 'channel'
                ORDER BY id DESC
                LIMIT 1
                """
            )
            row = cur.fetchone()
    assert row is not None
    assert row["change_type"] == "added"
    assert row["before"] is None
    assert row["after"]["type"] == "api"
    close_pool()


def test_version_modificada_genera_channel_version_modified(
    chlog_db: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", chlog_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(chlog_db, autocommit=True) as conn:
        cp_id = _seed_cp(conn, name="Banco Chlog", country="UY")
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
                "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'sftp') RETURNING id",
                (cp_id,),
            )
            channel_id = int(cur.fetchone()[0])

    persist_channel_version_change(
        run_id=run_id,
        channel_id=channel_id,
        channel_type="sftp",
        channel_created=True,
        status="active",
        details={"proposito": "extractos", "notes": "v1"},
        evidence_claim="canal",
        evidence_url="https://example.test/1",
        evidence_quote="cita v1",
        content_hash="abc",
    )
    cv_id = persist_channel_version_change(
        run_id=run_id,
        channel_id=channel_id,
        channel_type="sftp",
        status="active",
        details={"proposito": "pagos", "notes": "v2"},
        evidence_claim="canal",
        evidence_url="https://example.test/2",
        evidence_quote="cita v2",
        content_hash="def",
    )
    assert cv_id.channel_version_id is not None

    with psycopg.connect(chlog_db, autocommit=True, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT subject_type, subject_id, change_type, before, after
                FROM change_log
                WHERE subject_type = 'channel_version'
                ORDER BY id DESC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            cur.execute(
                "SELECT COUNT(*)::int AS n FROM channel_versions WHERE channel_id = %s",
                (channel_id,),
            )
            cv_count = int(cur.fetchone()["n"])
    assert row["change_type"] == "modified"
    assert row["before"]["proposito"] == "extractos"
    assert row["after"]["proposito"] == "pagos"
    assert int(row["subject_id"]) == cv_id.channel_version_id
    assert cv_count == 2
    close_pool()


def test_version_identica_no_genera_fila(chlog_db: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", chlog_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(chlog_db, autocommit=True) as conn:
        cp_id = _seed_cp(conn, name="Idem Chlog", country="UY")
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
                "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'email') RETURNING id",
                (cp_id,),
            )
            channel_id = int(cur.fetchone()[0])

    details = {"proposito": "extractos", "notes": "igual"}
    kw = dict(
        run_id=run_id,
        channel_id=channel_id,
        channel_type="email",
        channel_created=True,
        status="active",
        details=details,
        evidence_claim="canal",
        evidence_url="https://example.test/x",
        evidence_quote="misma cita",
        content_hash="h1",
    )
    first = persist_channel_version_change(**kw)
    assert first.inserted
    second = persist_channel_version_change(**{**kw, "channel_created": False})
    assert not second.inserted

    with psycopg.connect(chlog_db, autocommit=True, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*)::int AS n FROM change_log
                WHERE subject_type IN ('channel', 'channel_version')
                """
            )
            log_n = int(cur.fetchone()["n"])
            cur.execute("SELECT COUNT(*)::int AS n FROM channel_versions WHERE channel_id = %s", (channel_id,))
            cv_n = int(cur.fetchone()["n"])
    assert log_n == 1
    assert cv_n == 1
    close_pool()