from __future__ import annotations

import json
from pathlib import Path

from app.discovery.extractor import (
    EXTRACTION_PROMPT_VERSION,
    DeterministicExtractor,
    LLMExtractor,
    _DEFAULT_MAX_ITEMS_PER_FRAGMENT,
    _REGISTRY_MAX_ITEMS_PER_FRAGMENT,
    _system_prompt,
    max_items_per_fragment,
)
from app.discovery.validator import validate_counterparty_claim

FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXTRACTIONS = FIXTURES / "extractions"
PROMPT_V2 = FIXTURES / "prompt_v2"


def test_prompt_version_invalidates_cache() -> None:
    assert EXTRACTION_PROMPT_VERSION == "2026-11-18-v4"


def test_max_items_registry_150_evidence_60() -> None:
    assert _DEFAULT_MAX_ITEMS_PER_FRAGMENT == 60
    assert max_items_per_fragment("registry") == _REGISTRY_MAX_ITEMS_PER_FRAGMENT
    assert max_items_per_fragment("evidence") == 60

    registry_prompt = _system_prompt(
        "registry",
        max_items_per_fragment=max_items_per_fragment("registry"),
    )
    evidence_prompt = _system_prompt(
        "evidence",
        max_items_per_fragment=max_items_per_fragment("evidence"),
    )
    assert "como máximo 150 contrapartes" in registry_prompt
    assert "como máximo 60 contrapartes" in evidence_prompt
    assert "como máximo 60" not in registry_prompt


def test_prompt_covers_counterparty_definition() -> None:
    prompt = _system_prompt("evidence", max_items_per_fragment=60)
    assert "agregador de pagos" in prompt
    assert "No registres como contraparte un sistema de pagos" in prompt
    assert "No omitas una contraparte por no tener canales" in prompt
    assert "proposito (extractos, pagos, desconocido)" in prompt


def test_list_without_channels_fixture() -> None:
    page = (PROMPT_V2 / "list_institutions.txt").read_text(encoding="utf-8")
    extractor = DeterministicExtractor(EXTRACTIONS)
    result, _ = extractor.extract("https://fixture.local/prompt-v2-list", page)
    assert len(result.counterparties) == 3
    assert all(not c.channels for c in result.counterparties)
    for claim in result.counterparties:
        validated = validate_counterparty_claim(claim, page)
        assert validated.name_quote_verified


def test_invented_quote_discarded_on_validate() -> None:
    page = (PROMPT_V2 / "invented_quote_page.txt").read_text(encoding="utf-8")
    extractor = DeterministicExtractor(EXTRACTIONS)
    result, _ = extractor.extract("https://fixture.local/prompt-v2-invented", page)
    assert len(result.counterparties) == 1
    validated = validate_counterparty_claim(result.counterparties[0], page)
    assert not validated.name_quote_verified


def test_empty_fragment_fixture() -> None:
    extractor = DeterministicExtractor(EXTRACTIONS)
    result, _ = extractor.extract(
        "https://fixture.local/prompt-v2-empty",
        "Página sin instituciones nombradas.",
    )
    assert result.counterparties == []


def test_spei_infra_only_no_counterparties_fixture() -> None:
    page = (PROMPT_V2 / "spei_infra_only.txt").read_text(encoding="utf-8")
    extractor = DeterministicExtractor(EXTRACTIONS)
    result, _ = extractor.extract(
        "https://fixture.local/prompt-v2-spei-infra",
        page,
        source_kind="evidence",
    )
    assert result.counterparties == []


def test_registry_100_items_not_capped_to_60_in_prompt() -> None:
    limit = LLMExtractor(
        object(),  # type: ignore[arg-type]
        model="mock",
        registry_max_items_per_fragment=150,
    )._max_items("registry")
    assert limit == 150
    page = (PROMPT_V2 / "registry_100.txt").read_text(encoding="utf-8")
    extractor = DeterministicExtractor(EXTRACTIONS)
    result, _ = extractor.extract(
        "https://fixture.local/prompt-v2-registry-100",
        page,
        source_kind="registry",
    )
    assert len(result.counterparties) == 100
    data = json.loads((EXTRACTIONS / "registry_100.json").read_text(encoding="utf-8"))
    assert len(data) == 100