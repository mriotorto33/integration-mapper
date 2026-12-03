"""Persistencia de guías y clientes generados."""

from __future__ import annotations

import hashlib

from app.db import connection
from app.discovery.sources import load_sources


class MissingDiscoveryError(Exception):
    """No existe canal API en discovery para la fuente."""


def guide_content_hash(flow_markdown: str, code_python: str) -> str:
    payload = f"{flow_markdown}\n---\n{code_python}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _source_entry(source_id: str):
    try:
        entries = load_sources(source_ids=[source_id])
    except ValueError as exc:
        raise MissingDiscoveryError(str(exc)) from exc
    if not entries:
        raise MissingDiscoveryError(f"source id desconocido: {source_id}")
    return entries[0]


def resolve_latest_api_channel_version_id(source_id: str) -> int:
    """Última channel_version del canal type=api ligada a la fuente por evidencia."""
    entry = _source_entry(source_id)
    source_url = entry.url.rstrip("/")
    country = entry.country.upper()
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT lcv.id AS channel_version_id
                FROM latest_channel_versions lcv
                JOIN channels ch ON ch.id = lcv.channel_id
                JOIN counterparties c ON c.id = ch.counterparty_id
                WHERE ch.type = 'api'
                  AND c.country = %(country)s
                  AND ch.counterparty_id IN (
                    SELECT DISTINCT cv.counterparty_id
                    FROM evidence e
                    JOIN counterparty_versions cv
                      ON e.subject_type = 'counterparty_version'
                     AND e.subject_version_id = cv.id
                    WHERE trim(trailing '/' from e.source_url) = %(url)s
                    UNION
                    SELECT DISTINCT ch2.counterparty_id
                    FROM evidence e
                    JOIN channel_versions chv
                      ON e.subject_type = 'channel_version'
                     AND e.subject_version_id = chv.id
                    JOIN channels ch2 ON ch2.id = chv.channel_id
                    WHERE trim(trailing '/' from e.source_url) = %(url)s
                  )
                ORDER BY lcv.verified_at DESC, lcv.id DESC
                LIMIT 1
                """,
                {"url": source_url, "country": country},
            )
            row = cur.fetchone()
    if not row:
        raise MissingDiscoveryError(
            f"No hay canal API descubierto para la fuente {source_id!r} ({entry.url}). "
            "Ejecutá el relevamiento de descubrimiento para esa fuente antes de generar la guía."
        )
    return int(row["channel_version_id"])


def guide_hash_exists(source_id: str, content_hash: str) -> bool:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 1 FROM integration_guides
                WHERE source_id = %s AND content_hash = %s
                """,
                (source_id, content_hash),
            )
            return cur.fetchone() is not None


def insert_integration_guide(
    *,
    source_id: str,
    spec_version: int,
    slug: str,
    guide_markdown: str,
    client_python: str,
) -> int | None:
    """Inserta guía; guide_markdown/client_python se persisten como flow_markdown/code_python."""
    flow_markdown = guide_markdown
    code_python = client_python
    content_hash = guide_content_hash(flow_markdown, code_python)
    if guide_hash_exists(source_id, content_hash):
        return None
    channel_version_id = resolve_latest_api_channel_version_id(source_id)
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO integration_guides (
                    channel_version_id,
                    flow_markdown,
                    code_python,
                    source_id,
                    spec_version,
                    content_hash,
                    slug
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    channel_version_id,
                    flow_markdown,
                    code_python,
                    source_id,
                    spec_version,
                    content_hash,
                    slug,
                ),
            )
            row_id = int(cur.fetchone()["id"])
        conn.commit()
    return row_id