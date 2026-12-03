"""Validación de citas y límites de corrida."""

from __future__ import annotations

import logging

from app.discovery.models import (
    ChannelClaim,
    CounterpartyClaim,
    ValidatedChannel,
    ValidatedCounterparty,
)
from app.discovery.text import normalize_for_quote_match, normalize_for_quote_match_pdf

logger = logging.getLogger(__name__)


def quote_present(quote: str, page_text: str, *, from_pdf: bool = False) -> bool:
    if from_pdf:
        page_norm = normalize_for_quote_match_pdf(page_text)
        quote_norm = normalize_for_quote_match_pdf(quote)
        return quote_norm in page_norm
    return normalize_for_quote_match(quote) in normalize_for_quote_match(page_text)


def validate_counterparty_claim(
    claim: CounterpartyClaim,
    page_text: str,
    *,
    from_pdf: bool = False,
) -> ValidatedCounterparty:
    name_ok = quote_present(claim.name_quote, page_text, from_pdf=from_pdf)
    reason: str | None = None
    if not name_ok:
        reason = "La cita del nombre no aparece literalmente en el texto de la página"

    validated_channels: list[ValidatedChannel] = []
    for ch in claim.channels:
        ok = quote_present(ch.quote, page_text, from_pdf=from_pdf)
        reject: str | None = None
        if not ok:
            reject = "La cita del canal no aparece literalmente en el texto de la página"
            logger.info(
                "canal descartado",
                extra={"contraparte": claim.name, "canal": ch.type, "motivo": reject},
            )
        validated_channels.append(
            ValidatedChannel(claim=ch, quote_verified=ok, reject_reason=reject)
        )

    if not name_ok:
        logger.info(
            "contraparte descartada",
            extra={"nombre": claim.name, "motivo": reason},
        )

    return ValidatedCounterparty(
        claim=claim,
        name_quote_verified=name_ok,
        channels=validated_channels,
        reject_reason=reason,
    )


class RunBudget:
    def __init__(self, max_pages: int, max_tokens: int) -> None:
        self.max_pages = max_pages
        self.max_tokens = max_tokens
        self.pages_fetched = 0
        self.tokens_used = 0

    def can_fetch_page(self) -> bool:
        return self.pages_fetched < self.max_pages

    def record_page(self) -> None:
        self.pages_fetched += 1

    def can_spend_tokens(self, amount: int) -> bool:
        return self.tokens_used + amount <= self.max_tokens

    def try_spend_tokens(self, amount: int) -> bool:
        if amount <= 0:
            return True
        if not self.can_spend_tokens(amount):
            return False
        self.tokens_used += amount
        return True

    def spend_tokens(self, amount: int) -> None:
        if not self.try_spend_tokens(amount):
            msg = "Límite de tokens por corrida alcanzado"
            raise RuntimeError(msg)

    def snapshot(self) -> dict[str, int]:
        return {
            "pages_fetched": self.pages_fetched,
            "max_pages": self.max_pages,
            "tokens_used": self.tokens_used,
            "max_tokens": self.max_tokens,
        }