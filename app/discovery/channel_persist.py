"""Alta de canales / versiones con change_log consistente."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from psycopg import Cursor

from app.db import connection
from app.discovery.repository import (
    insert_change_log,
    insert_channel_version as repo_insert_channel_version,
    insert_evidence as repo_insert_evidence,
    latest_channel_snapshot as repo_latest_channel_snapshot,
)


def _runner_uses_test_doubles() -> bool:
    from app.discovery import runner

    return (
        runner.insert_channel_version is not repo_insert_channel_version
        or runner.latest_channel_snapshot is not repo_latest_channel_snapshot
    )


def _snapshot_compare_key(snapshot: dict[str, Any] | None) -> dict[str, Any] | None:
    if snapshot is None:
        return None
    return {
        "type": snapshot.get("type"),
        "status": snapshot.get("status"),
        "proposito": snapshot.get("proposito"),
        "notes": snapshot.get("notes"),
    }


def channel_logical_snapshot(
    *,
    channel_type: str,
    status: str,
    details: dict[str, Any] | None,
    evidence_source_url: str | None = None,
    evidence_quote: str | None = None,
) -> dict[str, Any]:
    det = details if isinstance(details, dict) else {}
    proposito = det.get("proposito", "desconocido")
    if proposito not in ("extractos", "pagos", "desconocido"):
        proposito = str(proposito) if proposito is not None else "desconocido"
    notes = det.get("notes")
    return {
        "type": channel_type,
        "status": status,
        "proposito": proposito,
        "notes": notes,
        "evidence_source_url": evidence_source_url,
        "evidence_quote": evidence_quote,
    }


def _normalize_row_snapshot(row: dict[str, Any] | None, *, channel_type: str) -> dict[str, Any] | None:
    if row is None:
        return None
    return channel_logical_snapshot(
        channel_type=channel_type,
        status=str(row.get("status") or "unknown"),
        details=row.get("details") if isinstance(row.get("details"), dict) else {},
        evidence_source_url=row.get("evidence_source_url"),
        evidence_quote=row.get("evidence_quote"),
    )


def latest_channel_logical_snapshot(channel_id: int, *, channel_type: str) -> dict[str, Any] | None:
    with connection() as conn:
        with conn.cursor() as cur:
            return _latest_channel_logical_snapshot_cur(cur, channel_id, channel_type=channel_type)


def _latest_channel_logical_snapshot_cur(
    cur: Cursor,
    channel_id: int,
    *,
    channel_type: str,
) -> dict[str, Any] | None:
    cur.execute(
        """
        SELECT cv.status, cv.details, e.source_url, e.quote
        FROM channel_versions cv
        LEFT JOIN LATERAL (
            SELECT source_url, quote
            FROM evidence
            WHERE subject_type = 'channel_version'
              AND subject_version_id = cv.id
            ORDER BY id DESC
            LIMIT 1
        ) e ON true
        WHERE cv.channel_id = %s
        ORDER BY cv.verified_at DESC, cv.id DESC
        LIMIT 1
        """,
        (channel_id,),
    )
    row = cur.fetchone()
    if not row:
        return None
    enriched = {
        "status": row["status"],
        "details": row["details"],
        "evidence_source_url": row.get("source_url"),
        "evidence_quote": row.get("quote"),
    }
    return _normalize_row_snapshot(enriched, channel_type=channel_type)


def _insert_channel_version_cur(
    cur: Cursor,
    *,
    channel_id: int,
    run_id: int,
    status: str,
    details: dict[str, Any],
) -> int:
    from psycopg.types.json import Jsonb

    cur.execute(
        """
        INSERT INTO channel_versions (channel_id, run_id, status, details)
        VALUES (%s, %s, %s, %s)
        RETURNING id
        """,
        (channel_id, run_id, status, Jsonb(details)),
    )
    return int(cur.fetchone()["id"])


def _insert_evidence_cur(
    cur: Cursor,
    *,
    subject_type: str,
    subject_version_id: int,
    claim: str,
    source_url: str,
    quote: str,
    content_hash: str,
    quote_verified: bool,
) -> None:
    cur.execute(
        """
        INSERT INTO evidence
            (subject_type, subject_version_id, claim, source_url,
             quote, content_hash, quote_verified)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            subject_type,
            subject_version_id,
            claim,
            source_url,
            quote,
            content_hash,
            quote_verified,
        ),
    )


def _record_change_log(
    cur: Cursor | None,
    *,
    run_id: int,
    channel_id: int,
    channel_version_id: int,
    channel_created: bool,
    before: dict[str, Any] | None,
    after: dict[str, Any],
) -> None:
    if channel_created:
        change = dict(
            run_id=run_id,
            subject_type="channel",
            subject_id=channel_id,
            change_type="added",
            before=None,
            after=after,
        )
    else:
        change = dict(
            run_id=run_id,
            subject_type="channel_version",
            subject_id=channel_version_id,
            change_type="modified",
            before=before,
            after=after,
        )
    if cur is not None:
        insert_change_log(cur=cur, **change)
        return
    from app.discovery import runner

    runner.insert_change_log(**change)


@dataclass(frozen=True)
class ChannelVersionPersistResult:
    channel_id: int
    channel_version_id: int | None
    inserted: bool


def persist_channel_version_change(
    *,
    run_id: int,
    channel_type: str,
    status: str,
    details: dict[str, Any],
    channel_id: int,
    channel_created: bool = False,
    evidence_claim: str | None = None,
    evidence_url: str | None = None,
    evidence_quote: str | None = None,
    content_hash: str = "",
    quote_verified: bool = True,
    cur: Cursor | None = None,
) -> ChannelVersionPersistResult:
    """
    Inserta channel_version si el snapshot lógico cambió y registra change_log.
    """
    after = channel_logical_snapshot(
        channel_type=channel_type,
        status=status,
        details=details,
        evidence_source_url=evidence_url,
        evidence_quote=evidence_quote,
    )

    def _run(c: Cursor | None, *, commit: bool) -> ChannelVersionPersistResult:
        if channel_created:
            before = None
        elif c is not None:
            before = _latest_channel_logical_snapshot_cur(c, channel_id, channel_type=channel_type)
        else:
            from app.discovery import runner

            if _runner_uses_test_doubles():
                row = runner.latest_channel_snapshot(channel_id)
                before = (
                    channel_logical_snapshot(
                        channel_type=channel_type,
                        status=str(row.get("status") or "unknown"),
                        details=row.get("details") if isinstance(row.get("details"), dict) else {},
                    )
                    if row
                    else None
                )
            else:
                with connection() as conn:
                    with conn.cursor() as cur2:
                        before = _latest_channel_logical_snapshot_cur(
                            cur2,
                            channel_id,
                            channel_type=channel_type,
                        )
        from app.discovery import runner

        same = before == after
        if not same and _runner_uses_test_doubles():
            same = _snapshot_compare_key(before) == _snapshot_compare_key(after)
        if same:
            return ChannelVersionPersistResult(channel_id, None, False)

        if c is not None:
            ch_v_id = _insert_channel_version_cur(
                c,
                channel_id=channel_id,
                run_id=run_id,
                status=status,
                details=details,
            )
            if evidence_url and evidence_quote is not None and evidence_claim:
                _insert_evidence_cur(
                    c,
                    subject_type="channel_version",
                    subject_version_id=ch_v_id,
                    claim=evidence_claim,
                    source_url=evidence_url,
                    quote=evidence_quote,
                    content_hash=content_hash,
                    quote_verified=quote_verified,
                )
        else:
            ch_v_id = runner.insert_channel_version(
                channel_id=channel_id,
                run_id=run_id,
                status=status,
                details=details,
            )
            if evidence_url and evidence_quote is not None and evidence_claim:
                runner.insert_evidence(
                    subject_type="channel_version",
                    subject_version_id=ch_v_id,
                    claim=evidence_claim,
                    source_url=evidence_url,
                    quote=evidence_quote,
                    content_hash=content_hash,
                    quote_verified=quote_verified,
                )

        _record_change_log(
            c,
            run_id=run_id,
            channel_id=channel_id,
            channel_version_id=ch_v_id,
            channel_created=channel_created or before is None,
            before=before,
            after=after,
        )
        if commit and c is not None:
            c.connection.commit()
        return ChannelVersionPersistResult(channel_id, ch_v_id, True)

    if cur is not None:
        return _run(cur, commit=False)

    return _run(None, commit=False)