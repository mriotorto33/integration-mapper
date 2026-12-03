from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from app.config import reset_settings_cache
from app.integration.api_spec import DESCONOCIDO
from app.integration.api_spec_display import format_api_spec_table
from app.integration.api_spec_extract import API_SPEC_PROMPT_VERSION, draft_from_fixture
from app.integration.api_spec_validate import validate_api_spec_draft
from app.integration.extract_api_spec.__main__ import main
from app.integration.show_api_spec.__main__ import main as show_main

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "integration"
FINTOC_URL = "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"
SOURCE_ID = "mx-fintoc-movements-v1"


@pytest.fixture(autouse=True)
def _offline(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DISCOVERY_OFFLINE", "true")
    reset_settings_cache()


def _page() -> str:
    return (FIXTURES / f"{SOURCE_ID}.txt").read_text(encoding="utf-8")


def test_fintoc_fixture_parametros_y_campos_respuesta() -> None:
    draft = draft_from_fixture((FIXTURES / f"{SOURCE_ID}.json").read_text(encoding="utf-8"))
    spec = validate_api_spec_draft(
        draft,
        pages={FINTOC_URL: _page()},
        source_ids=[SOURCE_ID],
        source_urls=[FINTOC_URL],
    )
    assert spec.base_url.value == "https://api.fintoc.com"
    ep = spec.endpoints[0]
    assert ep.path == "/v1/accounts/{id}/movements"
    assert ep.parametros[0].nombre == "link_token"
    assert ep.campos_respuesta[0].nombre == "id"
    assert len(spec.pagination.items) == 2
    assert len(spec.error_handling.items) == 5
    assert spec.idempotency.value == DESCONOCIDO


def test_paginacion_una_afirmacion_sin_cita_queda_fuera() -> None:
    draft = draft_from_fixture((FIXTURES / f"{SOURCE_ID}.json").read_text(encoding="utf-8"))
    spec = validate_api_spec_draft(
        draft,
        pages={FINTOC_URL: _page()},
        source_ids=[SOURCE_ID],
        source_urls=[FINTOC_URL],
    )
    values = {i.value for i in spec.error_handling.items}
    assert "Inventado sin cita" not in values


def test_tabla_incluye_citas_por_linea() -> None:
    draft = draft_from_fixture((FIXTURES / f"{SOURCE_ID}.json").read_text(encoding="utf-8"))
    spec = validate_api_spec_draft(
        draft,
        pages={FINTOC_URL: _page()},
        source_ids=[SOURCE_ID],
        source_urls=[FINTOC_URL],
    )
    table = format_api_spec_table(spec)
    assert "parámetro" in table
    assert "link_token" in table
    assert "amount (integer)" in table
    assert "paginación" in table


def test_prompt_version_v2() -> None:
    assert API_SPEC_PROMPT_VERSION == "2026-11-19-v2"


def test_extract_y_show_e2e_fintoc(capsys: pytest.CaptureFixture[str]) -> None:
    spec = validate_api_spec_draft(
        draft_from_fixture((FIXTURES / f"{SOURCE_ID}.json").read_text(encoding="utf-8")),
        pages={FINTOC_URL: _page()},
        source_ids=[SOURCE_ID],
        source_urls=[FINTOC_URL],
    )
    with (
        patch("app.integration.extract_api_spec.__main__.get_pool", lambda _s: None),
        patch("app.integration.extract_api_spec.__main__.close_pool", lambda: None),
        patch("app.integration.extract_api_spec.runner.insert_api_spec"),
        patch(
            "app.integration.show_api_spec.__main__.load_latest_api_spec",
            return_value=(spec, 1),
        ),
        patch("app.integration.show_api_spec.__main__.get_pool", lambda _s: None),
        patch("app.integration.show_api_spec.__main__.close_pool", lambda: None),
    ):
        code = main(["--source-ids", SOURCE_ID])
        out_extract = capsys.readouterr().out
        assert code == 0
        assert "mx-fintoc-movements-v1" in out_extract
        assert "DISCOVERY_OFFLINE" in out_extract

        code_show = show_main(["--source-id", SOURCE_ID])
        out_show = capsys.readouterr().out
        assert code_show == 0
        assert "Versión: 1" in out_show
        assert "endpoint" in out_show.lower() or "GET" in out_show