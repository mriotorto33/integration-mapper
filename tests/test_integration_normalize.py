from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from app.integration.target_schema import TransactionIn
from app.integration.normalize import (
    assign_id_externo,
    deduplicate_by_id_externo,
    importe_a_debe_haber,
    normalize_lote,
    normalize_movimiento,
    parse_fecha,
    parse_importe,
    parse_moneda,
    stable_id_externo,
)


def test_parse_fecha_formatos() -> None:
    assert parse_fecha("18/11/2025") == date(2025, 11, 18)
    assert parse_fecha("2025-11-18") == date(2025, 11, 18)
    assert parse_fecha("19-NOV-25") == date(2025, 11, 19)
    assert parse_fecha("251118") == date(2025, 11, 18)
    assert parse_fecha("2025-11-18T14:22:00") == date(2025, 11, 18)


def test_parse_importe_separadores() -> None:
    assert parse_importe("1.234,56") == Decimal("1234.56")
    assert parse_importe("1,234.56") == Decimal("1234.56")
    assert parse_importe("150075") == Decimal("1500.75")
    assert parse_importe("-890,50") == Decimal("-890.50")


def test_parse_moneda() -> None:
    assert parse_moneda("UYU") == "UYU"
    assert parse_moneda(484) == "MXN"
    assert parse_moneda("840") == "USD"


def test_importe_a_debe_haber_por_signo_y_palabras() -> None:
    debe, haber = importe_a_debe_haber(Decimal("-100"), convencion_signo="normal")
    assert debe == Decimal("100")
    assert haber is None
    debe, haber = importe_a_debe_haber(Decimal("50"), tipo="1", convencion_signo="normal")
    assert debe == Decimal("50")
    debe, haber = importe_a_debe_haber(Decimal("50"), tipo="abono", convencion_signo="normal")
    assert haber == Decimal("50")
    debe, haber = importe_a_debe_haber(Decimal("50"), tipo="crédito", convencion_signo="normal")
    assert haber == Decimal("50")


def test_convencion_invertida_solo_afecta_signo() -> None:
    debe, haber = importe_a_debe_haber(Decimal("100"), convencion_signo="invertida")
    assert debe == Decimal("100")
    assert haber is None
    debe, haber = importe_a_debe_haber(Decimal("100"), tipo="cargo", convencion_signo="invertida")
    assert debe == Decimal("100")
    assert haber is None


def test_descripcion_original_sin_limpiar() -> None:
    txn = normalize_movimiento(
        {"descripcion": "  cobro SPEI  ", "fecha": "2025-11-18", "importe": "10", "tipo": "1", "moneda": "MXN"},
        cuenta="c",
        origen="o",
    )
    assert txn.descripcion_original == "  cobro SPEI  "
    assert txn.concepto == "cobro SPEI"


def test_aspel_cargo_queda_en_debe() -> None:
    txn = normalize_movimiento(
        {
            "fecha": "18/11/2025",
            "concepto": "Factura cliente 1203",
            "importe": "890,50",
            "tipo_movimiento": "cargo",
            "moneda": "MXN",
        },
        cuenta="MX-ASPEL-SAE",
        origen="aspel|db",
        convencion_signo="invertida",
    )
    assert txn.debe == Decimal("890.50")
    assert txn.haber is None


def test_transaction_rechaza_debe_y_haber() -> None:
    with pytest.raises(ValueError, match="a la vez"):
        TransactionIn(
            fecha=date.today(),
            concepto="x",
            moneda="UYU",
            debe=Decimal("1"),
            haber=Decimal("2"),
            id_externo="a",
        )


def test_stable_id_y_repeticion() -> None:
    base = stable_id_externo(
        fecha=date(2025, 1, 1),
        cuenta="c",
        concepto="pago",
        referencia=None,
        debe=Decimal("10"),
        haber=None,
        moneda="UYU",
    )
    assert len(base) == 24
    rep = stable_id_externo(
        fecha=date(2025, 1, 1),
        cuenta="c",
        concepto="pago",
        referencia=None,
        debe=Decimal("10"),
        haber=None,
        moneda="UYU",
        repetition=1,
    )
    assert rep.endswith("-1")


def test_assign_id_externo_repite_en_lote() -> None:
    txn = TransactionIn(
        fecha=date(2025, 11, 1),
        concepto="dup",
        moneda="UYU",
        debe=Decimal("1"),
        id_externo=stable_id_externo(
            fecha=date(2025, 11, 1),
            cuenta="x",
            concepto="dup",
            referencia=None,
            debe=Decimal("1"),
            haber=None,
            moneda="UYU",
        ),
        cuenta="x",
    )
    pair = assign_id_externo([txn, txn.model_copy()])
    assert pair[0].id_externo != pair[1].id_externo


def test_deduplicate_by_id_externo() -> None:
    a = TransactionIn(
        fecha=date(2025, 1, 1),
        concepto="a",
        moneda="UYU",
        debe=Decimal("1"),
        id_externo="dup",
    )
    b = a.model_copy()
    kept, ignored = deduplicate_by_id_externo([a, b])
    assert len(kept) == 1
    assert ignored == ["dup"]


def test_normalize_movimiento_mezcla_campos() -> None:
    txn = normalize_movimiento(
        {
            "date": "2025-11-18",
            "description": "Mixto",
            "amount": "1,234.56",
            "currency": 840,
            "fecha_valor": "251119",
        },
        cuenta="MX-01",
        origen="test|api",
    )
    assert txn.fecha == date(2025, 11, 18)
    assert txn.fecha_valor == date(2025, 11, 19)
    assert txn.haber == Decimal("1234.56")
    assert txn.moneda == "USD"
    assert isinstance(txn.debe, (Decimal, type(None)))
    assert isinstance(txn.haber, Decimal)


def test_normalize_lote_deduplica() -> None:
    raw = {
        "fecha": "18/11/2025",
        "concepto": "igual",
        "importe": "10",
        "tipo": "1",
        "moneda": "UYU",
        "id_externo": "fijo-1",
    }
    lote = normalize_lote([raw, dict(raw)], cuenta="c", origen="o")
    assert len(lote) == 1