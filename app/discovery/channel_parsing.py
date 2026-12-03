"""Normalización y parseo parcial de canales."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from app.discovery.models import ChannelClaim, ChannelProposito

VALUE_TRUNCATE = 200
HOST_TO_HOST_NOTE = "host to host; protocolo no especificado"

_HOST_TO_HOST_MARKERS = (
    "host to host",
    "host-to-host",
    "host 2 host",
    "transmisión automática de archivos",
    "transmision automatica de archivos",
)


def _truncate(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    return value[: limit - 1] + "…"


def quote_implies_host_to_host(quote: str) -> bool:
    lowered = quote.lower()
    return any(marker in lowered for marker in _HOST_TO_HOST_MARKERS)

ALLOWED_CHANNEL_TYPES = frozenset({"api", "email", "sftp", "db"})
ALLOWED_CHANNEL_STATUS = frozenset({"active", "discontinued", "unknown"})

_TYPE_ALIASES: dict[str, str] = {
    "ftp": "sftp",
    "ftps": "sftp",
    "sftp": "sftp",
    "rest": "api",
    "web service": "api",
    "webservice": "api",
    "wwss": "api",
    "api": "api",
    "correo": "email",
    "mail": "email",
    "email": "email",
    "base de datos": "db",
    "database": "db",
    "sql": "db",
    "db": "db",
}

_STATUS_ACTIVE = frozenset(
    {
        "active",
        "ofrecido",
        "disponible",
        "available",
        "offered",
        "vigente",
        "activo",
    }
)

_STATUS_DISCONTINUED = frozenset({"discontinued", "descontinuado", "retirado"})

_PROPOSITO_PAGOS_MARKERS = (
    "pago",
    "pagos",
    "cobranza",
    "cobranzas",
    "cobro",
    "cobros",
)
_PROPOSITO_EXTRACTOS_MARKERS = (
    "extracto",
    "extractos",
    "estado de cuenta",
    "estados de cuenta",
    "movimiento",
    "movimientos",
)


@dataclass(frozen=True)
class RejectedChannel:
    reason: str
    raw_value: str


def resolve_channel_type(raw: object) -> tuple[str | None, str | None]:
    if not isinstance(raw, str) or not raw.strip():
        return None, "type de canal ausente o inválido"
    key = raw.strip().lower()
    mapped = _TYPE_ALIASES.get(key)
    if mapped is not None:
        return mapped, None
    return None, f"type de canal no reconocido: {raw}"


def infer_channel_proposito(quote: str, notes: str | None) -> ChannelProposito:
    text = f"{quote} {notes or ''}".lower()
    has_pagos = any(marker in text for marker in _PROPOSITO_PAGOS_MARKERS)
    has_extractos = any(marker in text for marker in _PROPOSITO_EXTRACTOS_MARKERS)
    if has_pagos and has_extractos:
        return "desconocido"
    if has_pagos:
        return "pagos"
    if has_extractos:
        return "extractos"
    return "desconocido"


def normalize_channel_proposito_fields(data: dict[str, Any]) -> dict[str, Any]:
    out = dict(data)
    quote = str(out.get("quote") or "")
    notes_val = out.get("notes")
    notes = str(notes_val) if notes_val is not None and str(notes_val).strip() else None
    out["proposito"] = infer_channel_proposito(quote, notes)
    return out


def normalize_channel_status_fields(data: dict[str, Any]) -> dict[str, Any]:
    out = dict(data)
    status = out.get("status", "unknown")
    if isinstance(status, str) and status in ALLOWED_CHANNEL_STATUS:
        return out
    original = str(status)
    key = original.lower().strip()
    if key in _STATUS_ACTIVE:
        out["status"] = "active"
        return out
    if key in _STATUS_DISCONTINUED:
        out["status"] = "discontinued"
        return out
    if key in ALLOWED_CHANNEL_STATUS:
        out["status"] = key
        return out
    note = f"status_original: {original}"
    prev = out.get("notes")
    if prev and str(prev).strip():
        out["notes"] = f"{prev}; {note}"
    else:
        out["notes"] = note
    out["status"] = "unknown"
    return out


def _apply_host_to_host_fields(payload: dict[str, Any]) -> dict[str, Any]:
    quote = str(payload.get("quote") or "")
    if not quote_implies_host_to_host(quote):
        return payload
    out = dict(payload)
    out["type"] = "sftp"
    out["status"] = "active"
    prev = out.get("notes")
    if prev and str(prev).strip():
        if HOST_TO_HOST_NOTE not in str(prev):
            out["notes"] = f"{prev}; {HOST_TO_HOST_NOTE}"
    else:
        out["notes"] = HOST_TO_HOST_NOTE
    return out


def parse_channel_item(raw: object) -> tuple[ChannelClaim | None, RejectedChannel | None]:
    if not isinstance(raw, dict):
        snippet = _truncate(json.dumps(raw, ensure_ascii=False), VALUE_TRUNCATE)
        return None, RejectedChannel("canal no es un objeto JSON", snippet)

    payload = _apply_host_to_host_fields(dict(raw))
    mapped_type, type_reason = resolve_channel_type(payload.get("type"))
    if mapped_type is None:
        assert type_reason is not None
        snippet = _truncate(json.dumps(payload, ensure_ascii=False), VALUE_TRUNCATE)
        return None, RejectedChannel(type_reason, snippet)

    payload["type"] = mapped_type
    payload = normalize_channel_status_fields(payload)
    payload = normalize_channel_proposito_fields(payload)

    try:
        return ChannelClaim.model_validate(payload), None
    except ValidationError as exc:
        snippet = _truncate(json.dumps(raw, ensure_ascii=False), VALUE_TRUNCATE)
        return None, RejectedChannel(str(exc.errors()[0]["msg"]), snippet)


def parse_channel_list(raw_channels: object) -> tuple[list[ChannelClaim], list[RejectedChannel]]:
    if not isinstance(raw_channels, list):
        return [], []
    accepted: list[ChannelClaim] = []
    rejected: list[RejectedChannel] = []
    for item in raw_channels:
        channel, failure = parse_channel_item(item)
        if channel is not None:
            accepted.append(channel)
            continue
        if failure is not None:
            rejected.append(failure)
    return accepted, rejected