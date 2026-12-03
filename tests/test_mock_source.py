from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.mock_source import app as mock_app
from app.mock_source import reset_store


@pytest.fixture(autouse=True)
def _clear_mock_store() -> None:
    reset_store()
    yield
    reset_store()


@pytest.fixture
def client() -> TestClient:
    return TestClient(mock_app)


def _movimiento(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "fecha": date.today().isoformat(),
        "concepto": "Movimiento prueba",
        "moneda": "UYU",
        "debe": "100.00",
        "id_externo": "ext-default",
    }
    base.update(overrides)
    return base


def test_post_lista_valida(client: TestClient) -> None:
    payload = [
        _movimiento(id_externo="mov-a", concepto="Uno"),
        _movimiento(id_externo="mov-b", concepto="Dos", debe=None, haber="50.00"),
    ]

    response = client.post("/api/transacciones", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["aceptados"] == 2
    assert body["rechazados"] == []
    assert body["ignorados"] == 0

    listing = client.get("/api/transacciones").json()
    assert listing["count"] == 2
    assert {item["id_externo"] for item in listing["items"]} == {"mov-a", "mov-b"}
    assert Decimal(listing["items"][0]["debe"]) == Decimal("100.00")


def test_post_elemento_invalido(client: TestClient) -> None:
    payload = [
        _movimiento(id_externo="ok-1"),
        {"fecha": date.today().isoformat(), "concepto": "Sin importes", "moneda": "UYU", "id_externo": "bad-1"},
    ]
    response = client.post("/api/transacciones", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["aceptados"] == 1
    assert len(body["rechazados"]) == 1
    assert body["rechazados"][0]["id_externo"] == "bad-1"
    assert "debe" in body["rechazados"][0]["motivo"].lower() or "haber" in body["rechazados"][0]["motivo"].lower()

    listing = client.get("/api/transacciones").json()
    assert listing["count"] == 1
    assert listing["items"][0]["id_externo"] == "ok-1"


def test_post_duplicado_id_externo(client: TestClient) -> None:
    dup = _movimiento(id_externo="dup-x", concepto="Primero")
    assert client.post("/api/transacciones", json=[dup]).status_code == 201

    segundo_lote = [
        _movimiento(id_externo="dup-x", concepto="Repetido en lote"),
        _movimiento(id_externo="dup-x", concepto="Otro repetido"),
        _movimiento(id_externo="nuevo-1", concepto="Nuevo"),
    ]
    response = client.post("/api/transacciones", json=segundo_lote)
    body = response.json()
    assert body["aceptados"] == 1
    assert body["ignorados"] == 2
    assert body["detalle_ignorados"][0]["id_externo"] == "dup-x"

    listing = client.get("/api/transacciones").json()
    assert listing["count"] == 2
    assert [i["id_externo"] for i in listing["items"]] == ["dup-x", "nuevo-1"]


def test_post_requiere_lista(client: TestClient) -> None:
    response = client.post("/api/transacciones", json=_movimiento(id_externo="solo"))
    assert response.status_code == 422