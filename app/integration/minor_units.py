"""Conversión de montos en unidad mínima a Decimal."""

from __future__ import annotations

from decimal import Decimal

_ZERO_DECIMAL_CURRENCIES = frozenset({"CLP"})
_TWO_DECIMAL_CURRENCIES = frozenset({"MXN", "USD", "UYU"})


def minor_unit_to_decimal(amount: int, currency: str) -> Decimal:
    code = currency.strip().upper()
    value = Decimal(int(amount))
    if code in _ZERO_DECIMAL_CURRENCIES:
        return value
    if code in _TWO_DECIMAL_CURRENCIES:
        return value / Decimal(100)
    return value / Decimal(100)