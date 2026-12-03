"""Persistencia versionada de integration_specs."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from psycopg.types.json import Jsonb

from app.db import connection
from app.integration.api_spec import ApiSpec


def api_spec_content_hash(spec: ApiSpec) -> str:
    payload = spec.model_dump(mode="json")
    payload.pop("extracted_at", None)
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def spec_hash_exists(source_id: str, content_hash: str) -> bool:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 1 FROM integration_specs
                WHERE source_id = %s AND content_hash = %s
                """,
                (source_id, content_hash),
            )
            return cur.fetchone() is not None


def insert_api_spec(
    *,
    source_id: str,
    source_url: str,
    spec: ApiSpec,
) -> tuple[int, int] | None:
    """Inserta si el hash es nuevo. Devuelve (id, version) o None si ya existía."""
    content_hash = api_spec_content_hash(spec)
    if spec_hash_exists(source_id, content_hash):
        return None
    spec_json = spec.model_dump(mode="json")
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COALESCE(MAX(version), 0) AS max_version
                FROM integration_specs WHERE source_id = %s
                """,
                (source_id,),
            )
            row = cur.fetchone()
            version = int(row["max_version"]) + 1
            cur.execute(
                """
                INSERT INTO integration_specs
                    (source_id, source_url, version, content_hash, spec)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (source_id, source_url, version, content_hash, Jsonb(spec_json)),
            )
            new_id = int(cur.fetchone()["id"])
        conn.commit()
    return new_id, version


def load_latest_api_spec(source_id: str) -> tuple[ApiSpec, int] | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT spec, version
                FROM integration_specs
                WHERE source_id = %s
                ORDER BY version DESC, id DESC
                LIMIT 1
                """,
                (source_id,),
            )
            row = cur.fetchone()
    if not row:
        return None
    return ApiSpec.model_validate(row["spec"]), int(row["version"])


def list_integration_spec_source_ids() -> list[str]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT DISTINCT source_id
                FROM integration_specs
                ORDER BY source_id
                """
            )
            return [str(r["source_id"]) for r in cur.fetchall()]


def count_spec_versions(source_id: str) -> int:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*)::int AS n FROM integration_specs WHERE source_id = %s",
                (source_id,),
            )
            return int(cur.fetchone()["n"])