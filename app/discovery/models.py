"""Modelos Pydantic para extracción estructurada."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

ChannelType = Literal["api", "email", "sftp", "db"]
ChannelStatus = Literal["active", "discontinued", "unknown"]
ChannelProposito = Literal["extractos", "pagos", "desconocido"]
CounterpartyKind = Literal["financial", "management_system"]
Subtype = Literal[
    "bank",
    "card_processor",
    "wallet",
    "fintech",
    "erp",
    "accounting",
    "invoicing",
    "pos",
    "other",
]


class ChannelClaim(BaseModel):
    type: ChannelType
    status: ChannelStatus = "unknown"
    quote: str = Field(min_length=1, description="Cita literal de la página")
    notes: str | None = None
    proposito: ChannelProposito = "desconocido"


class CounterpartyClaim(BaseModel):
    name: str = Field(min_length=1)
    country: str = Field(min_length=2, max_length=2)
    kind: CounterpartyKind
    subtype: Subtype
    name_quote: str = Field(min_length=1, description="Cita que menciona el nombre")
    website: str | None = None
    tax_id: str | None = None
    notes: str | None = None
    channels: list[ChannelClaim] = Field(default_factory=list)


class ExtractionParseStats(BaseModel):
    claims_received: int = 0
    claims_valid: int = 0
    claims_discarded: int = 0
    channels_discarded: int = 0
    channels_quote_rejected: int = 0
    channel_quote_reject_reasons: list[str] = Field(default_factory=list)

    def merge(self, other: ExtractionParseStats) -> ExtractionParseStats:
        return ExtractionParseStats(
            claims_received=self.claims_received + other.claims_received,
            claims_valid=self.claims_valid + other.claims_valid,
            claims_discarded=self.claims_discarded + other.claims_discarded,
            channels_discarded=self.channels_discarded + other.channels_discarded,
            channels_quote_rejected=self.channels_quote_rejected + other.channels_quote_rejected,
            channel_quote_reject_reasons=[
                *self.channel_quote_reject_reasons,
                *other.channel_quote_reject_reasons,
            ],
        )


class ExtractionResult(BaseModel):
    source_url: str
    counterparties: list[CounterpartyClaim] = Field(default_factory=list)
    parse_stats: ExtractionParseStats = Field(default_factory=ExtractionParseStats)


class ValidatedChannel(BaseModel):
    claim: ChannelClaim
    quote_verified: bool
    reject_reason: str | None = None


class ValidatedCounterparty(BaseModel):
    claim: CounterpartyClaim
    name_quote_verified: bool
    channels: list[ValidatedChannel]
    reject_reason: str | None = None


SourceKind = Literal["registry", "evidence"]


class SourceEntry(BaseModel):
    id: str = Field(min_length=1)
    country: Literal["UY", "MX"]
    kind: SourceKind
    url: str
    follow_links: bool = False
    link_include: list[str] = Field(
        default_factory=list,
        description="Palabras o patrones (re:...) que debe contener la URL o el texto del enlace",
    )
    link_exclude: list[str] = Field(
        default_factory=list,
        description="Patrones que descartan el enlace si aparecen en URL o texto",
    )
    secondary: bool = False
    priority: int = Field(default=1, ge=1, le=2)
    expect_markers: list[str] = Field(default_factory=list)
    notes: str = ""
    counterparty: str | None = Field(
        default=None,
        description="Nombre de contraparte ya descubierta (requiere channel_type)",
    )
    channel_type: ChannelType | None = Field(
        default=None,
        description="Canal a registrar desde la especificación API",
    )
    robots_override: bool = False
    override_reason: str | None = None

    @field_validator("url")
    @classmethod
    def _https_sin_linkedin(cls, value: str) -> str:
        if not value.startswith("https://"):
            msg = "La URL debe usar esquema https"
            raise ValueError(msg)
        host = value.lower()
        if "linkedin.com" in host:
            msg = "linkedin.com no está permitido"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _secondary_solo_evidence(self) -> SourceEntry:
        if self.secondary and self.kind != "evidence":
            msg = "secondary solo puede usarse en fuentes kind=evidence"
            raise ValueError(msg)
        if self.robots_override and not (self.override_reason and self.override_reason.strip()):
            msg = "override_reason es obligatorio cuando robots_override es true"
            raise ValueError(msg)
        if (self.counterparty is None) ^ (self.channel_type is None):
            msg = "counterparty y channel_type deben declararse juntos en sources.yaml"
            raise ValueError(msg)
        return self