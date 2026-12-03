"""Modelo de las 16 columnas del POST /api/transacciones (formato destino)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field, model_validator


class TransactionIn(BaseModel):
    fecha: date
    concepto: str = Field(min_length=1)
    referencia: str | None = None
    cuenta: str | None = None
    tipo_transaccion: str | None = None
    debe: Decimal | None = None
    haber: Decimal | None = None
    moneda: str = Field(min_length=3, max_length=3)
    fecha_valor: date | None = None
    contraparte: str | None = None
    numero_documento: str | None = None
    saldo: Decimal | None = None
    id_externo: str = Field(min_length=1)
    descripcion_original: str | None = None
    origen: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _debe_haber_exclusivos(self) -> TransactionIn:
        tiene_debe = self.debe is not None
        tiene_haber = self.haber is not None
        if tiene_debe and tiene_haber:
            msg = "debe y haber no pueden tener valor a la vez"
            raise ValueError(msg)
        if not tiene_debe and not tiene_haber:
            msg = "debe o haber debe estar presente"
            raise ValueError(msg)
        return self