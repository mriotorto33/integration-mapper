from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.discovery.extractor import DeterministicExtractor, LLMExtractor
from app.discovery.llm_client import LLMClient, LLMUsage
from app.discovery.spei_registry import map_spei_category_to_subtype
from app.discovery.sources import load_sources
from app.discovery.validator import validate_counterparty_claim

FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXTRACTIONS = FIXTURES / "extractions"
SPEI_TEXT = FIXTURES / "spei" / "participantes_snippet.txt"


class _SplitMockClient(LLMClient):
    def __init__(self) -> None:
        self.chunks_seen: list[str] = []

    def complete(
        self,
        *,
        system: str,
        user: str,
        max_output_tokens: int | None = None,
    ) -> tuple[str, LLMUsage]:
        text = user.split("TEXTO:\n", 1)[-1]
        self.chunks_seen.append(text)
        if len(text) > 800:
            return '{"counterparties": [{"name":', LLMUsage(50, 15_999)
        one = {
            "name": f"Entidad {len(self.chunks_seen)}",
            "country": "mx",
            "kind": "financial",
            "subtype": "bank",
            "name_quote": f"Entidad {len(self.chunks_seen)}",
            "channels": [],
        }
        return json.dumps({"counterparties": [one]}), LLMUsage(40, 120)


def test_map_spei_categories() -> None:
    assert map_spei_category_to_subtype("Instituciones de Banca Múltiple") == "bank"
    assert map_spei_category_to_subtype("Instituciones de fondos de pago electrónico") == "wallet"
    assert map_spei_category_to_subtype("Cooperativas") == "fintech"
    assert map_spei_category_to_subtype("Casas de bolsa") == "other"


def test_spei_twenty_rows_offline_fixture() -> None:
    page = SPEI_TEXT.read_text(encoding="utf-8")
    extractor = DeterministicExtractor(EXTRACTIONS)
    result, tokens = extractor.extract(
        "https://fixture.local/spei-participantes",
        page,
        source_kind="registry",
    )
    assert tokens == 10
    assert len(result.counterparties) == 20
    mercado = next(c for c in result.counterparties if "Mercado Pago" in c.name)
    assert mercado.subtype == "wallet"
    assert mercado.notes and "categoria_spei_original" in mercado.notes
    validated = validate_counterparty_claim(mercado, page, from_pdf=False)
    assert validated.name_quote_verified


def test_llm_split_retry_on_truncated_json() -> None:
    client = _SplitMockClient()
    extractor = LLMExtractor(
        client,
        model="mock",
        max_input_tokens_per_call=50_000,
        max_output_tokens=16_000,
    )
    big = "Institución de prueba\n" * 600
    result, total = extractor.extract(
        "https://fixture.test/spei",
        big,
        source_kind="registry",
    )
    assert len(client.chunks_seen) >= 3
    assert total > 0
    assert len(result.counterparties) >= 2


def test_sources_yaml_includes_spei_participantes_pdf() -> None:
    sources = load_sources()
    entry = next(s for s in sources if s.id == "mx-banxico-spei-participantes")
    assert entry.country == "MX"
    assert entry.kind == "registry"
    assert entry.follow_links is False
    assert "%7B" in entry.url and ".pdf" in entry.url
    assert entry.expect_markers == ["Participantes directos en el SPEI"]


@pytest.mark.integration
def test_banxico_spei_pdf_fetch_and_probe_fields() -> None:
    from app.discovery.fetcher import PoliteFetcher
    from app.discovery.probe_core import probe_source
    from app.discovery.tls import enable_system_certificates

    enable_system_certificates()
    sources = load_sources()
    source = next(s for s in sources if s.id == "mx-banxico-spei-participantes")
    fetcher = PoliteFetcher(
        user_agent="IntegrationMapper/0.1 (probe test)",
        cache_dir=Path(".cache/discovery-test"),
    )
    fetch = fetcher.fetch(source.url, use_cache=False, source_id=source.id)
    assert fetch.is_pdf
    assert fetch.pdf_pages == 6
    assert len(fetch.text) > 5_000
    assert "Participantes directos en el SPEI" in fetch.text
    row = probe_source(source, fetcher)
    assert row.outcome == "ok"
    assert row.pdf_pages == 6
    assert row.text_chars == len(fetch.text)
    assert row.markers == "ok"