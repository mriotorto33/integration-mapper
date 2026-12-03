from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import patch

from app.discovery.extractor import DeterministicExtractor
from app.discovery.fetcher import FetchResult
from app.discovery.offline_fetcher import FixtureFetcher
from app.discovery.runner import SurveyDeps, _child_source_notes, run_survey
from app.discovery.text import html_to_text
from app.discovery.validator import RunBudget
from app.discovery.counterparty_display import VersionDisplayRow, select_display_name_version
from tests.test_discovery import EXTRACTIONS, FIXTURES, MemoryRepo, _patch_repository


def test_child_source_notes_format() -> None:
    assert _child_source_notes("uy-bcu-registro") == "[hija de uy-bcu-registro]"


def test_child_page_inherits_parent_registry_kind() -> None:
    mem = MemoryRepo()
    upserted: list[tuple[str, str, str, str]] = []

    def record_upsert(url: str, kind: str, country: str, notes: str) -> int:
        upserted.append((url, kind, country, notes))
        return len(upserted)

    child_url = "https://fixture.local/child-registry"
    links = [child_url]

    def monkeypatch_links(source, _raw, _base, *, max_children: int = 30) -> list[str]:
        return links[:max_children]

    class _FetchSpy(FixtureFetcher):
        def fetch(self, url: str, **kwargs):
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
        fetcher=_FetchSpy(FIXTURES / "pages", EXTRACTIONS / "url_map.json"),
        extractor=DeterministicExtractor(EXTRACTIONS),
        budget=RunBudget(max_pages=20, max_tokens=50_000),
        max_children=5,
        dry_run=False,
    )
    sources_path = FIXTURES / "sources_child_registry.yaml"
    sources_path.write_text(
        """
sources:
  - id: parent-reg
    country: UY
    kind: registry
    url: https://fixture.local/uy-bank
    follow_links: true
    notes: padre registry
""",
        encoding="utf-8",
    )

    patchers = _patch_repository(mem)
    for p in patchers:
        p.start()
    try:
        with (
            patch("app.discovery.runner.select_follow_links", monkeypatch_links),
            patch("app.discovery.runner.upsert_source", side_effect=record_upsert),
        ):
            run_survey(country="uy", deps=deps, sources_path=sources_path)
    finally:
        for p in patchers:
            p.stop()

    child_rows = [row for row in upserted if row[0] == child_url]
    assert child_rows == [
        (child_url, "registry", "UY", "[hija de parent-reg]"),
    ]


def test_citibank_registry_display_name_over_newer_evidence_citi() -> None:
    newer = datetime(2026, 3, 1, tzinfo=timezone.utc)
    older = datetime(2025, 1, 1, tzinfo=timezone.utc)
    rows = [
        VersionDisplayRow(id=3, name="Citi", source_kind="evidence", valid_at=newer),
        VersionDisplayRow(
            id=2,
            name="CITIBANK N.A. (SUCURSAL URUGUAY)",
            source_kind="registry",
            valid_at=older,
        ),
    ]
    picked = select_display_name_version(rows)
    assert picked.name == "CITIBANK N.A. (SUCURSAL URUGUAY)"


def test_insert_evidence_warns_missing_source(caplog) -> None:
    import logging
    from contextlib import contextmanager

    from app.discovery.repository import insert_evidence

    class _Cur:
        def execute(self, *_a, **_k) -> None:
            return None

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return None

    class _Conn:
        def cursor(self):
            return _Cur()

        def commit(self) -> None:
            return None

    @contextmanager
    def _fake_conn():
        yield _Conn()

    with (
        patch("app.discovery.repository.connection", _fake_conn),
        patch("app.discovery.repository.source_url_registered", return_value=False),
        caplog.at_level(logging.WARNING, logger="app.discovery.repository"),
    ):
        insert_evidence(
            subject_type="counterparty_version",
            subject_version_id=9,
            claim="x",
            source_url="https://example.com/missing",
            quote="q",
            content_hash="h",
            quote_verified=True,
        )
    assert any("versión con source_url ausente en sources" in r.message for r in caplog.records)