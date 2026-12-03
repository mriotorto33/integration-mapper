from __future__ import annotations

from app.discovery.models import ChannelClaim, CounterpartyClaim, ExtractionParseStats
from app.discovery.validator import validate_counterparty_claim

PAGE = "Banco Demo ofrece API REST para consultar movimientos de cuenta."


def _accumulate_quote_rejects(validated) -> ExtractionParseStats:
    stats = ExtractionParseStats()
    for vch in validated.channels:
        if vch.quote_verified:
            continue
        stats.channels_quote_rejected += 1
        reason = vch.reject_reason or "cita de canal no verificada"
        stats.channel_quote_reject_reasons.append(f"{vch.claim.type}: {reason}")
    return stats


def test_extraction_stats_track_channel_quote_rejects() -> None:
    claim = CounterpartyClaim(
        name="Banco Demo",
        country="UY",
        kind="financial",
        subtype="bank",
        name_quote="Banco Demo",
        channels=[
            ChannelClaim(
                type="api",
                quote="API inventada que no está en la página",
                status="active",
            )
        ],
    )
    validated = validate_counterparty_claim(claim, PAGE)
    assert validated.name_quote_verified
    stats = _accumulate_quote_rejects(validated)
    assert stats.channels_quote_rejected == 1
    assert stats.channel_quote_reject_reasons[0].startswith("api:")

    merged = stats.merge(ExtractionParseStats(channels_quote_rejected=2, channel_quote_reject_reasons=["db: x"]))
    assert merged.channels_quote_rejected == 3
    assert len(merged.channel_quote_reject_reasons) == 2