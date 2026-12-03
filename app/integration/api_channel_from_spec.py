"""Registro de canal API a partir de una especificación validada."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any

from psycopg.types.json import Jsonb

from app.db import connection
from app.discovery.models import SourceEntry
from app.discovery.channel_persist import persist_channel_version_change
from app.discovery.repository import CounterpartyNotFoundError, resolve_existing_counterparty_id
from app.integration.api_spec import ApiSpec
from app.integration.api_spec_repository import api_spec_content_hash


CHANNEL_FROM_SPEC_NOTES = "registrado a partir de la especificación API"


@dataclass(frozen=True)
class PersistApiSpecResult:
    spec_inserted: bool
    spec_id: int | None
    spec_version: int | None
    channel_created: bool
    channel_id: int | None


class ApiChannelFromSpecError(Exception):
    """Error al vincular la especificación con una contraparte/canal."""


def _endpoint_evidence(spec: ApiSpec, source_url: str) -> tuple[str, str]:
    if not spec.endpoints:
        msg = "la especificación no tiene endpoints para evidenciar el canal"
        raise ApiChannelFromSpecError(msg)
    ep = spec.endpoints[0]
    quote = (ep.quote or f"{ep.method} {ep.path}").strip()
    url = (ep.source_url or source_url).strip()
    if not quote:
        msg = "falta cita del endpoint en la especificación"
        raise ApiChannelFromSpecError(msg)
    return quote, url


def _evidence_hash(quote: str, source_url: str) -> str:
    payload = f"{source_url}\n{quote}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _insert_spec_version(
    cur: Any,
    *,
    source_id: str,
    source_url: str,
    spec: ApiSpec,
    content_hash: str,
) -> tuple[bool, int, int]:
    cur.execute(
        """
        SELECT 1 FROM integration_specs
        WHERE source_id = %s AND content_hash = %s
        """,
        (source_id, content_hash),
    )
    if cur.fetchone():
        cur.execute(
            """
            SELECT id, version FROM integration_specs
            WHERE source_id = %s
            ORDER BY version DESC, id DESC
            LIMIT 1
            """,
            (source_id,),
        )
        row = cur.fetchone()
        return False, int(row["id"]), int(row["version"])

    cur.execute(
        """
        SELECT COALESCE(MAX(version), 0) AS max_version
        FROM integration_specs WHERE source_id = %s
        """,
        (source_id,),
    )
    version = int(cur.fetchone()["max_version"]) + 1
    spec_json = spec.model_dump(mode="json")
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
    return True, new_id, version


def _ensure_api_channel(
    cur: Any,
    *,
    counterparty_id: int,
    channel_type: str,
    source: SourceEntry,
    spec: ApiSpec,
    source_url: str,
) -> tuple[bool, int | None]:
    cur.execute(
        """
        SELECT id FROM channels
        WHERE counterparty_id = %s AND type = %s
        """,
        (counterparty_id, channel_type),
    )
    row = cur.fetchone()
    if row:
        return False, int(row["id"])

    quote, evidence_url = _endpoint_evidence(spec, source_url)
    details = {"proposito": "extractos", "notes": CHANNEL_FROM_SPEC_NOTES}
    run_config = {
        "origin": "api_spec",
        "source_id": source.id,
        "counterparty": source.counterparty,
        "channel_type": channel_type,
    }
    cur.execute(
        """
        INSERT INTO survey_runs (status, finished_at, config)
        VALUES ('success', now(), %s)
        RETURNING id
        """,
        (Jsonb(run_config),),
    )
    run_id = int(cur.fetchone()["id"])

    cur.execute(
        """
        INSERT INTO channels (counterparty_id, type)
        VALUES (%s, %s)
        RETURNING id
        """,
        (counterparty_id, channel_type),
    )
    channel_id = int(cur.fetchone()["id"])

    claim = f"Canal {channel_type} API (especificación {source.id})"
    persist_channel_version_change(
        run_id=run_id,
        channel_id=channel_id,
        channel_type=channel_type,
        channel_created=True,
        status="active",
        details=details,
        evidence_claim=claim,
        evidence_url=evidence_url,
        evidence_quote=quote,
        content_hash=_evidence_hash(quote, evidence_url),
        quote_verified=True,
        cur=cur,
    )
    return True, channel_id


def persist_api_spec_and_channel(
    *,
    source: SourceEntry,
    source_id: str,
    source_url: str,
    spec: ApiSpec,
) -> PersistApiSpecResult:
    """Persiste spec y, si corresponde, canal api en una sola transacción."""
    if not source.counterparty or not source.channel_type:
        msg = "la fuente no declara counterparty/channel_type"
        raise ApiChannelFromSpecError(msg)

    counterparty_id = resolve_existing_counterparty_id(
        country=source.country,
        name=source.counterparty,
    )
    content_hash = api_spec_content_hash(spec)

    with connection() as conn:
        with conn.cursor() as cur:
            spec_inserted, spec_id, spec_version = _insert_spec_version(
                cur,
                source_id=source_id,
                source_url=source_url,
                spec=spec,
                content_hash=content_hash,
            )
            channel_created, channel_id = _ensure_api_channel(
                cur,
                counterparty_id=counterparty_id,
                channel_type=source.channel_type,
                source=source,
                spec=spec,
                source_url=source_url,
            )
            conn.commit()

    return PersistApiSpecResult(
        spec_inserted=spec_inserted,
        spec_id=spec_id,
        spec_version=spec_version,
        channel_created=channel_created,
        channel_id=channel_id,
    )


def format_persist_messages(result: PersistApiSpecResult, *, source_id: str) -> list[str]:
    lines: list[str] = []
    if result.spec_inserted:
        lines.append(
            f"Especificación guardada id={result.spec_id} source={source_id} version={result.spec_version}"
        )
    else:
        lines.append(f"Sin cambios: spec idéntica para {source_id}")
    if result.channel_created and result.channel_id is not None:
        lines.append(f"Canal API registrado channel_id={result.channel_id}")
    elif result.channel_id is not None:
        lines.append(f"Canal {result.channel_id} ya existía (idempotente)")
    return lines