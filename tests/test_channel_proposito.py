from __future__ import annotations

from app.discovery.channel_parsing import (
    HOST_TO_HOST_NOTE,
    infer_channel_proposito,
    parse_channel_item,
)


def test_infer_proposito_pagos() -> None:
    assert infer_channel_proposito("API de pagos y cobranzas", None) == "pagos"


def test_infer_proposito_extractos() -> None:
    assert infer_channel_proposito("envío de extractos y movimientos", None) == "extractos"


def test_infer_proposito_ambiguous() -> None:
    text = "pagos y estados de cuenta"
    assert infer_channel_proposito(text, None) == "desconocido"


def test_host_to_host_without_detail_is_desconocido() -> None:
    channel, rejected = parse_channel_item(
        {
            "type": "unknown",
            "quote": "Conectividad host to host disponible",
            "status": "active",
        }
    )
    assert rejected is None
    assert channel is not None
    assert channel.type == "sftp"
    assert HOST_TO_HOST_NOTE in (channel.notes or "")
    assert channel.proposito == "desconocido"