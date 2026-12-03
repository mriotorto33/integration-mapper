"""Carga y extracción de especificación API por fuente (aislamiento de fallos)."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from app.discovery.fetcher import FetchRejected, PoliteFetcher
from app.discovery.llm_client import LLMClient
from app.discovery.models import SourceEntry
from app.discovery.repository import CounterpartyNotFoundError
from app.integration.api_channel_from_spec import (
    ApiChannelFromSpecError,
    format_persist_messages,
    persist_api_spec_and_channel,
)
from app.integration.api_spec_extract import OfflineApiSpecExtractor, llm_extract_api_spec
from app.integration.api_spec_repository import insert_api_spec
from app.integration.api_spec_validate import validate_api_spec_draft

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class FailedSource:
    source_id: str
    url: str
    reason: str


@dataclass(frozen=True)
class LoadedSource:
    source_id: str
    url: str
    text: str


def format_failed_summary(failed: list[FailedSource]) -> str:
    if not failed:
        return ""
    lines = ["Fuentes fallidas:"]
    for item in failed:
        lines.append(f"  - {item.source_id}: {item.reason}")
    return "\n".join(lines)


def load_offline_sources(
    sources: list[SourceEntry],
    fixtures_dir: Path,
) -> tuple[list[LoadedSource], list[FailedSource]]:
    loaded: list[LoadedSource] = []
    failed: list[FailedSource] = []
    for source in sources:
        path = fixtures_dir / f"{source.id}.txt"
        if not path.is_file():
            reason = "fixture ausente"
            failed.append(FailedSource(source.id, source.url, reason))
            logger.warning("fuente omitida", extra={"source_id": source.id, "motivo": reason})
            continue
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            reason = "sin texto"
            failed.append(FailedSource(source.id, source.url, reason))
            logger.warning("fuente omitida", extra={"source_id": source.id, "motivo": reason})
            continue
        loaded.append(LoadedSource(source_id=source.id, url=source.url, text=text))
    return loaded, failed


def fetch_online_sources(
    fetcher: PoliteFetcher,
    sources: list[SourceEntry],
) -> tuple[list[LoadedSource], list[FailedSource]]:
    loaded: list[LoadedSource] = []
    failed: list[FailedSource] = []
    for source in sources:
        try:
            result = fetcher.fetch(source.url, source_id=source.id)
        except FetchRejected as exc:
            failed.append(FailedSource(source.id, source.url, exc.reason))
            logger.warning(
                "fetch omitido",
                extra={"source_id": source.id, "url": source.url, "motivo": exc.reason},
            )
            continue
        except Exception as exc:
            reason = f"error de descarga: {exc}"
            failed.append(FailedSource(source.id, source.url, reason))
            logger.warning("fetch falló", extra={"source_id": source.id, "motivo": reason})
            continue
        if not result.text.strip():
            reason = "sin texto"
            failed.append(FailedSource(source.id, source.url, reason))
            logger.warning("fuente sin texto", extra={"source_id": source.id})
            continue
        loaded.append(LoadedSource(source_id=source.id, url=source.url, text=result.text))
    return loaded, failed


def _validate_spec(
    loaded: LoadedSource,
    *,
    draft,
    source_ids: list[str] | None = None,
) -> ApiSpec:
    return validate_api_spec_draft(
        draft,
        pages={loaded.url: loaded.text},
        source_ids=source_ids or [loaded.source_id],
        source_urls=[loaded.url],
    )


def _persist(
    loaded: LoadedSource,
    source: SourceEntry,
    spec,
    *,
    register_channel: bool,
) -> tuple[list[str] | None, str | None]:
    if register_channel and source.counterparty and source.channel_type:
        try:
            result = persist_api_spec_and_channel(
                source=source,
                source_id=loaded.source_id,
                source_url=loaded.url,
                spec=spec,
            )
        except CounterpartyNotFoundError as exc:
            return None, str(exc)
        except ApiChannelFromSpecError as exc:
            return None, str(exc)
        return format_persist_messages(result, source_id=loaded.source_id), None

    inserted = insert_api_spec(
        source_id=loaded.source_id,
        source_url=loaded.url,
        spec=spec,
    )
    if inserted is None:
        return [f"Sin cambios: spec idéntica para {loaded.source_id}"], None
    row_id, version = inserted
    return [f"Especificación guardada id={row_id} source={loaded.source_id} version={version}"], None


def extract_and_persist_one_offline(
    loaded: LoadedSource,
    *,
    source: SourceEntry,
    fixtures_dir: Path,
    register_channel: bool = False,
) -> tuple[list[str] | None, str | None]:
    json_path = fixtures_dir / f"{loaded.source_id}.json"
    if not json_path.is_file():
        return None, "sin fixture de extracción"
    url_map = {loaded.url: json_path.read_text(encoding="utf-8")}
    try:
        draft = OfflineApiSpecExtractor(url_map).extract(
            source_urls=[loaded.url],
            combined_text=loaded.text,
        )
    except (KeyError, ValueError) as exc:
        return None, str(exc)
    spec = _validate_spec(loaded, draft=draft)
    if not register_channel:
        return (
            [f"Especificación validada para {loaded.source_id} (DISCOVERY_OFFLINE, sin PostgreSQL)"],
            None,
        )
    return _persist(loaded, source, spec, register_channel=register_channel)


def extract_and_persist_one_online(
    loaded: LoadedSource,
    *,
    source: SourceEntry,
    client: LLMClient,
    max_output_tokens: int,
    register_channel: bool = True,
) -> tuple[list[str] | None, str | None, int]:
    try:
        extraction, tokens = llm_extract_api_spec(
            client,
            source_urls=[loaded.url],
            combined_text=loaded.text,
            max_output_tokens=max_output_tokens,
        )
    except Exception as exc:
        return None, f"extracción falló: {exc}", 0
    spec = _validate_spec(loaded, draft=extraction.draft)
    messages, err = _persist(loaded, source, spec, register_channel=register_channel)
    return messages, err, tokens