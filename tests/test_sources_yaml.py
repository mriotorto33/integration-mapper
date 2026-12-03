from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from app.discovery.models import SourceEntry
from app.discovery.sources import DEFAULT_SOURCES_PATH, validate_sources_file


def test_sources_yaml_oficial_carga() -> None:
    entries = validate_sources_file(DEFAULT_SOURCES_PATH)
    assert len(entries) == 42
    ids = [e.id for e in entries]
    assert len(ids) == len(set(ids))


def test_sources_yaml_kind_y_pais() -> None:
    for entry in validate_sources_file(DEFAULT_SOURCES_PATH):
        assert entry.kind in ("registry", "evidence")
        assert entry.country in ("UY", "MX")
        assert entry.priority in (1, 2)
        assert entry.url.startswith("https://")
        assert "linkedin.com" not in entry.url.lower()


def test_sources_secondary_solo_evidence_en_archivo_real() -> None:
    for entry in validate_sources_file(DEFAULT_SOURCES_PATH):
        if entry.secondary:
            assert entry.kind == "evidence"


def test_sources_rechaza_id_duplicado(tmp_path: Path) -> None:
    path = tmp_path / "dup.yaml"
    path.write_text(
        """
sources:
  - id: a
    country: UY
    kind: registry
    url: https://example.com/1
    notes: x
  - id: a
    country: MX
    kind: evidence
    url: https://example.com/2
    notes: y
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicado"):
        validate_sources_file(path)


def test_sources_rechaza_secondary_en_registry() -> None:
    with pytest.raises(ValueError):
        SourceEntry.model_validate(
            {
                "id": "x",
                "country": "UY",
                "kind": "registry",
                "url": "https://example.com",
                "secondary": True,
                "notes": "",
            }
        )


def test_sources_rechaza_linkedin() -> None:
    with pytest.raises(ValueError):
        SourceEntry.model_validate(
            {
                "id": "li",
                "country": "UY",
                "kind": "evidence",
                "url": "https://www.linkedin.com/company/x",
                "notes": "",
            }
        )


def test_sources_rechaza_http() -> None:
    with pytest.raises(ValueError):
        SourceEntry.model_validate(
            {
                "id": "http",
                "country": "MX",
                "kind": "registry",
                "url": "http://inseguro.example.com",
                "notes": "",
            }
        )


def test_priority_default_es_1() -> None:
    entry = SourceEntry.model_validate(
        {
            "id": "p",
            "country": "UY",
            "kind": "evidence",
            "url": "https://example.com",
            "notes": "",
        }
    )
    assert entry.priority == 1


def test_priority_rechaza_valor_invalido() -> None:
    with pytest.raises(ValueError):
        SourceEntry.model_validate(
            {
                "id": "p",
                "country": "UY",
                "kind": "evidence",
                "priority": 3,
                "url": "https://example.com",
                "notes": "",
            }
        )


def test_max_priority_1_solo_incluye_prioridad_uno() -> None:
    from app.discovery.sources import load_sources

    p1 = load_sources(DEFAULT_SOURCES_PATH, max_priority=1)
    assert all(e.priority == 1 for e in p1)
    assert len(p1) < len(validate_sources_file(DEFAULT_SOURCES_PATH))


def test_follow_links_es_opcional_en_schema() -> None:
    row = yaml.safe_load(
        """
id: fl
country: UY
kind: registry
url: https://example.com
follow_links: true
notes: ok
"""
    )
    entry = SourceEntry.model_validate(row)
    assert entry.follow_links is True


def test_sources_includes_aspel_y_alegra() -> None:
    ids = {e.id for e in validate_sources_file(DEFAULT_SOURCES_PATH)}
    assert {
        "mx-aspel-sae-base-datos",
        "mx-aspel-prod-ficha",
        "mx-alegra-api",
        "mx-fintoc-movements-v1",
    } <= ids
    by_id = {e.id: e for e in validate_sources_file(DEFAULT_SOURCES_PATH)}
    assert by_id["mx-aspel-sae-base-datos"].follow_links is False
    assert by_id["mx-alegra-api"].kind == "evidence"
    assert by_id["mx-alegra-api"].country == "MX"
    fintoc = by_id["mx-fintoc-movements-v1"]
    assert fintoc.counterparty == "Fintoc"
    assert fintoc.channel_type == "api"
