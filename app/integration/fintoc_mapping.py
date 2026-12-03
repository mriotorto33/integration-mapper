"""Mapeo movimiento Fintoc → formato normalización IntegrationMapper."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from app.integration.target_schema import TransactionIn
from app.integration.minor_units import minor_unit_to_decimal
from app.integration.normalize import importe_a_debe_haber, normalize_movimiento, parse_fecha, stable_id_externo


class FintocBadRequestError(Exception):
    """HTTP 400."""


class FintocAuthError(Exception):
    """HTTP 401."""


class FintocPaymentRequiredError(Exception):
    """HTTP 402."""


class FintocForbiddenError(Exception):
    """HTTP 403."""


class FintocNotFoundError(Exception):
    """HTTP 404."""


def movement_to_raw_row(movement: dict[str, Any], *, cuenta: str) -> dict[str, Any]:
    amount_int = int(movement.get("amount") or 0)
    currency = str(movement.get("currency") or "MXN")
    amount = minor_unit_to_decimal(amount_int, currency)
    fecha_src = movement.get("transaction_date") or movement.get("post_date")
    metadata = {
        key: movement.get(key)
        for key in ("status", "pending", "transfer_id", "comment")
        if movement.get(key) is not None
    }
    return {
        "concepto": str(movement.get("description") or "movimiento"),
        "descripcion": str(movement.get("description") or "movimiento"),
        "referencia": movement.get("reference_id"),
        "numero_documento": movement.get("document_number"),
        "tipo_transaccion": movement.get("type"),
        "fecha": fecha_src,
        "fecha_valor": movement.get("post_date"),
        "importe": amount,
        "moneda": currency,
        "id_externo": str(movement.get("id") or ""),
        "metadata": metadata,
    }


def movement_to_transaction(movement: dict[str, Any], *, cuenta: str) -> TransactionIn:
    raw = movement_to_raw_row(movement, cuenta=cuenta)
    ext_id = raw.get("id_externo") or ""
    if not ext_id:
        fecha = parse_fecha(str(raw.get("fecha") or date.today().isoformat()))
        amount = Decimal(str(raw.get("importe") or "0"))
        debe, haber = importe_a_debe_haber(amount, convencion_signo="normal")
        ext_id = stable_id_externo(
            fecha=fecha,
            cuenta=cuenta,
            concepto=str(raw["concepto"]),
            referencia=str(raw.get("referencia") or ""),
            debe=debe,
            haber=haber,
            moneda=str(raw["moneda"]),
        )
        raw["id_externo"] = ext_id
    return normalize_movimiento(raw, cuenta=cuenta, origen="fintoc|api")