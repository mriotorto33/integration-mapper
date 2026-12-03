from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from app.discovery.fetcher import FetchResult
from app.discovery.models import SourceEntry
from app.discovery.probe_core import (
    analyze_fetch,
    file_asset_links,
    looks_js_rendered,
    marker_check,
    probe_source,
    render_markdown,
    run_probe,
)
from app.discovery.sources import load_sources

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "probe"


def _fetch_result(url: str, html: str, status: int = 200) -> FetchResult:
    from app.discovery.text import html_to_text

    raw = html
    text = html_to_text(raw)
    return FetchResult(
        url=url,
        original_url=url,
        status_code=status,
        raw_body=raw,
        text=text,
        content_hash="x",
        from_cache=False,
        bytes_len=len(raw.encode("utf-8")),
    )


def test_looks_js_rendered_heuristic() -> None:
    assert looks_js_rendered(html_bytes=50_000, text_chars=100, link_count=10) is True
    assert looks_js_rendered(html_bytes=2_000, text_chars=500, link_count=5) is False
    assert looks_js_rendered(html_bytes=12_000, text_chars=900, link_count=1) is True


def test_markers_ok_y_mismatch() -> None:
    text = "Listado de instituciones financieras del sistema"
    assert marker_check(text, ["instituciones financieras"]) == "ok"
    assert marker_check(text, ["SPEI"]) == "mismatch"


def test_file_asset_links() -> None:
    links = [
        "https://host/a.pdf",
        "https://host/b.txt",
        "https://host/c.CSV",
    ]
    assert file_asset_links(links) == ["https://host/a.pdf", "https://host/c.CSV"]


def test_analyze_fetch_desde_fixture_html() -> None:
    html = (FIXTURES / "page_rich.html").read_text(encoding="utf-8")
    source = SourceEntry.model_validate(
        {
            "id": "x",
            "country": "UY",
            "kind": "registry",
            "url": "https://fixture.local/x",
            "expect_markers": ["instituciones financieras"],
        }
    )
    row = analyze_fetch(source, _fetch_result(source.url, html))
    assert row.http_status == "200"
    assert row.link_count == 3
    assert row.markers == "ok"
    assert len(row.file_links) == 3
    assert row.js_likely is False


def test_load_sources_max_priority() -> None:
    sources = load_sources(FIXTURES / "sources_probe.yaml", max_priority=1)
    assert [s.id for s in sources] == ["probe-registry"]


def test_run_probe_offline_escribe_reporte(tmp_path: Path) -> None:
    html = (FIXTURES / "page_rich.html").read_text(encoding="utf-8")
    fetcher = MagicMock()
    fetcher.fetch.return_value = _fetch_result("https://fixture.local/probe-registry", html)
    fetcher.robots_allows.return_value = True

    report = tmp_path / "probe_report.md"
    run_probe(
        sources_path=FIXTURES / "sources_probe.yaml",
        report_path=report,
        fetcher=fetcher,
        max_priority=1,
    )
    text = report.read_text(encoding="utf-8")
    assert "probe-registry" in text
    assert "probe-low-priority" not in text
    assert fetcher.fetch.call_count >= 1


def test_probe_source_error_sin_red() -> None:
    from app.discovery.fetcher import FetchRejected

    fetcher = MagicMock()
    fetcher.fetch.side_effect = FetchRejected("robots.txt bloquea la URL")
    source = SourceEntry.model_validate(
        {
            "id": "bad",
            "country": "UY",
            "kind": "registry",
            "url": "https://example.com/blocked",
            "expect_markers": ["algo"],
        }
    )
    row = probe_source(source, fetcher)
    assert row.error is not None
    assert row.markers == "mismatch"


def test_render_markdown_incluye_seccion_dominio() -> None:
    from app.discovery.probe_core import DomainProbeResult, SourceProbeResult

    md = render_markdown(
        source_rows=[
            SourceProbeResult(
                "id1",
                "ok",
                "200",
                100,
                50,
                2,
                False,
                markers="ok",
            ),
        ],
        domain_rows=[DomainProbeResult("fixture.local", found=["/sitemap.xml"])],
        sources_path=Path("config/sources.yaml"),
        max_priority=100,
    )
    assert "## Dominios" in md
    assert "id1" in md