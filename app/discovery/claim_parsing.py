"""Parseo tolerante de claims extraídos por el LLM."""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from app.discovery.channel_parsing import RejectedChannel, parse_channel_list
from app.discovery.models import CounterpartyClaim, ExtractionParseStats
from app.discovery.spei_registry import apply_spei_category_fields

logger = logging.getLogger(__name__)

ALLOWED_SUBTYPES = frozenset(
    {
        "bank",
        "card_processor",
        "wallet",
        "fintech",
        "erp",
        "accounting",
        "invoicing",
        "pos",
        "other",
    }
)

VALUE_TRUNCATE = 200
RAW_LOG_TRUNCATE = 2000


@dataclass(frozen=True)
class RejectedClaim:
    reason: str
    raw_value: str


@dataclass(frozen=True)
class FragmentParseResult:
    claims: list[CounterpartyClaim]
    retry_by_split: bool
    reason: str | None
    stats: ExtractionParseStats


def _truncate(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    return value[: limit - 1] + "…"


def normalize_subtype_fields(data: dict[str, Any]) -> dict[str, Any]:
    out = dict(data)
    subtype = out.get("subtype", "other")
    if not isinstance(subtype, str) or subtype not in ALLOWED_SUBTYPES:
        original = str(subtype)
        note = f"subtype_original: {original}"
        prev = out.get("notes")
        if prev and str(prev).strip():
            out["notes"] = f"{prev}; {note}"
        else:
            out["notes"] = note
        out["subtype"] = "other"
    return out


def parse_single_claim(
    raw: Any,
    *,
    source_url: str = "",
) -> tuple[CounterpartyClaim | None, RejectedClaim | None, list[RejectedChannel]]:
    if not isinstance(raw, dict):
        snippet = _truncate(json.dumps(raw, ensure_ascii=False), VALUE_TRUNCATE)
        return None, RejectedClaim("claim no es un objeto JSON", snippet), []
    payload = dict(raw)
    channel_raw = payload.pop("channels", []) or []
    channels, channel_rejects = parse_channel_list(channel_raw)
    for rejection in channel_rejects:
        logger.warning(
            "canal descartado en parseo",
            extra={
                "url": source_url,
                "motivo": rejection.reason,
                "valor_recibido": rejection.raw_value,
            },
        )
    try:
        normalized = apply_spei_category_fields(payload)
        normalized = normalize_subtype_fields(normalized)
        normalized["channels"] = [ch.model_dump() for ch in channels]
        claim = CounterpartyClaim.model_validate(normalized)
        return claim, None, channel_rejects
    except ValidationError as exc:
        snippet = _truncate(json.dumps(raw, ensure_ascii=False), VALUE_TRUNCATE)
        return None, RejectedClaim(str(exc.errors()[0]["msg"]), snippet), channel_rejects


def _strip_llm_fences(raw_text: str) -> str:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text, count=1).strip()
        text = text.removesuffix("```").strip()
    return text


def _items_from_payload(payload: object, *, source_url: str, text: str) -> list | None:
    if isinstance(payload, dict) and "counterparties" in payload:
        items = payload["counterparties"]
    elif isinstance(payload, list):
        items = payload
    else:
        logger.error(
            "respuesta LLM sin counterparties",
            extra={
                "url": source_url,
                "raw_truncated": _truncate(text, RAW_LOG_TRUNCATE),
            },
        )
        return None
    if not isinstance(items, list):
        logger.error(
            "counterparties no es una lista",
            extra={"url": source_url, "raw_truncated": _truncate(text, RAW_LOG_TRUNCATE)},
        )
        return None
    return items


def _parse_counterparty_items(
    items: list,
    *,
    source_url: str,
    text: str,
) -> tuple[list[CounterpartyClaim], ExtractionParseStats]:
    accepted: list[CounterpartyClaim] = []
    channels_discarded = 0
    claims_discarded = 0
    for item in items:
        claim, rejected, channel_rejects = parse_single_claim(item, source_url=source_url)
        channels_discarded += len(channel_rejects)
        if claim is not None:
            accepted.append(claim)
            if channel_rejects:
                logger.info(
                    "claim conservado con canales descartados",
                    extra={
                        "url": source_url,
                        "contraparte": claim.name,
                        "canales_descartados": len(channel_rejects),
                    },
                )
            continue
        claims_discarded += 1
        assert rejected is not None
        logger.warning(
            "claim descartado",
            extra={
                "url": source_url,
                "motivo": rejected.reason,
                "valor_recibido": rejected.raw_value,
            },
        )
    stats = ExtractionParseStats(
        claims_received=len(items),
        claims_valid=len(accepted),
        claims_discarded=claims_discarded,
        channels_discarded=channels_discarded,
    )
    logger.info(
        "fragmento extracción resumen",
        extra={
            "url": source_url,
            "claims_recibidos": stats.claims_received,
            "claims_validos": stats.claims_valid,
            "claims_descartados": stats.claims_discarded,
            "canales_descartados": stats.channels_discarded,
        },
    )
    if items and not accepted:
        logger.error(
            "ningún claim válido en fragmento",
            extra={"url": source_url, "raw_truncated": _truncate(text, RAW_LOG_TRUNCATE)},
        )
    return accepted, stats


def parse_llm_fragment(
    raw_text: str,
    *,
    source_url: str,
    output_tokens: int | None,
    max_output_tokens: int,
) -> FragmentParseResult:
    text = _strip_llm_fences(raw_text)
    output_truncated = (
        output_tokens is not None and max_output_tokens > 0 and output_tokens >= max_output_tokens - 1
    )
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        reason = f"json_invalid: {exc}"
        logger.error(
            "respuesta LLM no es JSON; se puede dividir el fragmento",
            extra={
                "url": source_url,
                "motivo": reason,
                "salida_truncada": output_truncated,
                "raw_truncated": _truncate(text, RAW_LOG_TRUNCATE),
            },
        )
        return FragmentParseResult([], True, reason, ExtractionParseStats())

    if output_truncated:
        logger.warning(
            "respuesta LLM alcanzó el tope de tokens de salida",
            extra={
                "url": source_url,
                "tokens_salida": output_tokens,
                "tope_salida": max_output_tokens,
            },
        )

    items = _items_from_payload(payload, source_url=source_url, text=text)
    if items is None:
        return FragmentParseResult([], True, "sin_lista_counterparties", ExtractionParseStats())

    claims, stats = _parse_counterparty_items(items, source_url=source_url, text=text)
    if output_truncated:
        if not claims:
            return FragmentParseResult([], True, "output_truncated_sin_claims", stats)
        logger.warning(
            "salida truncada pero con claims parciales; no se divide el fragmento",
            extra={"url": source_url, "claims": len(claims)},
        )
    return FragmentParseResult(claims, False, None, stats)


def parse_claims_from_llm(
    raw_text: str,
    *,
    source_url: str,
) -> list[CounterpartyClaim]:
    """Compatibilidad: parsea sin lógica de reintento por troceo."""
    result = parse_llm_fragment(
        raw_text,
        source_url=source_url,
        output_tokens=None,
        max_output_tokens=0,
    )
    return result.claims