from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from unittest.mock import patch
from urllib.robotparser import RobotFileParser

import pytest

from app.discovery.extractor import DeterministicExtractor, Extractor
from app.discovery.fetcher import FetchRejected, PoliteFetcher, _HostRobots
from app.discovery.models import ChannelClaim, CounterpartyClaim, ExtractionResult
from app.discovery.offline_fetcher import FixtureFetcher
from app.discovery.naming import slug_from_name
from app.discovery.runner import SurveyDeps, run_survey
from app.discovery.validator import RunBudget, quote_present, validate_counterparty_claim

FIXTURES = Path(__file__).resolve().parent / "fixtures"
PAGES = FIXTURES / "pages"
EXTRACTIONS = FIXTURES / "extractions"


def test_quote_inventada_es_rechazada() -> None:
    claim = CounterpartyClaim(
        name="Banco Demo Uruguay",
        country="uy",
        kind="financial",
        subtype="bank",
        name_quote="Esta frase no está en la página",
        channels=[
            ChannelClaim(type="api", quote="API inventada que no existe"),
        ],
    )
    page = Path(PAGES / "demo_uy_bank.html").read_text(encoding="utf-8")
    validated = validate_counterparty_claim(claim, page)
    assert not validated.name_quote_verified
    assert not validated.channels[0].quote_verified


def test_quote_valida_en_pagina() -> None:
    page = Path(PAGES / "demo_uy_bank.html").read_text(encoding="utf-8")
    assert quote_present("Banco Demo Uruguay publica extractos", page)


def test_linkedin_es_rechazado(tmp_path: Path) -> None:
    fetcher = PoliteFetcher(user_agent="test", cache_dir=tmp_path)
    with pytest.raises(FetchRejected, match="linkedin"):
        fetcher.fetch("https://www.linkedin.com/company/foo")


def test_robots_txt_bloquea(tmp_path: Path) -> None:
    fetcher = PoliteFetcher(user_agent="test", cache_dir=tmp_path, min_interval_s=0.0)
    rp = RobotFileParser()
    rp.parse(["User-agent: *", "Disallow: /"])
    fetcher._host_robots["https://example.com"] = _HostRobots("ok", rp)
    with pytest.raises(FetchRejected, match="robots"):
        fetcher.fetch("https://example.com/page", use_cache=False)


@dataclass
class MemoryRepo:
    counterparties: dict[str, int] = field(default_factory=dict)
    cp_versions: list[dict] = field(default_factory=list)
    channels: dict[tuple[int, str], int] = field(default_factory=dict)
    ch_versions: list[dict] = field(default_factory=list)
    changes: list[dict] = field(default_factory=list)
    next_id: int = 1

    def slug_id(self, slug: str, country: str, kind: str) -> int:
        if slug not in self.counterparties:
            self.counterparties[slug] = self.next_id
            self.next_id += 1
        return self.counterparties[slug]


def _patch_repository(mem: MemoryRepo) -> None:
    def get_or_create_counterparty(slug: str, country: str, kind: str) -> int:
        return mem.slug_id(slug, country, kind)

    def resolve_counterparty_id(
        *,
        country: str,
        kind: str,
        name: str,
        run_id: int,
        source_url: str,
    ) -> int:
        slug = slug_from_name(name, country=country)
        return get_or_create_counterparty(slug, country.upper(), kind)

    def latest_counterparty_snapshot(counterparty_id: int) -> dict | None:
        rows = [v for v in mem.cp_versions if v["counterparty_id"] == counterparty_id]
        return rows[-1]["payload"] if rows else None

    def insert_counterparty_version(**kwargs) -> int:
        vid = mem.next_id
        mem.next_id += 1
        mem.cp_versions.append(
            {
                "id": vid,
                "counterparty_id": kwargs["counterparty_id"],
                "payload": {
                    "name": kwargs["name"],
                    "subtype": kwargs["subtype"],
                    "tax_id": kwargs["tax_id"],
                    "website": kwargs["website"],
                },
            }
        )
        return vid

    def get_or_create_channel(counterparty_id: int, channel_type: str) -> int:
        key = (counterparty_id, channel_type)
        if key not in mem.channels:
            mem.channels[key] = mem.next_id
            mem.next_id += 1
        return mem.channels[key]

    def latest_channel_snapshot(channel_id: int) -> dict | None:
        rows = [v for v in mem.ch_versions if v["channel_id"] == channel_id]
        if not rows:
            return None
        last = rows[-1]
        return {"status": last["status"], "details": last["details"]}

    def insert_channel_version(**kwargs) -> int:
        vid = mem.next_id
        mem.next_id += 1
        mem.ch_versions.append(
            {
                "id": vid,
                "channel_id": kwargs["channel_id"],
                "status": kwargs["status"],
                "details": kwargs["details"],
            }
        )
        return vid

    def insert_change_log(**kwargs) -> None:
        mem.changes.append(kwargs)

    patchers = [
        patch("app.discovery.runner.resolve_counterparty_id", resolve_counterparty_id),
        patch("app.discovery.runner.latest_counterparty_snapshot", latest_counterparty_snapshot),
        patch("app.discovery.runner.insert_counterparty_version", insert_counterparty_version),
        patch("app.discovery.runner.get_or_create_channel", get_or_create_channel),
        patch("app.discovery.runner.latest_channel_snapshot", latest_channel_snapshot),
        patch("app.discovery.runner.insert_channel_version", insert_channel_version),
        patch("app.discovery.runner.insert_change_log", insert_change_log),
        patch("app.discovery.runner.insert_evidence", lambda **_: None),
        patch("app.discovery.runner.upsert_source", lambda *a, **k: 1),
        patch("app.discovery.runner.create_survey_run", lambda config: 1),
        patch("app.discovery.runner.finish_survey_run", lambda *a, **k: None),
    ]
    return patchers  # noqa: RET504


def test_segunda_corrida_sin_cambios_no_agrega_versiones() -> None:
    mem = MemoryRepo()
    fetcher = FixtureFetcher(PAGES, EXTRACTIONS / "url_map.json")
    extractor = DeterministicExtractor(EXTRACTIONS)
    deps = SurveyDeps(fetcher=fetcher, extractor=extractor, budget=RunBudget(10, 1000))
    sources_path = FIXTURES / "sources_single.yaml"

    patchers = _patch_repository(mem)
    for p in patchers:
        p.start()
    try:
        run_survey(country="uy", deps=deps, sources_path=sources_path)
        versions_after_first = len(mem.cp_versions) + len(mem.ch_versions)
        run_survey(country="uy", deps=deps, sources_path=sources_path)
        versions_after_second = len(mem.cp_versions) + len(mem.ch_versions)
        assert versions_after_second == versions_after_first
    finally:
        for p in patchers:
            p.stop()


def test_cambio_entre_corridas_genera_change_log() -> None:
    mem = MemoryRepo()
    extractor = DeterministicExtractor(EXTRACTIONS)
    deps = SurveyDeps(
        fetcher=FixtureFetcher(PAGES, EXTRACTIONS / "url_map.json"),
        extractor=extractor,
        budget=RunBudget(10, 1000),
    )

    only_v1 = FIXTURES / "sources_v1.yaml"
    only_v1.write_text(
        """sources:
  - id: test-v1
    country: UY
    kind: evidence
    url: https://fixture.local/uy-bank
    notes: v1
""",
        encoding="utf-8",
    )
    only_v2 = FIXTURES / "sources_v2.yaml"
    only_v2.write_text(
        """sources:
  - id: test-v2
    country: UY
    kind: evidence
    url: https://fixture.local/uy-bank-v2
    notes: v2
""",
        encoding="utf-8",
    )

    patchers = _patch_repository(mem)
    for p in patchers:
        p.start()
    try:
        run_survey(country="uy", deps=deps, sources_path=only_v1)
        changes_first = len(mem.changes)
        run_survey(country="uy", deps=deps, sources_path=only_v2)
        assert len(mem.changes) > changes_first
        assert any(c["change_type"] in {"added", "modified"} for c in mem.changes)
    finally:
        for p in patchers:
            p.stop()
        only_v1.unlink(missing_ok=True)
        only_v2.unlink(missing_ok=True)


class _TokenHeavyExtractor(Extractor):
    def __init__(self, inner: Extractor, cost: int) -> None:
        self.inner = inner
        self.cost = cost

    def extract(
        self,
        source_url: str,
        page_text: str,
        *,
        source_kind: str = "evidence",
    ) -> tuple[ExtractionResult, int]:
        result, _ = self.inner.extract(source_url, page_text, source_kind=source_kind)
        return result, self.cost


def test_corrida_corta_por_max_tokens_per_run(caplog: pytest.LogCaptureFixture) -> None:
    mem = MemoryRepo()
    inner = DeterministicExtractor(EXTRACTIONS)
    heavy = _TokenHeavyExtractor(inner, cost=500)
    deps = SurveyDeps(
        fetcher=FixtureFetcher(PAGES, EXTRACTIONS / "url_map.json"),
        extractor=heavy,
        budget=RunBudget(max_pages=10, max_tokens=100),
    )
    patchers = _patch_repository(mem)
    for p in patchers:
        p.start()
    try:
        with caplog.at_level(logging.WARNING, logger="app.discovery.runner"):
            run_survey(country="uy", deps=deps, sources_path=FIXTURES / "sources_single.yaml")
        assert any("tope de tokens" in rec.message for rec in caplog.records)
    finally:
        for p in patchers:
            p.stop()


def test_robots_ilegible_bloquea_host(tmp_path: Path) -> None:
    fetcher = PoliteFetcher(user_agent="IntegrationMapper-test", cache_dir=tmp_path, min_interval_s=0.0)
    fetcher._host_robots["https://example.com"] = _HostRobots("unreadable")
    assert fetcher.robots_allows("https://example.com/recurso") is False
    with pytest.raises(FetchRejected, match="ilegible"):
        fetcher.fetch("https://example.com/recurso", use_cache=False)