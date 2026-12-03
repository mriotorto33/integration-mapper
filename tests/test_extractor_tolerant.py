from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.discovery.claim_parsing import parse_claims_from_llm
from app.discovery.extractor import LLMExtractor, _parse_claims
from app.discovery.llm_cache import LLMResponseCache, llm_cache_key
from app.discovery.llm_client import LLMUsage
from app.discovery.extractor import EXTRACTION_PROMPT_VERSION
from app.discovery.offline_fetcher import FixtureFetcher
from app.discovery.runner import SurveyDeps, run_survey
from tests.test_discovery import EXTRACTIONS, FIXTURES, PAGES, MemoryRepo, _patch_repository
from app.discovery.extractor import DeterministicExtractor
from app.discovery.validator import RunBudget


def test_invalid_subtype_normalizes_to_other_with_notes() -> None:
    claim, rejected = None, None
    from app.discovery.claim_parsing import parse_single_claim

    claim, rejected, _channel_rejects = parse_single_claim(
        {
            "name": "Banco X",
            "country": "uy",
            "kind": "financial",
            "subtype": "crypto_exchange",
            "name_quote": "Banco X",
            "channels": [],
        }
    )
    assert rejected is None
    assert claim is not None
    assert claim.subtype == "other"
    assert claim.notes is not None
    assert "subtype_original: crypto_exchange" in claim.notes


def test_mixed_claims_keeps_valid_discards_invalid() -> None:
    raw = json.dumps(
        {
            "counterparties": [
                {
                    "name": "Bueno SA",
                    "country": "uy",
                    "kind": "financial",
                    "subtype": "bank",
                    "name_quote": "Bueno SA",
                    "channels": [],
                },
                {"name": "", "country": "uy", "kind": "financial", "subtype": "bank"},
            ]
        }
    )
    claims = parse_claims_from_llm(raw, source_url="https://test")
    assert len(claims) == 1
    assert claims[0].name == "Bueno SA"


def test_parse_claims_wrapper_still_works() -> None:
    raw = '{"counterparties": [{"name": "A", "country": "uy", "kind": "financial", "subtype": "bank", "name_quote": "A", "channels": []}]}'
    claims = _parse_claims(raw)
    assert claims[0].name == "A"


def test_llm_cache_second_call_skips_client(tmp_path: Path) -> None:
    cache = LLMResponseCache(tmp_path, enabled=True)
    client = MagicMock()
    client.complete.return_value = (
        '{"counterparties": []}',
        LLMUsage(input_tokens=100, output_tokens=10),
    )
    extractor = LLMExtractor(client, model="test-model", llm_cache=cache)
    url = "https://example.com/page"
    text = "contenido de prueba para cache"
    extractor.extract(url, text)
    extractor.extract(url, text)
    assert client.complete.call_count == 1
    key = llm_cache_key(
        model="test-model",
        prompt_version=EXTRACTION_PROMPT_VERSION,
        fragment_text=text,
    )
    assert (tmp_path / "llm" / f"{key}.json").is_file()


def test_source_extraction_failure_does_not_stop_next() -> None:
    mem = MemoryRepo()
    sources_path = FIXTURES / "sources_two_for_fail.yaml"
    sources_path.write_text(
        """
sources:
  - id: boom
    country: UY
    kind: evidence
    url: https://fixture.local/uy-bank
    notes: x
  - id: ok
    country: UY
    kind: evidence
    url: https://fixture.local/uy-bank
    notes: y
""",
        encoding="utf-8",
    )

    class _BoomThenOk(DeterministicExtractor):
        def __init__(self) -> None:
            super().__init__(EXTRACTIONS)
            self.calls = 0

        def extract(self, source_url: str, page_text: str, *, source_kind: str = "evidence"):
            self.calls += 1
            if source_url.endswith("uy-bank") and self.calls == 1:
                raise RuntimeError("boom extracción")
            return super().extract(source_url, page_text, source_kind=source_kind)

    deps = SurveyDeps(
        fetcher=FixtureFetcher(PAGES, EXTRACTIONS / "url_map.json"),
        extractor=_BoomThenOk(),
        budget=RunBudget(max_pages=5, max_tokens=50_000),
    )
    finished: list[tuple] = []

    def capture_finish(run_id: int, status: str, config: dict) -> None:
        finished.append((status, config))

    patchers = _patch_repository(mem)
    patchers.append(patch("app.discovery.runner.finish_survey_run", capture_finish))
    for p in patchers:
        p.start()
    try:
        outcome = run_survey(country="uy", deps=deps, sources_path=sources_path)
        assert outcome.status == "completed_partial"
        assert finished[-1][0] == "completed_partial"
        failed = finished[-1][1].get("failed_sources", [])
        assert any(row["source_id"] == "boom" for row in failed)
    finally:
        for p in patchers:
            p.stop()
        sources_path.unlink(missing_ok=True)


def test_unhandled_exception_marks_failed() -> None:
    mem = MemoryRepo()
    finished: list[tuple] = []

    def capture_finish(run_id: int, status: str, config: dict) -> None:
        finished.append((status, config))

    def boom_create(config: dict) -> int:
        raise RuntimeError("no se pudo crear run")

    patchers = _patch_repository(mem)
    patchers.append(patch("app.discovery.runner.finish_survey_run", capture_finish))
    patchers.append(patch("app.discovery.runner.create_survey_run", boom_create))
    deps = SurveyDeps(
        fetcher=FixtureFetcher(PAGES, EXTRACTIONS / "url_map.json"),
        extractor=DeterministicExtractor(EXTRACTIONS),
        budget=RunBudget(5, 50_000),
    )
    for p in patchers:
        p.start()
    try:
        with pytest.raises(RuntimeError, match="no se pudo crear run"):
            run_survey(country="uy", deps=deps, sources_path=FIXTURES / "sources_single.yaml")
        assert not finished
    finally:
        for p in patchers:
            p.stop()


def test_unhandled_exception_after_run_created_marks_failed() -> None:
    mem = MemoryRepo()
    finished: list[tuple] = []
    sources_path = FIXTURES / "sources_two_for_fail.yaml"
    sources_path.write_text(
        """
sources:
  - id: one
    country: UY
    kind: evidence
    url: https://fixture.local/uy-bank
    notes: x
  - id: two
    country: UY
    kind: evidence
    url: https://fixture.local/uy-bank
    notes: y
""",
        encoding="utf-8",
    )

    def capture_finish(run_id: int, status: str, config: dict) -> None:
        finished.append((status, config))

    deps = SurveyDeps(
        fetcher=FixtureFetcher(PAGES, EXTRACTIONS / "url_map.json"),
        extractor=DeterministicExtractor(EXTRACTIONS),
        budget=RunBudget(5, 50_000),
    )

    patchers = _patch_repository(mem)
    patchers.append(patch("app.discovery.runner.finish_survey_run", capture_finish))
    patchers.append(
        patch.object(
            deps.budget,
            "can_fetch_page",
            side_effect=[True, True, RuntimeError("fallo fatal")],
        )
    )
    for p in patchers:
        p.start()
    try:
        with pytest.raises(RuntimeError, match="fallo fatal"):
            run_survey(country="uy", deps=deps, sources_path=sources_path)
        assert finished
        assert finished[-1][0] == "failed"
    finally:
        for p in patchers:
            p.stop()
        sources_path.unlink(missing_ok=True)