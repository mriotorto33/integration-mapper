"""Mapeo de filtros `tipo` (inglés/español) → subtype en base."""

from __future__ import annotations

SUBTYPE_ALIASES: dict[str, str] = {
    "bank": "bank",
    "banco": "bank",
    "fintech": "fintech",
    "wallet": "wallet",
    "billetera": "wallet",
    "card_processor": "card_processor",
    "tarjeta": "card_processor",
    "procesador": "card_processor",
    "erp": "erp",
    "accounting": "accounting",
    "contabilidad": "accounting",
    "invoicing": "invoicing",
    "facturacion": "invoicing",
    "facturación": "invoicing",
    "pos": "pos",
    "other": "other",
    "otro": "other",
}


def parse_tipo_filter(tipo: str | None) -> str | None:
    if tipo is None or not str(tipo).strip():
        return None
    key = str(tipo).strip().lower().replace(" ", "_")
    if key == "erp":
        return "erp"
    mapped = SUBTYPE_ALIASES.get(key)
    if mapped is None:
        msg = (
            f"tipo {tipo!r} no reconocido. Usá: bank/banco, fintech, wallet/billetera, "
            "card_processor/tarjeta, erp, accounting/contabilidad, invoicing/facturación, pos, other."
        )
        raise ValueError(msg)
    return mapped