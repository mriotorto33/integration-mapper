"""Extracción estructurada vía LLM, modo offline o dry-run."""

from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path

from app.discovery.chunking import (
    DEFAULT_MAX_INPUT_TOKENS,
    MIN_SPLIT_CHARS,
    chunk_text,
    estimate_tokens,
    split_text_half,
)
from app.discovery.claim_parsing import parse_claims_from_llm, parse_llm_fragment  # noqa: F401
from app.discovery.llm_cache import LLMResponseCache, llm_cache_key
from app.discovery.llm_client import LLMClient
from app.discovery.models import CounterpartyClaim, ExtractionParseStats, ExtractionResult, SourceKind

logger = logging.getLogger(__name__)

EXTRACTION_PROMPT_VERSION = "2026-11-18-v4"

_SUBTYPE_LIST = (
    "bank, card_processor, wallet, fintech, erp, accounting, invoicing, pos, other"
)

_DEFAULT_MAX_ITEMS_PER_FRAGMENT = 60
_REGISTRY_MAX_ITEMS_PER_FRAGMENT = 150


def max_items_per_fragment(
    source_kind: SourceKind,
    *,
    registry_max: int = _REGISTRY_MAX_ITEMS_PER_FRAGMENT,
) -> int:
    if source_kind == "registry":
        return registry_max
    return _DEFAULT_MAX_ITEMS_PER_FRAGMENT


def _system_prompt(source_kind: SourceKind, *, max_items_per_fragment: int) -> str:
    registry_hint = ""
    if source_kind == "registry":
        registry_hint = (
            "Si el texto es un listado SPEI/Banxico, incluí registry_category con la categoría "
            "exacta de la tabla y name_quote literal de la fila. "
        )
    return (
        "Sos un analista que solo afirma lo que está en el texto. "
        "Respondé JSON con la forma {\"counterparties\": [ ... ]}.\n\n"
        "Qué es una contraparte: una entidad financiera (banco, procesador de tarjetas, "
        "billetera, fintech, agregador de pagos) o un sistema de gestión (ERP, contable, "
        "facturación, punto de venta) que el texto nombra como existente u operando en "
        "Uruguay o México, o que aparece listada como institución, participante, proveedor "
        "o banco soportado.\n"
        "Un nombre en lista, tabla o menú de instituciones cuenta como contraparte aunque "
        "no haya más detalle: name_quote debe ser la cita literal de ese nombre. "
        "No omitas una contraparte por no tener canales.\n"
        "País (uy/mx): usá una mención explícita; si no hay, inferilo de la sección o "
        "contexto de la página (ej. un registro del BCU es Uruguay). Si no podés "
        "determinarlo con confianza, no incluyas ese ítem.\n"
        "Canales (solo con evidencia explícita): cada canal tiene type "
        "(api, email, sftp, db), status (active, discontinued, unknown), "
        "proposito (extractos, pagos, desconocido) y quote literal. "
        "proposito=extractos si el texto habla de extractos, estados de cuenta o movimientos; "
        "proposito=pagos si habla de pagos o cobranzas; desconocido si no queda claro. "
        "Usá active si el texto afirma que el canal se ofrece o está disponible; "
        "discontinued solo si dice que se discontinuó; unknown si no queda claro. "
        "Si el texto ofrece conectividad «host to host», transmisión automática de archivos "
        "o equivalente sin nombrar protocolo, registrá type sftp, status active, "
        "quote literal y notes «host to host; protocolo no especificado». "
        "No afirmes un protocolo que el texto no nombre. "
        "Si un agregador lista un banco como soportado, el canal pertenece al agregador, "
        "no al banco: indicá eso en notes del banco y no registres ese canal en el banco.\n"
        f"Por fragmento devolvé como máximo {max_items_per_fragment} contrapartes. "
        "Si hay más que el tope, priorizá las que tengan país y cita clara.\n"
        "No registres como contraparte un sistema de pagos o infraestructura en sí "
        "(ej. el SPEI como red) ni al administrador que solo describe la página; "
        "solo entidades que participan, operan u ofrecen el servicio.\n"
        f"{registry_hint}"
        "Cada ítem: name, country, kind (financial|management_system), "
        f"subtype (uno de: {_SUBTYPE_LIST}), name_quote, "
        "website/tax_id si aparecen o null, notes opcional, channels (puede ser []). "
        "Sin evidencia de contrapartes, counterparties vacío. No inventes."
    )


class Extractor(ABC):
    @abstractmethod
    def extract(
        self,
        source_url: str,
        page_text: str,
        *,
        source_kind: SourceKind = "evidence",
    ) -> tuple[ExtractionResult, int]:
        """Devuelve extracción y tokens consumidos (0 en dry-run/offline sin costo)."""


class DryRunExtractor(Extractor):
    """No llama al LLM; útil para probar fetch + persistencia."""

    def extract(
        self,
        source_url: str,
        page_text: str,
        *,
        source_kind: SourceKind = "evidence",
    ) -> tuple[ExtractionResult, int]:
        est = estimate_tokens(page_text)
        logger.info(
            "dry-run: sin llamada LLM",
            extra={"url": source_url, "texto_tokens_estimados": est, "source_kind": source_kind},
        )
        return ExtractionResult(source_url=source_url, counterparties=[]), 0


class LLMExtractor(Extractor):
    def __init__(
        self,
        client: LLMClient,
        *,
        model: str,
        max_input_tokens_per_call: int = DEFAULT_MAX_INPUT_TOKENS,
        max_output_tokens: int = 16_000,
        registry_max_items_per_fragment: int = _REGISTRY_MAX_ITEMS_PER_FRAGMENT,
        llm_cache: LLMResponseCache | None = None,
    ) -> None:
        self.client = client
        self.model = model
        self.max_input_tokens_per_call = max_input_tokens_per_call
        self.max_output_tokens = max_output_tokens
        self.registry_max_items_per_fragment = registry_max_items_per_fragment
        self.llm_cache = llm_cache

    def _max_items(self, source_kind: SourceKind) -> int:
        return max_items_per_fragment(
            source_kind,
            registry_max=self.registry_max_items_per_fragment,
        )

    def _complete_fragment(
        self,
        *,
        source_url: str,
        chunk: str,
        source_kind: SourceKind,
        fragment_label: str,
    ) -> tuple[str, int, int]:
        system = _system_prompt(source_kind, max_items_per_fragment=self._max_items(source_kind))
        user = f"URL: {source_url} ({fragment_label})\n\nTEXTO:\n{chunk}"
        cache_key = llm_cache_key(
            model=self.model,
            prompt_version=EXTRACTION_PROMPT_VERSION,
            fragment_text=chunk,
        )
        cached = self.llm_cache.get(cache_key) if self.llm_cache else None
        if cached is not None:
            raw_text, usage = cached
        else:
            raw_text, usage = self.client.complete(
                system=system,
                user=user,
                max_output_tokens=self.max_output_tokens,
            )
            if self.llm_cache is not None:
                self.llm_cache.put(cache_key, raw_text, usage)
        return raw_text, usage.total, usage.output_tokens

    def _extract_chunk_recursive(
        self,
        *,
        source_url: str,
        chunk: str,
        source_kind: SourceKind,
        fragment_label: str,
        depth: int,
    ) -> tuple[list[CounterpartyClaim], int, ExtractionParseStats]:
        raw_text, token_total, output_tokens = self._complete_fragment(
            source_url=source_url,
            chunk=chunk,
            source_kind=source_kind,
            fragment_label=fragment_label,
        )
        tokens_estimated = estimate_tokens(chunk)
        logger.info(
            "llm extracción fragmento",
            extra={
                "url": source_url,
                "fragmento": fragment_label,
                "tokens_estimados_fragmento": tokens_estimated,
                "tokens_output_reales": output_tokens,
                "tokens_reales_total": token_total,
                "source_kind": source_kind,
            },
        )
        parsed = parse_llm_fragment(
            raw_text,
            source_url=source_url,
            output_tokens=output_tokens,
            max_output_tokens=self.max_output_tokens,
        )
        if not parsed.retry_by_split:
            return parsed.claims, token_total, parsed.stats

        if len(chunk) < MIN_SPLIT_CHARS or depth >= 6:
            logger.error(
                "fragmento no se pudo procesar; sin división adicional",
                extra={
                    "url": source_url,
                    "motivo": parsed.reason,
                    "chars": len(chunk),
                    "profundidad": depth,
                },
            )
            return [], token_total, parsed.stats

        left, right = split_text_half(chunk)
        logger.warning(
            "reintento por troceo del fragmento",
            extra={
                "url": source_url,
                "motivo": parsed.reason,
                "chars_izq": len(left),
                "chars_der": len(right),
            },
        )
        claims_l, tok_l, stats_l = self._extract_chunk_recursive(
            source_url=source_url,
            chunk=left,
            source_kind=source_kind,
            fragment_label=f"{fragment_label}a",
            depth=depth + 1,
        )
        claims_r, tok_r, stats_r = self._extract_chunk_recursive(
            source_url=source_url,
            chunk=right,
            source_kind=source_kind,
            fragment_label=f"{fragment_label}b",
            depth=depth + 1,
        )
        stats = stats_l.merge(stats_r)
        return claims_l + claims_r, token_total + tok_l + tok_r, stats

    def extract(
        self,
        source_url: str,
        page_text: str,
        *,
        source_kind: SourceKind = "evidence",
    ) -> tuple[ExtractionResult, int]:
        chunks = chunk_text(page_text, max_tokens=self.max_input_tokens_per_call)
        merged: dict[tuple[str, str], CounterpartyClaim] = {}
        total_tokens = 0
        parse_stats = ExtractionParseStats()

        for index, chunk in enumerate(chunks):
            claims, spent, chunk_stats = self._extract_chunk_recursive(
                source_url=source_url,
                chunk=chunk,
                source_kind=source_kind,
                fragment_label=f"fragmento {index + 1}/{len(chunks)}",
                depth=0,
            )
            total_tokens += spent
            parse_stats = parse_stats.merge(chunk_stats)
            for claim in claims:
                key = (claim.name.casefold(), claim.country.lower())
                if key not in merged:
                    merged[key] = claim
                    continue
                existing = merged[key]
                channel_by_type = {c.type: c for c in existing.channels}
                for ch in claim.channels:
                    if ch.type not in channel_by_type:
                        existing.channels.append(ch)

        return (
            ExtractionResult(
                source_url=source_url,
                counterparties=list(merged.values()),
                parse_stats=parse_stats,
            ),
            total_tokens,
        )


class DeterministicExtractor(Extractor):
    """Lee respuestas fijas desde tests/fixtures/extractions/{fixture_key}.json."""

    def __init__(self, fixtures_dir: Path) -> None:
        self.fixtures_dir = fixtures_dir
        self._url_map = self._load_url_map(fixtures_dir / "url_map.json")

    @staticmethod
    def _load_url_map(path: Path) -> dict[str, str]:
        if not path.is_file():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    def extract(
        self,
        source_url: str,
        page_text: str,
        *,
        source_kind: SourceKind = "evidence",
    ) -> tuple[ExtractionResult, int]:
        key = self._url_map.get(source_url)
        if not key:
            return ExtractionResult(source_url=source_url, counterparties=[]), 0
        fixture = self.fixtures_dir / f"{key}.json"
        if not fixture.is_file():
            return ExtractionResult(source_url=source_url, counterparties=[]), 0
        data = json.loads(fixture.read_text(encoding="utf-8"))
        if isinstance(data, list):
            payload = json.dumps({"counterparties": data}, ensure_ascii=False)
        else:
            payload = json.dumps(data, ensure_ascii=False)
        parsed = parse_llm_fragment(
            payload,
            source_url=source_url,
            output_tokens=None,
            max_output_tokens=0,
        )
        return (
            ExtractionResult(
                source_url=source_url,
                counterparties=parsed.claims,
                parse_stats=parsed.stats,
            ),
            10,
        )


def _parse_claims(raw_text: str) -> list[CounterpartyClaim]:
    """Compatibilidad con tests que importan _parse_claims."""
    return parse_claims_from_llm(raw_text, source_url="")