"""Orquestación de una corrida de descubrimiento."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from app.discovery.extractor import (
    DeterministicExtractor,
    DryRunExtractor,
    Extractor,
    LLMExtractor,
)
from app.discovery.llm_client import build_llm_client
from app.discovery.fetcher import FetchRejected, FetchResult, PoliteFetcher
from app.discovery.follow_links import select_follow_links
from app.discovery.llm_cache import LLMResponseCache
from app.discovery.models import ExtractionParseStats, SourceEntry, ValidatedCounterparty
from app.discovery.repository import (
    create_survey_run,
    finish_survey_run,
    fingerprint_counterparty,
    get_or_create_channel,
    resolve_counterparty_id,
    insert_change_log,
    insert_channel_version,  # reexport: tests parchean runner.insert_channel_version
    insert_counterparty_version,
    insert_evidence,
    latest_channel_snapshot,
    latest_counterparty_snapshot,
    upsert_source,
)
from app.discovery.sources import load_sources
from app.discovery.survey_report import DryRunReport, SkippedSource
from app.discovery.validator import RunBudget, validate_counterparty_claim

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class FailedSource:
    source_id: str
    reason: str


@dataclass(frozen=True)
class SurveyRunResult:
    run_id: int
    status: str


def _source_notes(source: SourceEntry) -> str:
    tag = "secondary" if source.secondary else source.kind
    return f"[{source.id}] ({tag}) {source.notes}"


def _child_source_notes(parent_id: str) -> str:
    return f"[hija de {parent_id}]"


def _fetches_for_source(
    source: SourceEntry,
    fetcher: PoliteFetcher,
    budget: RunBudget,
    *,
    max_children: int,
    register_child_sources: bool = False,
) -> list[FetchResult]:
    if not budget.can_fetch_page():
        return []
    try:
        main = fetcher.fetch(
            source.url,
            source_id=source.id,
            robots_override=source.robots_override,
            override_reason=source.override_reason,
        )
    except FetchRejected as exc:
        logger.warning(
            "fetch omitido",
            extra={
                "source_id": source.id,
                "host": source.url.split("/")[2] if "://" in source.url else "",
                "url": source.url,
                "cause": exc.reason,
            },
        )
        return []
    budget.record_page()
    results: list[FetchResult] = [main]
    if source.follow_links:
        child_urls = select_follow_links(
            source,
            main.raw_body,
            source.url,
            max_children=max_children,
        )
        for link in child_urls:
            if not budget.can_fetch_page():
                logger.warning("Tope de páginas alcanzado al seguir enlaces")
                break
            if register_child_sources:
                upsert_source(
                    link,
                    source.kind,
                    source.country,
                    _child_source_notes(source.id),
                )
            try:
                child = fetcher.fetch(link, source_id=source.id)
            except FetchRejected as exc:
                logger.warning(
                    "enlace omitido",
                    extra={
                        "source_id": source.id,
                        "url": link,
                        "cause": exc.reason,
                    },
                )
                continue
            budget.record_page()
            results.append(child)
    return results


def _persist_validated(
    item: ValidatedCounterparty,
    *,
    run_id: int,
    source: SourceEntry,
    evidence_url: str,
    content_hash: str,
) -> int:
    claim = item.claim
    cp_id = resolve_counterparty_id(
        country=claim.country,
        kind=claim.kind,
        name=claim.name,
        run_id=run_id,
        source_url=evidence_url,
    )

    snapshot = {
        "name": claim.name,
        "subtype": claim.subtype,
        "tax_id": claim.tax_id,
        "website": claim.website,
    }
    prev = latest_counterparty_snapshot(cp_id)
    new_fp = fingerprint_counterparty(snapshot)
    old_fp = fingerprint_counterparty(prev) if prev else None

    versions_added = 0
    if new_fp != old_fp:
        cv_id = insert_counterparty_version(
            counterparty_id=cp_id,
            run_id=run_id,
            name=claim.name,
            subtype=claim.subtype,
            tax_id=claim.tax_id,
            website=claim.website,
        )
        insert_evidence(
            subject_type="counterparty_version",
            subject_version_id=cv_id,
            claim=f"Contraparte {claim.name}",
            source_url=evidence_url,
            quote=claim.name_quote,
            content_hash=content_hash,
            quote_verified=True,
        )
        insert_change_log(
            run_id=run_id,
            subject_type="counterparty",
            subject_id=cp_id,
            change_type="added" if prev is None else "modified",
            before=prev,
            after=snapshot,
        )
        versions_added += 1

    for vch in item.channels:
        if not vch.quote_verified:
            continue
        ch = vch.claim
        from app.discovery.channel_persist import persist_channel_version_change

        gc = get_or_create_channel(cp_id, ch.type)
        if isinstance(gc, tuple):
            channel_id, channel_created = gc
        else:
            channel_id = int(gc)
            channel_created = latest_channel_snapshot(channel_id) is None
        result = persist_channel_version_change(
            run_id=run_id,
            channel_id=channel_id,
            channel_type=ch.type,
            channel_created=channel_created,
            status=ch.status,
            details={"notes": ch.notes, "proposito": ch.proposito},
            evidence_claim=f"Canal {ch.type} para {claim.name}",
            evidence_url=evidence_url,
            evidence_quote=ch.quote,
            content_hash=content_hash,
            quote_verified=True,
        )
        if result.inserted:
            versions_added += 1

    return versions_added


@dataclass
class SurveyDeps:
    fetcher: PoliteFetcher
    extractor: Extractor
    budget: RunBudget
    dry_run: bool = False
    max_children: int = 5
    dry_run_report: DryRunReport | None = None


def build_extractor(
    *,
    offline: bool,
    dry_run: bool,
    provider: str,
    model: str,
    anthropic_key: str | None,
    openai_key: str | None,
    fixtures_dir,
    max_input_tokens_per_call: int,
    max_output_tokens: int,
    registry_max_items_per_fragment: int,
    llm_cache: LLMResponseCache | None = None,
) -> Extractor:
    if offline:
        return DeterministicExtractor(fixtures_dir)
    if dry_run:
        return DryRunExtractor()
    client = build_llm_client(
        provider,
        model=model,
        anthropic_api_key=anthropic_key,
        openai_api_key=openai_key,
        max_output_tokens=max_output_tokens,
    )
    return LLMExtractor(
        client,
        model=model,
        max_input_tokens_per_call=max_input_tokens_per_call,
        max_output_tokens=max_output_tokens,
        registry_max_items_per_fragment=registry_max_items_per_fragment,
        llm_cache=llm_cache,
    )


def _process_fetches_for_source(
    source: SourceEntry,
    *,
    deps: SurveyDeps,
    run_id: int,
) -> tuple[bool, str, int, ExtractionParseStats, int]:
    """Devuelve (stop_all, stop_reason, inserted_versions, parse_stats, claims_persisted)."""
    inserted = 0
    claims_persisted = 0
    parse_stats = ExtractionParseStats()
    stop = False
    stop_reason = ""
    for fetch in _fetches_for_source(
        source,
        deps.fetcher,
        deps.budget,
        max_children=deps.max_children,
        register_child_sources=not deps.dry_run,
    ):
        if deps.dry_run_report is not None:
            deps.dry_run_report.add_page(source.id, source.url, fetch.text)
        if fetch.truncated_unprocessable:
            logger.warning(
                "PDF truncado; no se envía al LLM",
                extra={"source_id": source.id, "url": fetch.url},
            )
            continue
        if not deps.dry_run and not deps.budget.can_spend_tokens(1):
            stop_reason = "tope de tokens de la corrida"
            logger.warning(
                "Tope de tokens alcanzado; se detiene la corrida",
                extra={"source_id": source.id},
            )
            return True, stop_reason, inserted, parse_stats, claims_persisted

        extraction, tokens = deps.extractor.extract(
            fetch.url,
            fetch.text,
            source_kind=source.kind,
        )

        if not deps.dry_run:
            if tokens and not deps.budget.try_spend_tokens(tokens):
                stop_reason = "tope de tokens superado tras extracción"
                logger.warning(stop_reason, extra={"source_id": source.id})
                return True, stop_reason, inserted, parse_stats, claims_persisted
            logger.info("tokens acumulados en corrida", extra=deps.budget.snapshot())

            parse_stats = parse_stats.merge(extraction.parse_stats)
            for claim in extraction.counterparties:
                validated = validate_counterparty_claim(
                    claim,
                    fetch.text,
                    from_pdf=fetch.is_pdf,
                )
                for vch in validated.channels:
                    if vch.quote_verified:
                        continue
                    parse_stats.channels_quote_rejected += 1
                    reason = vch.reject_reason or "cita de canal no verificada"
                    parse_stats.channel_quote_reject_reasons.append(f"{vch.claim.type}: {reason}")
                if not validated.name_quote_verified:
                    continue
                added = _persist_validated(
                    validated,
                    run_id=run_id,
                    source=source,
                    evidence_url=fetch.url,
                    content_hash=fetch.content_hash,
                )
                inserted += added
                if added:
                    claims_persisted += 1
    logger.info(
        "fuente extracción resumen",
        extra={
            "source_id": source.id,
            "claims_recibidos": parse_stats.claims_received,
            "claims_validos": parse_stats.claims_valid,
            "claims_descartados": parse_stats.claims_discarded,
            "canales_descartados": parse_stats.channels_discarded,
            "canales_cita_rechazada": parse_stats.channels_quote_rejected,
            "claims_persistidos": claims_persisted,
        },
    )
    return stop, stop_reason, inserted, parse_stats, claims_persisted


def run_survey(
    *,
    country: str,
    deps: SurveyDeps,
    sources_path=None,
    max_priority: int | None = None,
    source_ids: list[str] | None = None,
) -> SurveyRunResult:
    sources = load_sources(
        sources_path,
        country=country,
        max_priority=max_priority,
        source_ids=source_ids,
    )
    run_config: dict[str, object] = {
        "country": country,
        "sources": len(sources),
        "source_ids": source_ids,
        "dry_run": deps.dry_run,
        "max_children": deps.max_children,
    }
    run_id: int | None = None
    skipped: list[SkippedSource] = []
    failed: list[FailedSource] = []
    partial = False
    inserted_versions = 0
    status = "failed"
    finish_payload: dict[str, object] = {}
    extraction_by_source: dict[str, dict[str, int]] = {}
    sources_sin_datos_validos: list[str] = []

    try:
        run_id = create_survey_run(run_config)
        for index, source in enumerate(sources):
            if not deps.budget.can_fetch_page():
                reason = "tope de páginas de la corrida"
                logger.warning(
                    "Tope de páginas alcanzado; fuentes pendientes omitidas",
                    extra={"source_id": source.id, "pendientes": len(sources) - index},
                )
                for pending in sources[index:]:
                    skipped.append(SkippedSource(pending.id, reason))
                partial = True
                break
            try:
                if not deps.dry_run:
                    upsert_source(source.url, source.kind, source.country, _source_notes(source))
                stop, stop_reason, added, parse_stats, claims_persisted = _process_fetches_for_source(
                    source,
                    deps=deps,
                    run_id=run_id,
                )
                inserted_versions += added
                extraction_by_source[source.id] = parse_stats.model_dump()
                if parse_stats.claims_received > 0 and claims_persisted == 0:
                    sources_sin_datos_validos.append(source.id)
                    partial = True
            except Exception as exc:
                reason = f"extracción falló: {exc}"
                failed.append(FailedSource(source.id, reason))
                partial = True
                logger.exception(
                    "fuente falló; se continúa con la siguiente",
                    extra={"source_id": source.id, "cause": reason},
                )
                continue
            if stop:
                for pending in sources[index + 1 :]:
                    skipped.append(SkippedSource(pending.id, stop_reason))
                partial = True
                break

        if failed:
            partial = True
        if sources_sin_datos_validos:
            partial = True
        status = "completed_partial" if partial else "success"
    except Exception:
        status = "failed"
        raise
    finally:
        finish_payload = {
            **deps.budget.snapshot(),
            "skipped_sources": [skip.__dict__ for skip in skipped],
            "failed_sources": [item.__dict__ for item in failed],
            "inserted_versions": inserted_versions,
            "extraction_by_source": extraction_by_source,
            "sources_sin_datos_validos": sources_sin_datos_validos,
        }
        if run_id is not None:
            finish_survey_run(run_id, status, finish_payload)
        if deps.dry_run_report is not None:
            deps.dry_run_report.skipped = skipped
        for skip in skipped:
            logger.warning(
                "fuente no procesada",
                extra={"source_id": skip.source_id, "cause": skip.reason},
            )
        for fail in failed:
            logger.warning(
                "fuente fallida",
                extra={"source_id": fail.source_id, "cause": fail.reason},
            )

    return SurveyRunResult(run_id=run_id, status=status)