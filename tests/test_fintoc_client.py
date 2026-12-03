"""Tests del cliente Fintoc con servidor HTTP simulado (sin red ni PostgreSQL)."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import httpx
import pytest
from fastapi.testclient import TestClient

from app.integration.fintoc_client import (
    FintocClientConfig,
    iter_movements,
    movements_to_transactions,
    parse_link_next,
    resolve_movements_path,
)
from app.integration.fintoc_mapping import (
    FintocAuthError,
    FintocBadRequestError,
    FintocForbiddenError,
    FintocNotFoundError,
    FintocPaymentRequiredError,
)
from app.mock_source import app as mock_app
from app.mock_source import reset_store

_REAL_HTTPX_CLIENT = httpx.Client


def _config() -> FintocClientConfig:
    return FintocClientConfig(
        base_url="https://api.fintoc.com",
        movements_path="/v1/accounts/{id}/movements",
        cuenta="cuenta-test",
    )


@contextmanager
def _mock_fintoc_transport(handler: Callable[[httpx.Request], httpx.Response]):
    transport = httpx.MockTransport(handler)

    def client_factory(*_args: object, **_kwargs: object) -> httpx.Client:
        return _REAL_HTTPX_CLIENT(transport=transport, base_url="https://api.fintoc.com")

    with patch("app.integration.fintoc_client.httpx.Client", side_effect=client_factory):
        yield


def test_resolve_movements_path() -> None:
    assert (
        resolve_movements_path("/v1/accounts/{id}/movements", "acc_123")
        == "/v1/accounts/acc_123/movements"
    )


def test_parse_link_next() -> None:
    header = '</v1/accounts/x/movements?page=2>; rel="next", </v1/accounts/x/movements>; rel="first"'
    assert parse_link_next(header) == "/v1/accounts/x/movements?page=2"
    header2 = '<https://api.fintoc.com/v1/accounts/x/movements?page=2>; rel="next"'
    assert parse_link_next(header2) == "https://api.fintoc.com/v1/accounts/x/movements?page=2"


def test_iter_movements_uses_link_token_and_link_header() -> None:
    state = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        state["n"] += 1
        if state["n"] == 1:
            assert request.url.params["link_token"] == "lnk_test"
            return httpx.Response(
                200,
                json=[{"id": "m1", "amount": 100, "currency": "MXN", "description": "a"}],
                headers={
                    "Link": '<https://api.fintoc.com/v1/accounts/acc_1/movements?page=2>; rel="next"',
                    "X-Total-Count": "2",
                },
            )
        assert "page=2" in str(request.url)
        return httpx.Response(
            200,
            json=[{"id": "m2", "amount": 200, "currency": "MXN", "description": "b"}],
            headers={"X-Total-Count": "2"},
        )

    requests: list[httpx.Request] = []

    def wrapped(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return handler(request)

    with _mock_fintoc_transport(wrapped):
        items = list(
            iter_movements(
                _config(),
                secret_key="sk_test",
                link_token="lnk_test",
                account_id="acc_1",
                since=date(2025, 1, 1),
                until=date(2025, 12, 31),
                per_page=300,
            )
        )
    assert [m["id"] for m in items] == ["m1", "m2"]
    assert requests[0].url.params["link_token"] == "lnk_test"


def test_pagination_sin_link_incrementa_page_hasta_vacia() -> None:
    pages: dict[int, list[dict[str, object]]] = {
        1: [{"id": "a", "amount": 1, "currency": "MXN"}, {"id": "b", "amount": 2, "currency": "MXN"}],
        2: [{"id": "c", "amount": 3, "currency": "MXN"}, {"id": "d", "amount": 4, "currency": "MXN"}],
        3: [],
    }
    seen_pages: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        page = int(request.url.params.get("page", "1"))
        per_page = int(request.url.params.get("per_page", "300"))
        seen_pages.append(page)
        assert request.url.params["link_token"] == "lnk_test"
        assert per_page == 2
        return httpx.Response(200, json=pages.get(page, []))

    with _mock_fintoc_transport(handler):
        items = list(
            iter_movements(
                _config(),
                secret_key="sk",
                link_token="lnk_test",
                account_id="acc_1",
                since=date(2025, 1, 1),
                until=date(2025, 1, 31),
                per_page=2,
            )
        )
    assert seen_pages == [1, 2, 3]
    assert [i["id"] for i in items] == ["a", "b", "c", "d"]


def test_x_total_count_evita_paginas_extra() -> None:
    calls: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        page = int(request.url.params.get("page", "1"))
        calls.append(page)
        if page == 1:
            return httpx.Response(
                200,
                json=[
                    {"id": "1", "amount": 10, "currency": "MXN"},
                    {"id": "2", "amount": 20, "currency": "MXN"},
                    {"id": "3", "amount": 30, "currency": "MXN"},
                ],
                headers={"X-Total-Count": "3"},
            )
        raise AssertionError(f"no debía pedir page={page}")

    with _mock_fintoc_transport(handler):
        items = list(
            iter_movements(
                _config(),
                secret_key="sk",
                link_token="lnk",
                account_id="x",
                since=date(2025, 1, 1),
                until=date(2025, 1, 31),
                per_page=10,
            )
        )
    assert calls == [1]
    assert len(items) == 3


def test_429_reintenta_con_retry_after() -> None:
    attempts: list[int] = []

    def handler(_request: httpx.Request) -> httpx.Response:
        attempts.append(1)
        if len(attempts) == 1:
            return httpx.Response(429, headers={"Retry-After": "3"})
        return httpx.Response(200, json=[])

    with (
        patch("app.integration.fintoc_client.time.sleep") as sleep_mock,
        _mock_fintoc_transport(handler),
    ):
        items = list(
            iter_movements(
                _config(),
                secret_key="sk",
                link_token="lnk",
                account_id="x",
                since=date(2025, 1, 1),
                until=date(2025, 1, 31),
            )
        )
    assert items == []
    assert len(attempts) == 2
    sleep_mock.assert_called_once_with(3.0)


def test_5xx_transitorio_reintenta_y_recupera() -> None:
    attempts: list[int] = []

    def handler(_request: httpx.Request) -> httpx.Response:
        attempts.append(1)
        if len(attempts) < 3:
            return httpx.Response(503)
        return httpx.Response(200, json=[{"id": "ok", "amount": 1, "currency": "MXN"}])

    with (
        patch("app.integration.fintoc_client.time.sleep"),
        _mock_fintoc_transport(handler),
    ):
        items = list(
            iter_movements(
                _config(),
                secret_key="sk",
                link_token="lnk",
                account_id="x",
                since=date(2025, 1, 1),
                until=date(2025, 1, 31),
            )
        )
    assert len(attempts) == 3
    assert items[0]["id"] == "ok"


@pytest.mark.parametrize(
    ("status", "exc"),
    [
        (401, FintocAuthError),
        (402, FintocPaymentRequiredError),
        (403, FintocForbiddenError),
        (404, FintocNotFoundError),
    ],
)
def test_errores_cliente_no_reintentan(status: int, exc: type[Exception]) -> None:
    attempts: list[int] = []

    def handler(_request: httpx.Request) -> httpx.Response:
        attempts.append(1)
        return httpx.Response(status)

    with _mock_fintoc_transport(handler):
        with pytest.raises(exc):
            list(
                iter_movements(
                    _config(),
                    secret_key="sk",
                    link_token="lnk",
                    account_id="x",
                    since=date(2025, 1, 1),
                    until=date(2025, 1, 31),
                )
            )
    assert len(attempts) == 1


def test_http_400_raises_sin_reintento() -> None:
    attempts: list[int] = []

    def handler(_request: httpx.Request) -> httpx.Response:
        attempts.append(1)
        return httpx.Response(400)

    with _mock_fintoc_transport(handler):
        with pytest.raises(FintocBadRequestError):
            list(
                iter_movements(
                    _config(),
                    secret_key="sk",
                    link_token="lnk",
                    account_id="x",
                    since=date(2025, 1, 1),
                    until=date(2025, 1, 31),
                )
            )
    assert len(attempts) == 1


@pytest.fixture
def mock_source_client() -> TestClient:
    reset_store()
    yield TestClient(mock_app)
    reset_store()


def test_movimientos_a_mock_source_debe_haber_por_signo(mock_source_client: TestClient) -> None:
    movements = [
        {
            "id": "mov-pos",
            "amount": 12_345,
            "currency": "MXN",
            "description": "ingreso",
            "post_date": "2025-03-01",
            "reference_id": None,
            "type": None,
        },
        {
            "id": "mov-neg",
            "amount": -9_900,
            "currency": "MXN",
            "description": "egreso",
            "post_date": "2025-03-02",
        },
    ]
    txs = movements_to_transactions(movements, cuenta="cuenta-test")
    assert txs[0].haber == Decimal("123.45")
    assert txs[0].debe is None
    assert txs[1].debe == Decimal("99.00")
    assert txs[1].haber is None

    payload = [t.model_dump(mode="json") for t in txs]
    response = mock_source_client.post("/api/transacciones", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["aceptados"] == 2
    assert body["ignorados"] == 0


def test_carga_duplicada_idempotente_en_mock(mock_source_client: TestClient) -> None:
    movements = [
        {"id": "dup-1", "amount": 1000, "currency": "MXN", "description": "x", "post_date": "2025-04-01"},
        {"id": "dup-2", "amount": -2000, "currency": "MXN", "description": "y", "post_date": "2025-04-02"},
    ]
    txs = movements_to_transactions(movements, cuenta="cuenta-test")
    payload = [t.model_dump(mode="json") for t in txs]

    first = mock_source_client.post("/api/transacciones", json=payload).json()
    assert first["aceptados"] == 2
    assert first["ignorados"] == 0

    second = mock_source_client.post("/api/transacciones", json=payload).json()
    assert second["aceptados"] == 0
    assert second["ignorados"] == 2
    assert mock_source_client.get("/api/transacciones").json()["count"] == 2