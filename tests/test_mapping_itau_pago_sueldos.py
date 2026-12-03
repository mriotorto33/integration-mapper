"""Mapeo Itaú Uruguay Pago de Sueldos (formato upload 94 posiciones)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from app.integration.mapping import load_and_normalize, load_mapping_yaml

ROOT = Path(__file__).resolve().parents[1]
ITAU_MAPPING = ROOT / "integrations" / "sftp" / "itau_uruguay_pago_sueldos" / "mapping.yaml"
ITAU_TXT = (
    ROOT / "integrations" / "sftp" / "itau_uruguay_pago_sueldos" / "testdata" / "itau_pago_sueldos_ejemplo.txt"
)


def _itau_upload_line(
    *,
    cuenta_debitar: str = "1234567",
    referencia: str = "REF000000001",
    cuenta_acreditar: str = "9876543",
    moneda: str = "URGP",
    monto: str,
    fecha: str = "01JAN25",
    oficina: str = "01",
) -> str:
    """Línea sintética de 94 posiciones (layout Diseño Clásico)."""
    monto15 = monto.zfill(15)[-15:]
    line = (
        f"{cuenta_debitar:<7}"[:7]
        + "8888"
        + "2"
        + (" " * 7)
        + f"{referencia:<12}"[:12]
        + (" " * 28)
        + f"{cuenta_acreditar:<7}"[:7]
        + f"{moneda:<4}"[:4]
        + monto15
        + f"{fecha:<7}"[:7]
        + f"{oficina:<2}"[:2]
    )
    assert len(line) == 94
    return line


def test_itau_mapping_metadata_yaml() -> None:
    spec = load_mapping_yaml(ITAU_MAPPING)
    assert spec.ejemplo_ilustrativo is False
    assert spec.origen == "itau_uruguay_formato_upload"
    assert spec.line_length == 94
    assert spec.record_type.length == 0
    assert any(c.valor == "Pago de sueldos" and c.nota == "supuesto" for c in spec.constantes)
    assert spec.fuente is not None
    assert spec.fuente.fuente_id == "uy-itau-formato-upload"
    assert len(spec.fuente.citas) >= 4


def test_itau_pago_sueldos_normalizacion() -> None:
    result = load_and_normalize(ITAU_TXT, ITAU_MAPPING)
    assert len(result.invalid) == 2
    reasons = " ".join(r.reason.lower() for r in result.invalid)
    assert "largo" in reasons
    assert "moneda" in reasons
    assert len(result.transactions) == 3

    for txn in result.transactions:
        assert not any(k.startswith("_") for k in txn.metadata)

    by_ref = {t.referencia: t for t in result.transactions}

    uyu = by_ref["REFUYU000001"]
    assert uyu.fecha == date(2025, 3, 7)
    assert uyu.moneda == "UYU"
    assert uyu.debe == Decimal("1234.56")
    assert uyu.haber is None
    assert uyu.concepto == "Pago de sueldos"
    assert uyu.tipo_transaccion == "pago_sueldos"
    assert uyu.cuenta == "1234567"
    assert uyu.origen == "itau_uruguay_formato_upload"
    assert len(uyu.descripcion_original or "") == 94
    assert uyu.metadata.get("cuenta_acreditar") == "9876543"
    assert uyu.metadata.get("aplicativo") == "8888"
    assert uyu.metadata.get("oficina") == "01"

    usd = by_ref["REFUSD000002"]
    assert usd.fecha == date(2024, 12, 15)
    assert usd.moneda == "USD"
    assert usd.debe == Decimal("50000.15")

    minor = by_ref["REFMIN000003"]
    assert minor.fecha == date(2025, 1, 10)
    assert minor.debe == Decimal("0.01")


@pytest.mark.parametrize(
    ("monto_campo", "debe_esperado", "referencia"),
    [
        ("000000000425100", Decimal("4251.00"), "PDFMON425100"),
        ("000000078954112", Decimal("789541.12"), "PDFMON895412"),
        ("000000008998790", Decimal("89987.90"), "PDFMON899879"),
    ],
)
def test_itau_montos_ejemplos_pdf(
    tmp_path: Path,
    monto_campo: str,
    debe_esperado: Decimal,
    referencia: str,
) -> None:
    """Montos citados en el manual (15 dígitos, 2 decimales implícitos)."""
    path = tmp_path / "itau_montos_pdf.txt"
    path.write_text(
        _itau_upload_line(monto=monto_campo, referencia=referencia) + "\n",
        encoding="latin-1",
    )
    result = load_and_normalize(path, ITAU_MAPPING)
    assert len(result.invalid) == 0
    assert len(result.transactions) == 1
    txn = result.transactions[0]
    assert txn.debe == debe_esperado
    assert txn.haber is None
    assert not any(k.startswith("_") for k in txn.metadata)