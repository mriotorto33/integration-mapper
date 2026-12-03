"""Procedencia (URL + fecha) y citas aparte."""

from __future__ import annotations

from typing import Any

from app.db import connection


def provenance_for_counterparty_version(counterparty_version_id: int) -> dict[str, Any]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT cv.valid_at AS verified_at
                FROM counterparty_versions cv
                WHERE cv.id = %s
                """,
                (counterparty_version_id,),
            )
            cv_row = cur.fetchone()
            cur.execute(
                """
                SELECT e.source_url, e.quote, e.quote_verified
                FROM evidence e
                WHERE e.subject_type = 'counterparty_version'
                  AND e.subject_version_id = %s
                ORDER BY e.id DESC
                LIMIT 1
                """,
                (counterparty_version_id,),
            )
            ev = cur.fetchone()
    verified_at = cv_row["verified_at"].isoformat() if cv_row and cv_row.get("verified_at") else None
    source_url = str(ev["source_url"]) if ev and ev.get("source_url") else None
    cita = str(ev["quote"]) if ev and ev.get("quote") else None
    return {
        "procedencia": {"source_url": source_url, "verified_at": verified_at},
        "cita": cita,
    }


def provenance_for_channel_version(channel_version_id: int) -> dict[str, Any]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT chv.verified_at
                FROM channel_versions chv
                WHERE chv.id = %s
                """,
                (channel_version_id,),
            )
            cv_row = cur.fetchone()
            cur.execute(
                """
                SELECT e.source_url, e.quote
                FROM evidence e
                WHERE e.subject_type = 'channel_version'
                  AND e.subject_version_id = %s
                ORDER BY e.id DESC
                LIMIT 1
                """,
                (channel_version_id,),
            )
            ev = cur.fetchone()
    verified_at = cv_row["verified_at"].isoformat() if cv_row and cv_row.get("verified_at") else None
    source_url = str(ev["source_url"]) if ev and ev.get("source_url") else None
    cita = str(ev["quote"]) if ev and ev.get("quote") else None
    return {
        "procedencia": {"source_url": source_url, "verified_at": verified_at},
        "cita": cita,
    }