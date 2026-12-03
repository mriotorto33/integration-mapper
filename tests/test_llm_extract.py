from __future__ import annotations

from unittest.mock import MagicMock

from app.discovery.chunking import chunk_text, estimate_tokens
from app.discovery.extractor import DryRunExtractor, LLMExtractor, _parse_claims
from app.discovery.llm_client import LLMUsage, build_llm_client


def test_chunk_text_respeta_tope_tokens() -> None:
    page = "palabra " * 60_000
    chunks = chunk_text(page, max_tokens=20_000)
    assert len(chunks) > 1
    for chunk in chunks:
        assert estimate_tokens(chunk) <= 20_000


def test_dry_run_no_tokens() -> None:
    result, tokens = DryRunExtractor().extract("https://x.test", "hola mundo")
    assert tokens == 0
    assert result.counterparties == []


def test_parse_claims_wrapper_object() -> None:
    raw = '{"counterparties": [{"name":"A","country":"uy","kind":"financial","subtype":"bank","name_quote":"A","channels":[]}]}'
    claims = _parse_claims(raw)
    assert claims[0].name == "A"


def test_llm_extractor_suma_tokens_por_fragmento() -> None:
    client = MagicMock()
    client.complete.return_value = ('{"counterparties": []}', LLMUsage(100, 20))
    big = "x " * 100_000
    _, total = LLMExtractor(
        client,
        model="test-model",
        max_input_tokens_per_call=20_000,
    ).extract("https://x", big)
    assert client.complete.call_count >= 2
    assert total == client.complete.call_count * 120


def test_build_llm_client_requiere_clave() -> None:
    import pytest

    with pytest.raises(RuntimeError, match="ANTHROPIC"):
        build_llm_client("anthropic", model="m", anthropic_api_key=None, openai_api_key=None)