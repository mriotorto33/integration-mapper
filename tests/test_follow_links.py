from __future__ import annotations

import logging
from pathlib import Path

from app.discovery.follow_links import select_follow_links
from app.discovery.models import SourceEntry

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "follow_links" / "mixed_links.html"
BASE = "https://fixture.local/registro"


def _source(**overrides: object) -> SourceEntry:
    base = {
        "id": "test-follow",
        "country": "UY",
        "kind": "registry",
        "url": BASE,
        "follow_links": True,
        "notes": "fixture",
    }
    base.update(overrides)
    return SourceEntry.model_validate(base)


def test_select_follow_links_filters_and_orders_by_relevance() -> None:
    html = FIXTURE.read_text(encoding="utf-8")
    source = _source(
        link_include=[
            "instituciones",
            "bancos",
            "habilitadas",
            "registro",
        ],
        link_exclude=["sesiones", "acerca-de", "noticias", "prensa", "contacto"],
    )
    chosen = select_follow_links(source, html, BASE, max_children=5)
    assert chosen == [
        "https://fixture.local/bancos-en-el-registro",
        "https://fixture.local/instituciones-habilitadas",
    ]


def test_no_matching_links_returns_empty(caplog) -> None:
    html = "<a href='/solo-contacto'>Contacto</a>"
    source = _source(link_include=["instituciones"], link_exclude=["contacto"])
    with caplog.at_level(logging.WARNING, logger="app.discovery.follow_links"):
        chosen = select_follow_links(source, html, BASE, max_children=3)
    assert chosen == []
    assert any("sin enlaces aplicables" in rec.message for rec in caplog.records)


def test_empty_include_follows_non_excluded(caplog) -> None:
    html = FIXTURE.read_text(encoding="utf-8")
    source = _source(link_include=[], link_exclude=["sesiones", "acerca-de", "noticias", "prensa"])
    with caplog.at_level(logging.INFO, logger="app.discovery.follow_links"):
        chosen = select_follow_links(source, html, BASE, max_children=2)
    assert len(chosen) == 2
    assert all("sesiones" not in u and "acerca" not in u for u in chosen)


def test_bcu_source_yaml_has_link_rules() -> None:
    from app.discovery.sources import validate_sources_file, DEFAULT_SOURCES_PATH

    entry = next(
        e for e in validate_sources_file(DEFAULT_SOURCES_PATH) if e.id == "uy-bcu-registro-pagos"
    )
    assert "instituciones" in entry.link_include
    assert "sesiones" in entry.link_exclude