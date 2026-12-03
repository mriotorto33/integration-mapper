from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

from app.integration.api_spec import (
    DESCONOCIDO,
    ApiSpec,
    ApiSpecDraft,
    EvidencedAssertion,
    EvidencedAssertions,
    EvidencedField,
)
from app.integration.api_spec_display import format_api_spec_table
from app.integration.api_spec_extract import draft_from_fixture
from app.integration.api_spec_repository import api_spec_content_hash, insert_api_spec
from app.integration.api_spec_validate import validate_api_spec_draft
from app.integration.extract_api_spec.runner import (
    format_failed_summary,
    load_offline_sources,
)
from app.discovery.models import SourceEntry

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "integration"
URL = "https://pypi.org/project/prometeo/"
SOURCE_IDS = ["uy-prometeo-pypi"]


def _page() -> str:
    return (FIXTURES / "uy-prometeo-pypi.txt").read_text(encoding="utf-8")


def test_cita_inventada_queda_desconocida() -> None:
    draft = draft_from_fixture((FIXTURES / "uy-prometeo-pypi-invented.json").read_text(encoding="utf-8"))
    spec = validate_api_spec_draft(
        draft,
        pages={URL: _page()},
        source_ids=SOURCE_IDS,
        source_urls=[URL],
    )
    assert spec.authentication.value == DESCONOCIDO
    assert spec.authentication.quote is None


def test_campo_sin_evidencia_queda_desconocido() -> None:
    draft = ApiSpecDraft(
        authentication={
            "value": "algo",
            "quote": "Autenticación mediante API key en el header X-API-Key según la documentación.",
            "source_url": URL,
        },
        pagination=None,
    )
    spec = validate_api_spec_draft(
        draft,
        pages={URL: _page()},
        source_ids=SOURCE_IDS,
        source_urls=[URL],
    )
    assert spec.pagination.items[0].value == DESCONOCIDO


def test_fixture_valida_endpoints_con_cita() -> None:
    draft = draft_from_fixture((FIXTURES / "uy-prometeo-pypi.json").read_text(encoding="utf-8"))
    spec = validate_api_spec_draft(
        draft,
        pages={URL: _page()},
        source_ids=SOURCE_IDS,
        source_urls=[URL],
    )
    assert spec.endpoints[0].method == "GET"
    assert spec.endpoints[0].path == "/accounts"
    assert spec.authentication.value.startswith("API key")


def test_segunda_corrida_mismo_hash_no_inserta() -> None:
    spec = ApiSpec(
        source_ids=SOURCE_IDS,
        source_urls=[URL],
        extracted_at=datetime(2025, 1, 1, tzinfo=UTC),
        base_url=EvidencedField(value=DESCONOCIDO),
        authentication=EvidencedField(value="k", quote="q", source_url=URL),
        pagination=EvidencedAssertions(items=[EvidencedAssertion(value=DESCONOCIDO)]),
        rate_limits=EvidencedField(value=DESCONOCIDO),
        error_handling=EvidencedAssertions(items=[EvidencedAssertion(value=DESCONOCIDO)]),
        idempotency=EvidencedField(value=DESCONOCIDO),
    )
    h = api_spec_content_hash(spec)
    assert h == api_spec_content_hash(spec.model_copy())

    class _Cur:
        def execute(self, *_a, **_k) -> None:
            return None

        def fetchone(self):
            if self._mode == "exists":
                return {"x": 1}
            if self._mode == "version":
                return {"max_version": 1}
            return {"id": 99}

        def __init__(self) -> None:
            self._mode = "exists"

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return None

    class _Conn:
        def __init__(self) -> None:
            self.cur = _Cur()

        def cursor(self):
            return self.cur

        def commit(self) -> None:
            return None

    @contextmanager
    def _conn():
        yield _Conn()

    with patch("app.integration.api_spec_repository.connection", _conn):
        with patch("app.integration.api_spec_repository.spec_hash_exists", return_value=True):
            assert insert_api_spec(source_id="uy-prometeo-pypi", source_url=URL, spec=spec) is None


def test_fuente_caida_no_detiene_la_siguiente_offline(tmp_path: Path) -> None:
    good = SourceEntry.model_validate(
        {
            "id": "ok-source",
            "country": "MX",
            "kind": "evidence",
            "url": "https://example.com/ok",
            "notes": "x",
        }
    )
    bad = SourceEntry.model_validate(
        {
            "id": "missing-source",
            "country": "MX",
            "kind": "evidence",
            "url": "https://example.com/missing",
            "notes": "x",
        }
    )
    (tmp_path / "ok-source.txt").write_text("contenido de prueba", encoding="utf-8")
    loaded, failed = load_offline_sources([bad, good], tmp_path)
    assert len(loaded) == 1
    assert loaded[0].source_id == "ok-source"
    assert len(failed) == 1
    assert failed[0].source_id == "missing-source"
    summary = format_failed_summary(failed)
    assert "missing-source" in summary
    assert "fixture ausente" in summary