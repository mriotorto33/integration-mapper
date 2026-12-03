"""Tests del generador de guía y cliente API (offline)."""

from __future__ import annotations

import compileall
import importlib.util
import sys
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest

from app.integration.fintoc_mapping import movement_to_transaction
from app.integration.generate_api import (
    api_slug,
    build_client_python,
    build_guide_markdown,
    cli_main,
    load_spec_from_fixture,
    write_generated_files,
)
from app.integration.minor_units import minor_unit_to_decimal
from app.integration.normalize import importe_a_debe_haber

SOURCE_ID = "mx-fintoc-movements-v1"
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "integration"
REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _offline(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DISCOVERY_OFFLINE", "true")


def test_minor_unit_conversion() -> None:
    assert minor_unit_to_decimal(123456, "MXN") == Decimal("1234.56")
    assert minor_unit_to_decimal(123456, "CLP") == Decimal("123456")
    assert minor_unit_to_decimal(100, "USD") == Decimal("1.00")


def test_sign_normalization() -> None:
    mov = {
        "id": "mov-1",
        "amount": -5000,
        "currency": "MXN",
        "description": "cargo",
        "transaction_date": "2025-06-01",
        "post_date": "2025-06-02",
    }
    tx = movement_to_transaction(mov, cuenta="cuenta-test")
    assert tx.debe == Decimal("50.00")
    assert tx.haber is None
    assert tx.origen == "fintoc|api"

    pos = dict(mov, amount=2500)
    tx2 = movement_to_transaction(pos, cuenta="cuenta-test")
    debe, haber = importe_a_debe_haber(Decimal("25.00"), convencion_signo="normal")
    assert tx2.haber == haber
    assert tx2.debe == debe


def test_guide_contains_mapping_and_assumptions() -> None:
    spec, _ = load_spec_from_fixture(SOURCE_ID)
    guide = build_guide_markdown(spec, source_id=SOURCE_ID)
    assert "Mapeo a las 16 columnas" in guide
    assert "FINTOC_ACCOUNT_ID" in guide
    assert 'rel="next"' in guide or "Link" in guide
    assert "X-Total-Count" in guide
    assert "fintoc|api" in guide


def _load_script_without_repo_on_path(script_path: Path) -> object:
    saved = list(sys.path)
    try:
        sys.path = [p for p in sys.path if Path(p).resolve() != REPO_ROOT]
        if str(script_path.parent) not in sys.path:
            sys.path.insert(0, str(script_path.parent))
        loader = importlib.util.spec_from_file_location("generated_fintoc_standalone", script_path)
        assert loader and loader.loader
        module = importlib.util.module_from_spec(loader)
        sys.modules[loader.name] = module
        loader.loader.exec_module(module)
        return module
    finally:
        sys.path = saved


def test_generated_client_compiles_and_is_self_contained(tmp_path: Path) -> None:
    spec, _ = load_spec_from_fixture(SOURCE_ID)
    client_src = build_client_python(spec, source_id=SOURCE_ID)
    assert "app.integration" not in client_src
    assert "FINTOC_SECRET_KEY" in client_src
    assert "parse_link_next" in client_src
    client_path = tmp_path / "client.py"
    client_path.write_text(client_src, encoding="utf-8")
    assert compileall.compile_file(str(client_path), quiet=1)
    module = _load_script_without_repo_on_path(client_path)
    assert module.SLUG == api_slug(SOURCE_ID)
    assert module.BASE_URL == "https://api.fintoc.com"


def test_standalone_generated_client_against_mock_fintoc(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    spec, _ = load_spec_from_fixture(SOURCE_ID)
    client_path = tmp_path / "fintoc_sync.py"
    client_path.write_text(build_client_python(spec, source_id=SOURCE_ID), encoding="utf-8")
    module = _load_script_without_repo_on_path(client_path)

    state = {"n": 0}

    def fintoc_handler(request: httpx.Request) -> httpx.Response:
        state["n"] += 1
        if state["n"] == 1:
            assert request.url.params["link_token"] == "lnk_test"
            return httpx.Response(
                200,
                json=[{"id": "m1", "amount": 100, "currency": "MXN", "description": "a", "post_date": "2025-06-01"}],
                headers={
                    "Link": '<https://api.fintoc.com/v1/accounts/acc_1/movements?page=2>; rel="next"',
                    "X-Total-Count": "2",
                },
            )
        assert "page=2" in str(request.url)
        return httpx.Response(
            200,
            json=[{"id": "m2", "amount": 200, "currency": "MXN", "description": "b", "post_date": "2025-06-02"}],
            headers={"X-Total-Count": "2"},
        )

    def target_api_handler(request: httpx.Request) -> httpx.Response:
        import json

        assert request.method == "POST"
        assert request.url.path.endswith("/api/transacciones")
        payload = json.loads(request.content)
        assert len(payload) == 2
        assert {row["id_externo"] for row in payload} == {"m1", "m2"}
        return httpx.Response(201, json={"aceptados": 2, "rechazados": [], "ignorados": 0})

    client_calls = {"n": 0}
    real_httpx_client = httpx.Client

    def client_factory(*_args: object, **_kwargs: object) -> httpx.Client:
        client_calls["n"] += 1
        if client_calls["n"] == 1:
            return real_httpx_client(
                transport=httpx.MockTransport(fintoc_handler),
                base_url=module.BASE_URL,
            )
        return real_httpx_client(
            transport=httpx.MockTransport(target_api_handler),
            base_url="http://testserver",
        )

    monkeypatch.setenv("FINTOC_SECRET_KEY", "sk_test")
    monkeypatch.setenv("FINTOC_LINK_TOKEN", "lnk_test")
    monkeypatch.setenv("FINTOC_ACCOUNT_ID", "acc_1")
    monkeypatch.setenv("TARGET_API_URL", "http://testserver")
    monkeypatch.setattr(module.httpx, "Client", client_factory)

    result = module.run_fintoc_sync(module.CONFIG)
    assert result["aceptados"] == 2
    assert result["ignorados"] == 0


def test_cli_dry_run_prints_guide(capsys: pytest.CaptureFixture[str]) -> None:
    code = cli_main(["--source-id", SOURCE_ID, "--dry-run"])
    assert code == 0
    out = capsys.readouterr().out
    assert "# Guía de integración API" in out


def test_offline_skips_postgres_on_non_dry_run() -> None:
    """Con DISCOVERY_OFFLINE no debe llamar insert_integration_guide."""
    with patch("app.integration.integration_guides_repository.insert_integration_guide") as ins:
        with patch("app.integration.generate_api.write_generated_files") as wgf:
            wgf.return_value = (Path("guide.md"), Path("client.py"))
            code = cli_main(["--source-id", SOURCE_ID])
            assert code == 0
            ins.assert_not_called()


def test_write_generated_files(tmp_path: Path) -> None:
    spec, _ = load_spec_from_fixture(SOURCE_ID)
    g, c = build_guide_markdown(spec, source_id=SOURCE_ID), build_client_python(spec, source_id=SOURCE_ID)
    guide_path, client_path = write_generated_files(slug="fintoc", guide_markdown=g, client_python=c, root=tmp_path)
    assert guide_path.exists() and client_path.exists()