"""Modelo de especificación de canal API con evidencia por campo."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

DESCONOCIDO = "desconocido"

UbicacionParametro = str  # path | query | header


class EvidencedField(BaseModel):
    value: str
    quote: str | None = None
    source_url: str | None = None


class EvidencedAssertion(BaseModel):
    value: str
    quote: str | None = None
    source_url: str | None = None


class EvidencedAssertions(BaseModel):
    items: list[EvidencedAssertion] = Field(default_factory=list)


class EndpointParameter(BaseModel):
    nombre: str
    ubicacion: str
    obligatorio: str
    tipo: str
    descripcion: str
    quote: str | None = None
    source_url: str | None = None


class ResponseField(BaseModel):
    nombre: str
    tipo: str
    descripcion: str
    quote: str | None = None
    source_url: str | None = None


class ApiEndpoint(BaseModel):
    method: str = Field(min_length=1)
    path: str = Field(min_length=1)
    quote: str = Field(min_length=1)
    source_url: str = Field(min_length=1)
    parametros: list[EndpointParameter] = Field(default_factory=list)
    campos_respuesta: list[ResponseField] = Field(default_factory=list)


class ApiSpecDraft(BaseModel):
    """Salida cruda del LLM antes de validar citas."""

    base_url: dict[str, Any] | None = None
    authentication: dict[str, Any] | None = None
    endpoints: list[dict[str, Any]] = Field(default_factory=list)
    pagination: dict[str, Any] | list[dict[str, Any]] | None = None
    rate_limits: dict[str, Any] | None = None
    error_handling: dict[str, Any] | list[dict[str, Any]] | None = None
    idempotency: dict[str, Any] | None = None


class ApiSpec(BaseModel):
    source_ids: list[str] = Field(min_length=1)
    source_urls: list[str] = Field(default_factory=list)
    extracted_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    base_url: EvidencedField
    authentication: EvidencedField
    endpoints: list[ApiEndpoint] = Field(default_factory=list)
    pagination: EvidencedAssertions
    rate_limits: EvidencedField
    error_handling: EvidencedAssertions
    idempotency: EvidencedField