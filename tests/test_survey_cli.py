from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from app.config import reset_settings_cache
from app.discovery.runner import SurveyDeps, run_survey
from app.discovery.sources import load_sources
from app.discovery.survey_report import DryRunReport, format_dry_run_report
from app.discovery.survey.__main__ import _parse_source_ids, main
from app.discovery.validator import RunBudget
from app.paths import ENV_FILE, ROOT
from tests.test_discovery import EXTRACTIONS, FIXTURES, PAGES, MemoryRepo, _patch_repository
from app.discovery.extractor import DeterministicExtractor
from app.discovery.fetcher import FetchResult
from app.discovery.offline_fetcher import FixtureFetcher
from app.discovery.text import html_to_text


def test_parse_source_ids() -> None:
    assert _parse_source_ids("a, b,,c") == ["a", "b", "c"]
    assert _parse_source_ids(None) is None
    assert _parse_source_ids("  ") is None


def test_load_sources_filter_by_ids(tmp_path: Path) -> None:
    path = tmp_path / "sources.yaml"
    path.write_text(
        """
sources:
  - id: one
    country: UY
    kind: evidence
    url: https://example.com/1
    priority: 2
    notes: a
  - id: two
    country: MX
    kind: evidence
    url: https://example.com/2
    notes: b
""",
        encoding="utf-8",
    )
    rows = load_sources(path, source_ids=["two"])
    assert [r.id for r in rows] == ["two"]


def test_unknown_source_id_lists_valid(tmp_path: Path) -> None:
    path = tmp_path / "sources.yaml"
    path.write_text(
        """
sources:
  - id: ok-id
    country: UY
    kind: evidence
    url: https://example.com/
    notes: x
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="desconocido") as exc:
        load_sources(path, source_ids=["nope"])
    assert "ok-id" in str(exc.value)


def test_format_dry_run_report_totals() -> None:
    report = DryRunReport(max_pages=5, max_tokens=1000)
    report.add_page("a", "https://a.test", "1234")
    text = format_dry_run_report(report, input_usd_per_mtok=1.0, output_usd_per_mtok=2.0)
    assert "a" in text
    assert "Costo estimado" in text
    assert "1/5" in text or "páginas" in text


def test_env_file_points_to_repo_root() -> None:
    assert ENV_FILE == ROOT / ".env"
    assert ENV_FILE.name == ".env"


def test_completed_partial_on_page_cap() -> None:
    mem = MemoryRepo()
    sources_path = FIXTURES / "sources_two.yaml"
    sources_path.write_text(
        """
sources:
  - id: s1
    country: UY
    kind: evidence
    url: https://fixture.local/uy-bank
    notes: a
  - id: s2
    country: UY
    kind: evidence
    url: https://fixture.local/uy-bank-v2
    notes: b
""",
        encoding="utf-8",
    )
    deps = SurveyDeps(
        fetcher=FixtureFetcher(PAGES, EXTRACTIONS / "url_map.json"),
        extractor=DeterministicExtractor(EXTRACTIONS),
        budget=RunBudget(max_pages=1, max_tokens=10_000),
        max_children=0,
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
        assert finished
        assert finished[-1][0] == "completed_partial"
        skipped = finished[-1][1].get("skipped_sources", [])
        assert any(row["source_id"] == "s2" for row in skipped)
    finally:
        for p in patchers:
            p.stop()
        sources_path.unlink(missing_ok=True)


def test_dry_run_skips_persist_counterparty() -> None:
    mem = MemoryRepo()
    deps = SurveyDeps(
        fetcher=FixtureFetcher(PAGES, EXTRACTIONS / "url_map.json"),
        extractor=DeterministicExtractor(EXTRACTIONS),
        budget=RunBudget(max_pages=5, max_tokens=10_000),
        dry_run=True,
        dry_run_report=DryRunReport(max_pages=5, max_tokens=10_000),
    )
    patchers = _patch_repository(mem)
    for p in patchers:
        p.start()
    try:
        run_survey(country="uy", deps=deps, sources_path=FIXTURES / "sources_single.yaml")
        assert len(mem.cp_versions) == 0
        assert len(mem.ch_versions) == 0
    finally:
        for p in patchers:
            p.stop()


def test_survey_cli_unknown_source_id_returns_2(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if not ENV_FILE.is_file():
        pytest.skip("falta .env local")
    monkeypatch.setattr("app.discovery.survey.__main__.get_pool", lambda _s: None)
    monkeypatch.setattr("app.discovery.survey.__main__.close_pool", lambda: None)
    code = main(["--dry-run", "--source-ids", "id-inexistente-xyz"])
    assert code == 2


def test_max_children_limits_follow_links(monkeypatch: pytest.MonkeyPatch) -> None:
    mem = MemoryRepo()
    links = [f"https://fixture.local/child-{i}" for i in range(10)]
    def _limited_follow(source, _raw: str, _base: str, *, max_children: int = 30) -> list[str]:
        return links[:max_children]

    monkeypatch.setattr("app.discovery.runner.select_follow_links", _limited_follow)
    captured: list[str] = []

    class _FetchSpy(FixtureFetcher):
        def fetch(self, url: str, **kwargs):
            captured.append(url)
            if url in self.url_map:
                return super().fetch(url, **kwargs)
            html = "<html>child</html>"
            return FetchResult(
                url=url,
                original_url=url,
                status_code=200,
                raw_body=html,
                text=html_to_text(html),
                content_hash="child",
                from_cache=False,
                bytes_len=len(html),
            )

    deps = SurveyDeps(
        fetcher=_FetchSpy(PAGES, EXTRACTIONS / "url_map.json"),
        extractor=DeterministicExtractor(EXTRACTIONS),
        budget=RunBudget(max_pages=20, max_tokens=50_000),
        max_children=2,
    )
    sources_path = FIXTURES / "sources_follow.yaml"
    sources_path.write_text(
        """
sources:
  - id: parent
    country: UY
    kind: registry
    url: https://fixture.local/uy-bank
    follow_links: true
    notes: x
""",
        encoding="utf-8",
    )
    patchers = _patch_repository(mem)
    for p in patchers:
        p.start()
    try:
        run_survey(country="uy", deps=deps, sources_path=sources_path).run_id
        child_fetches = [u for u in captured if "child-" in u]
        assert len(child_fetches) <= 2
    finally:
        for p in patchers:
            p.stop()
        sources_path.unlink(missing_ok=True)