"""Exportación a archivos (solo lectura, base efímera)."""

from __future__ import annotations

import csv
import json
import uuid
from pathlib import Path

import psycopg
import pytest

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.export import (
    CANAL_COLUMNS,
    CAMBIOS_COLUMNS,
    CONTRAPARTE_COLUMNS,
    export_all,
)
from app.integration.field_mappings_repository import persist_field_mappings
from app.integration.mapping import load_mapping_yaml
from app.paths import ROOT
from tests.db_ephemeral import ephemeral_migrated_database
from tests.test_load_mappings import _insert_run_and_cv

BCU_MAPPING = ROOT / "integrations" / "email" / "bcu" / "mapping.yaml"


@pytest.fixture(scope="module")
def export_db():
    with ephemeral_migrated_database("integration_mapper_export_") as conninfo:
        yield conninfo


def _seed_export_data(conn) -> None:
    slug = f"exp-bco-{uuid.uuid4().hex[:8]}"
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
            VALUES (%s, 'UY', 'financial')
            RETURNING id
            """,
            (slug,),
        )
        cp_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO counterparty_versions (
                counterparty_id, run_id, name, subtype, tax_id, website
            )
            VALUES (%s, %s, %s, 'bank', 'RUT123', 'https://banco.test')
            RETURNING id
            """,
            (cp_id, run_id, "Banco Exportado"),
        )
        cpv_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO evidence (
                subject_type, subject_version_id, claim, source_url, quote, quote_verified
            )
            VALUES ('counterparty_version', %s, 'nombre', 'https://fuente.test/cp', 'cita', true)
            """,
            (cpv_id,),
        )
        cur.execute(
            "INSERT INTO channels (counterparty_id, type) VALUES (%s, 'email') RETURNING id",
            (cp_id,),
        )
        ch_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO channel_versions (channel_id, run_id, status, details)
            VALUES (%s, %s, 'active', '{"proposito": "extractos"}'::jsonb)
            RETURNING id
            """,
            (ch_id, run_id),
        )
        chv_id = int(cur.fetchone()[0])
        cur.execute(
            """
            INSERT INTO evidence (
                subject_type, subject_version_id, claim, source_url, quote, quote_verified
            )
            VALUES ('channel_version', %s, 'canal', 'https://fuente.test/ch', 'email', true)
            """,
            (chv_id,),
        )
        cur.execute(
            """
            INSERT INTO change_log (
                run_id, subject_type, subject_id, change_type, before, after
            )
            VALUES (%s, 'channel', %s, 'added', NULL, '{"tipo": "email"}'::jsonb)
            """,
            (run_id, ch_id),
        )
    cv_mapping = _insert_run_and_cv(
        conn,
        slug=f"map-{uuid.uuid4().hex[:8]}",
        country="UY",
        kind="financial",
        name="Banco Central del Uruguay (BCU)",
        channel="email",
        subtype="bank",
    )
    spec = load_mapping_yaml(BCU_MAPPING)
    persist_field_mappings(channel_version_id=cv_mapping, spec=spec)


def _count_view(conninfo: str, view: str) -> int:
    with psycopg.connect(conninfo, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*)::int FROM {view}")
            return int(cur.fetchone()[0])


@pytest.fixture
def export_out(tmp_path: Path) -> Path:
    return tmp_path / "out"


def test_export_columnas_y_conteos(
    export_db: str,
    export_out: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", export_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(export_db, autocommit=True) as conn:
        _seed_export_data(conn)

    export_all(export_out)

    with (export_out / "contrapartes.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        assert next(reader) == list(CONTRAPARTE_COLUMNS)
    with (export_out / "canales.csv").open(encoding="utf-8", newline="") as f:
        assert next(csv.reader(f)) == list(CANAL_COLUMNS)
    with (export_out / "cambios.csv").open(encoding="utf-8", newline="") as f:
        assert next(csv.reader(f)) == list(CAMBIOS_COLUMNS)

    contrapartes = json.loads((export_out / "contrapartes.json").read_text(encoding="utf-8"))
    canales = json.loads((export_out / "canales.json").read_text(encoding="utf-8"))
    cambios = json.loads((export_out / "cambios.json").read_text(encoding="utf-8"))
    mapeos = json.loads((export_out / "mapeos.json").read_text(encoding="utf-8"))

    assert len(contrapartes) == _count_view(export_db, "latest_counterparty_versions")
    assert len(canales) == _count_view(export_db, "latest_channel_versions")
    with psycopg.connect(export_db, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*)::int FROM change_log")
            assert len(cambios) == int(cur.fetchone()[0])
    assert mapeos and mapeos[0].get("mapeo_disponible") is True
    assert "ilustrativo" in mapeos[0]
    close_pool()


def test_export_idempotente(
    export_db: str,
    export_out: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", export_db)
    reset_settings_cache()
    get_pool(get_settings())
    with psycopg.connect(export_db, autocommit=True) as conn:
        _seed_export_data(conn)

    export_all(export_out)
    snapshots = {
        p.name: p.read_bytes()
        for p in sorted(export_out.iterdir())
        if p.is_file()
    }
    export_all(export_out)
    for name, first in snapshots.items():
        assert (export_out / name).read_bytes() == first, name
    close_pool()