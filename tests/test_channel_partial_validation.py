from __future__ import annotations

import json

from app.discovery.channel_parsing import parse_channel_item
from app.discovery.claim_parsing import parse_single_claim
from app.discovery.validator import validate_counterparty_claim

PAGE = "Banco Demo ofrece API REST para integradores."
PAGE_BAD_QUOTE = "Banco Demo ofrece servicios."


def test_channel_status_ofrecido_becomes_active() -> None:
    channel, rejected = parse_channel_item(
        {
            "type": "api",
            "status": "ofrecido",
            "quote": "API REST",
        }
    )
    assert rejected is None
    assert channel is not None
    assert channel.status == "active"


def test_invalid_channel_type_dropped_claim_kept() -> None:
    raw = {
        "name": "Banco Demo",
        "country": "uy",
        "kind": "financial",
        "subtype": "bank",
        "name_quote": "Banco Demo",
        "channels": [
            {"type": "telegram-bot", "status": "active", "quote": "telegram"},
            {"type": "api", "status": "available", "quote": "API REST"},
        ],
    }
    claim, rejected, channel_rejects = parse_single_claim(raw, source_url="https://x")
    assert rejected is None
    assert claim is not None
    assert len(claim.channels) == 1
    assert claim.channels[0].type == "api"
    assert claim.channels[0].status == "active"
    assert len(channel_rejects) == 1
    assert "no reconocido" in channel_rejects[0].reason


def test_invented_channel_quote_dropped_on_validate() -> None:
    raw = {
        "name": "Banco Demo",
        "country": "uy",
        "kind": "financial",
        "subtype": "bank",
        "name_quote": "Banco Demo",
        "channels": [
            {"type": "api", "status": "active", "quote": "cita inventada"},
        ],
    }
    claim, _, _ = parse_single_claim(raw)
    assert claim is not None
    validated = validate_counterparty_claim(claim, PAGE)
    assert validated.name_quote_verified
    assert not any(ch.quote_verified for ch in validated.channels)
    inserted = [ch for ch in validated.channels if ch.quote_verified]
    assert inserted == []


def test_host_to_host_produces_sftp_with_note() -> None:
    quote = "La entidad ofrece conectividad host to host para archivos."
    channel, rejected = parse_channel_item(
        {
            "type": "unknown-channel",
            "status": "unknown",
            "quote": quote,
        }
    )
    assert rejected is None
    assert channel is not None
    assert channel.type == "sftp"
    assert channel.status == "active"
    assert channel.notes == "host to host; protocolo no especificado"

    from app.discovery.claim_parsing import parse_single_claim

    claim, _, _ = parse_single_claim(
        {
            "name": "Banco Host",
            "country": "uy",
            "kind": "financial",
            "subtype": "bank",
            "name_quote": "Banco Host",
            "channels": [
                {
                    "type": "equivalente",
                    "status": "unknown",
                    "quote": quote,
                }
            ],
        }
    )
    assert claim is not None
    assert claim.channels[0].type == "sftp"
    assert claim.channels[0].notes == "host to host; protocolo no especificado"


def test_claim_without_name_quote_rejected_entirely() -> None:
    raw = {
        "name": "Fantasma",
        "country": "uy",
        "kind": "financial",
        "subtype": "bank",
        "name_quote": "cita que no está",
        "channels": [],
    }
    claim, rejected, _ = parse_single_claim(raw)
    assert claim is not None
    validated = validate_counterparty_claim(claim, PAGE)
    assert not validated.name_quote_verified
    assert rejected is None

    bad = parse_single_claim(json.loads('{"name": "", "country": "uy", "kind": "financial", "subtype": "bank"}'))
    assert bad[0] is None
    assert bad[1] is not None