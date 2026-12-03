"""Extracción LLM de especificación API."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Mapping

from pydantic import ValidationError

from app.discovery.llm_client import LLMClient, LLMUsage
from app.integration.api_spec import ApiSpecDraft

logger = logging.getLogger(__name__)

API_SPEC_PROMPT_VERSION = "2026-11-19-v2"

_SYSTEM = (
    f"[prompt_version={API_SPEC_PROMPT_VERSION}]\n"
    "Sos un analista de integraciones API. Respondé solo JSON con la forma:\n"
    "{\n"
    '  "base_url": {value, quote, source_url},\n'
    '  "authentication": {value, quote, source_url},\n'
    '  "endpoints": [{\n'
    "    method, path, quote, source_url,\n"
    '    "parametros": [{nombre, ubicacion, obligatorio, tipo, descripcion, quote, source_url}],\n'
    '    "campos_respuesta": [{nombre, tipo, descripcion, quote, source_url}]\n'
    "  }],\n"
    '  "pagination": {"assertions": [{value, quote, source_url}, ...]},\n'
    '  "rate_limits": {value, quote, source_url},\n'
    '  "error_handling": {"assertions": [{value, quote, source_url}, ...]},\n'
    '  "idempotency": {value, quote, source_url}\n'
    "}\n"
    "Cada afirmación lleva su cita literal y source_url. "
    "En pagination y error_handling, una cita por afirmación (no combines varias en una). "
    "parametros: ubicacion = path, query o header. Sin evidencia, omití o dejá value vacío. "
    "No inventes rutas ni campos."
)


def _parse_draft(raw_text: str) -> ApiSpecDraft:
    text = raw_text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = [line for line in lines if not line.strip().startswith("```")]
        text = "\n".join(lines)
    payload = json.loads(text)
    if not isinstance(payload, dict):
        msg = "respuesta LLM no es un objeto"
        raise ValueError(msg)
    return ApiSpecDraft.model_validate(payload)


@dataclass(frozen=True)
class ApiSpecExtraction:
    draft: ApiSpecDraft
    usage: LLMUsage


def llm_extract_api_spec(
    client: LLMClient,
    *,
    source_urls: list[str],
    combined_text: str,
    max_output_tokens: int,
) -> tuple[ApiSpecExtraction, int]:
    blocks = []
    for url in source_urls:
        blocks.append(f"URL: {url}")
    user = "\n".join(blocks) + f"\n\nTEXTO:\n{combined_text}"
    raw, usage = client.complete(system=_SYSTEM, user=user, max_output_tokens=max_output_tokens)
    draft = _parse_draft(raw)
    return ApiSpecExtraction(draft=draft, usage=usage), usage.total


class OfflineApiSpecExtractor:
    """Respuestas fijas por URL para tests."""

    def __init__(self, url_to_json: Mapping[str, str]) -> None:
        self._map = dict(url_to_json)

    def extract(
        self,
        *,
        source_urls: list[str],
        combined_text: str,
    ) -> ApiSpecDraft:
        for url in source_urls:
            if url in self._map:
                return _parse_draft(self._map[url])
        key = source_urls[0] if source_urls else ""
        if key not in self._map:
            msg = f"sin fixture api spec para {key}"
            raise KeyError(msg)
        return _parse_draft(self._map[key])


def draft_from_fixture(text: str) -> ApiSpecDraft:
    try:
        return _parse_draft(text)
    except (json.JSONDecodeError, ValidationError) as exc:
        msg = f"fixture api spec inválida: {exc}"
        raise ValueError(msg) from exc