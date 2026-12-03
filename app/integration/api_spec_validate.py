"""Validación de citas sobre borradores de especificación API."""

from __future__ import annotations

import logging
from typing import Mapping

from app.discovery.validator import quote_present
from app.integration.api_spec import (
    DESCONOCIDO,
    ApiEndpoint,
    ApiSpec,
    ApiSpecDraft,
    EndpointParameter,
    EvidencedAssertion,
    EvidencedAssertions,
    EvidencedField,
    ResponseField,
)

logger = logging.getLogger(__name__)


def _page_text(pages: Mapping[str, str], source_url: str) -> str | None:
    if source_url in pages:
        return pages[source_url]
    for url, text in pages.items():
        if url.rstrip("/") == source_url.rstrip("/"):
            return text
    return None


def _text_or_unknown(value: object | None) -> str:
    if value is None:
        return DESCONOCIDO
    text = str(value).strip()
    return text if text else DESCONOCIDO


def _validate_field(
    raw: dict | None,
    *,
    pages: Mapping[str, str],
    default_url: str,
) -> EvidencedField:
    if not raw:
        return EvidencedField(value=DESCONOCIDO, quote=None, source_url=None)
    value = str(raw.get("value") or "").strip()
    quote = str(raw.get("quote") or "").strip()
    source_url = str(raw.get("source_url") or default_url).strip()
    page = _page_text(pages, source_url)
    if not value or not quote or page is None or not quote_present(quote, page):
        if quote and page is not None and not quote_present(quote, page):
            logger.info(
                "campo api spec descartado por cita",
                extra={"source_url": source_url, "quote": quote[:80]},
            )
        return EvidencedField(value=DESCONOCIDO, quote=None, source_url=None)
    return EvidencedField(value=value, quote=quote, source_url=source_url)


def _validate_assertions(
    raw: object | None,
    *,
    pages: Mapping[str, str],
    default_url: str,
) -> EvidencedAssertions:
    if raw is None:
        return EvidencedAssertions(items=[EvidencedAssertion(value=DESCONOCIDO)])
    assertions: list[object]
    if isinstance(raw, dict):
        assertions = list(raw.get("assertions") or [])
    elif isinstance(raw, list):
        assertions = raw
    else:
        return EvidencedAssertions(items=[EvidencedAssertion(value=DESCONOCIDO)])

    items: list[EvidencedAssertion] = []
    for entry in assertions:
        if not isinstance(entry, dict):
            continue
        field = _validate_field(entry, pages=pages, default_url=default_url)
        if field.value == DESCONOCIDO:
            continue
        items.append(
            EvidencedAssertion(value=field.value, quote=field.quote, source_url=field.source_url),
        )
    if not items:
        return EvidencedAssertions(items=[EvidencedAssertion(value=DESCONOCIDO)])
    return EvidencedAssertions(items=items)


def _validate_parameters(
    raw_list: object,
    *,
    pages: Mapping[str, str],
    default_url: str,
) -> list[EndpointParameter]:
    if not isinstance(raw_list, list):
        return []
    out: list[EndpointParameter] = []
    for raw in raw_list:
        if not isinstance(raw, dict):
            continue
        quote = str(raw.get("quote") or "").strip()
        source_url = str(raw.get("source_url") or default_url).strip()
        page = _page_text(pages, source_url)
        if not quote or page is None or not quote_present(quote, page):
            logger.info("parámetro descartado por cita", extra={"nombre": raw.get("nombre")})
            continue
        out.append(
            EndpointParameter(
                nombre=_text_or_unknown(raw.get("nombre")),
                ubicacion=_text_or_unknown(raw.get("ubicacion")),
                obligatorio=_text_or_unknown(raw.get("obligatorio")),
                tipo=_text_or_unknown(raw.get("tipo")),
                descripcion=_text_or_unknown(raw.get("descripcion")),
                quote=quote,
                source_url=source_url,
            )
        )
    return out


def _validate_response_fields(
    raw_list: object,
    *,
    pages: Mapping[str, str],
    default_url: str,
) -> list[ResponseField]:
    if not isinstance(raw_list, list):
        return []
    out: list[ResponseField] = []
    for raw in raw_list:
        if not isinstance(raw, dict):
            continue
        quote = str(raw.get("quote") or "").strip()
        source_url = str(raw.get("source_url") or default_url).strip()
        page = _page_text(pages, source_url)
        if not quote or page is None or not quote_present(quote, page):
            logger.info("campo respuesta descartado", extra={"nombre": raw.get("nombre")})
            continue
        out.append(
            ResponseField(
                nombre=_text_or_unknown(raw.get("nombre")),
                tipo=_text_or_unknown(raw.get("tipo")),
                descripcion=_text_or_unknown(raw.get("descripcion")),
                quote=quote,
                source_url=source_url,
            )
        )
    return out


def _validate_endpoints(
    raw_list: list[dict],
    *,
    pages: Mapping[str, str],
    default_url: str,
) -> list[ApiEndpoint]:
    accepted: list[ApiEndpoint] = []
    for idx, raw in enumerate(raw_list):
        if not isinstance(raw, dict):
            continue
        method = str(raw.get("method") or "").strip().upper()
        path = str(raw.get("path") or "").strip()
        quote = str(raw.get("quote") or "").strip()
        source_url = str(raw.get("source_url") or default_url).strip()
        page = _page_text(pages, source_url)
        if not method or not path or not quote or page is None or not quote_present(quote, page):
            logger.info(
                "endpoint api spec descartado",
                extra={"orden": idx, "path": path, "source_url": source_url},
            )
            continue
        accepted.append(
            ApiEndpoint(
                method=method,
                path=path,
                quote=quote,
                source_url=source_url,
                parametros=_validate_parameters(
                    raw.get("parametros"),
                    pages=pages,
                    default_url=default_url,
                ),
                campos_respuesta=_validate_response_fields(
                    raw.get("campos_respuesta"),
                    pages=pages,
                    default_url=default_url,
                ),
            ),
        )
    return accepted


def validate_api_spec_draft(
    draft: ApiSpecDraft,
    *,
    pages: Mapping[str, str],
    source_ids: list[str],
    source_urls: list[str],
) -> ApiSpec:
    default_url = source_urls[0] if source_urls else ""
    return ApiSpec(
        source_ids=source_ids,
        source_urls=list(source_urls),
        base_url=_validate_field(draft.base_url, pages=pages, default_url=default_url),
        authentication=_validate_field(draft.authentication, pages=pages, default_url=default_url),
        endpoints=_validate_endpoints(draft.endpoints, pages=pages, default_url=default_url),
        pagination=_validate_assertions(draft.pagination, pages=pages, default_url=default_url),
        rate_limits=_validate_field(draft.rate_limits, pages=pages, default_url=default_url),
        error_handling=_validate_assertions(draft.error_handling, pages=pages, default_url=default_url),
        idempotency=_validate_field(draft.idempotency, pages=pages, default_url=default_url),
    )