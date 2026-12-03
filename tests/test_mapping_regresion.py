"""Regresión de salida normalizada (baseline = git HEAD sin cambios Itaú).

Valores esperados generados con `git stash` sobre mapping.py/normalize.py;
no derivar del código en la rama de trabajo.
"""

from __future__ import annotations

import sqlite3
from datetime import date
from decimal import Decimal
from pathlib import Path

from app.integration.mapping import load_and_normalize, load_and_normalize_database

ROOT = Path(__file__).resolve().parents[1]

BBVA_MAPPING = ROOT / "integrations" / "sftp" / "bbva" / "mapping.yaml"
BBVA_TXT = ROOT / "integrations" / "sftp" / "bbva" / "testdata" / "sftp_bbva_ejemplo.txt"

BCU_MAPPING = ROOT / "integrations" / "email" / "bcu" / "mapping.yaml"
BCU_CSV = ROOT / "integrations" / "email" / "bcu" / "testdata" / "email_bcu_ejemplo.csv"

ASPEL_MAPPING = ROOT / "integrations" / "db" / "aspel" / "mapping.yaml"
ASPEL_SQL = ROOT / "integrations" / "db" / "aspel" / "testdata" / "aspel_ejemplo.sql"
ASPEL_PARAMS = {"desde": "01/06/2025", "hasta": "30/06/2025"}

RowExpect = tuple[
    str | None,  # descripcion_original
    str | None,  # cuenta
    str,  # id_externo
    Decimal | None,  # debe
    Decimal | None,  # haber
    date,  # fecha
    str,  # moneda
]


def _assert_rows(actual_transactions: list, expected: list[RowExpect], label: str) -> None:
    assert len(actual_transactions) == len(expected), f"{label}: cantidad de filas"
    for i, (txn, row) in enumerate(zip(actual_transactions, expected, strict=True)):
        (
            descripcion_original,
            cuenta,
            id_externo,
            debe,
            haber,
            fecha,
            moneda,
        ) = row
        prefix = f"{label} fila {i} ({id_externo})"
        assert txn.descripcion_original == descripcion_original, prefix
        assert txn.cuenta == cuenta, prefix
        assert txn.id_externo == id_externo, prefix
        assert txn.debe == debe, prefix
        assert txn.haber == haber, prefix
        assert txn.fecha == fecha, prefix
        assert txn.moneda == moneda, prefix


# --- baseline HEAD (stash temporal 2026-11-20) ---

BBVA_EXPECTED: list[RowExpect] = [
    (
        "Pago servicios complemento de concepto del movimiento anterior",
        "bbva-sftp-ilustrativo",
        "MOV0000000000000001",
        Decimal("1234.56"),
        None,
        date(2025, 6, 1),
        "MXN",
    ),
    (
        "Transferencia",
        "bbva-sftp-ilustrativo",
        "MOV0000000000000002",
        None,
        Decimal("500"),
        date(2025, 6, 2),
        "MXN",
    ),
]

BCU_EXPECTED: list[RowExpect] = [
    (
        "Pago servicios",
        "bcu-correo-ilustrativo",
        "MOV-001",
        Decimal("1234.56"),
        None,
        date(2025, 6, 1),
        "UYU",
    ),
    (
        "Transferencia recibida",
        "bcu-correo-ilustrativo",
        "MOV-002",
        None,
        Decimal("500.00"),
        date(2025, 6, 2),
        "UYU",
    ),
    (
        "Comisión mantenimiento",
        "bcu-correo-ilustrativo",
        "MOV-003",
        Decimal("45.30"),
        None,
        date(2025, 6, 3),
        "UYU",
    ),
    (
        "Depósito efectivo",
        "bcu-correo-ilustrativo",
        "MOV-004",
        None,
        Decimal("2000.00"),
        date(2025, 6, 4),
        "UYU",
    ),
    (
        "Débito automático",
        "bcu-correo-ilustrativo",
        "MOV-005",
        Decimal("320.15"),
        None,
        date(2025, 6, 5),
        "UYU",
    ),
]

ASPEL_EXPECTED: list[RowExpect] = [
    (
        "Comercializadora Norte SA",
        "MX-ASPEL-SAE",
        "FAC-001",
        None,
        Decimal("1234.56"),
        date(2025, 6, 1),
        "MXN",
    ),
    (
        "Servicios del Centro",
        "MX-ASPEL-SAE",
        "FAC-002",
        None,
        Decimal("500.00"),
        date(2025, 6, 2),
        "MXN",
    ),
    (
        "Proveedor Sur",
        "MX-ASPEL-SAE",
        "FAC-003",
        None,
        Decimal("45.30"),
        date(2025, 6, 3),
        "MXN",
    ),
    (
        "Distribuidora Pacífico",
        "MX-ASPEL-SAE",
        "FAC-004",
        None,
        Decimal("2000.00"),
        date(2025, 6, 4),
        "MXN",
    ),
    (
        "Mayoreo Express",
        "MX-ASPEL-SAE",
        "FAC-005",
        None,
        Decimal("320.15"),
        date(2025, 6, 5),
        "MXN",
    ),
]


def test_regresion_bbva_sftp_fixed_width() -> None:
    result = load_and_normalize(BBVA_TXT, BBVA_MAPPING)
    assert len(result.invalid) == 2
    _assert_rows(result.transactions, BBVA_EXPECTED, "bbva")


def test_regresion_bcu_email_csv() -> None:
    result = load_and_normalize(BCU_CSV, BCU_MAPPING)
    assert len(result.invalid) == 2
    assert result.duplicates_ignored == 1
    _assert_rows(result.transactions, BCU_EXPECTED, "bcu")


def test_regresion_aspel_database() -> None:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(ASPEL_SQL.read_text(encoding="utf-8"))
    try:
        result = load_and_normalize_database(conn, ASPEL_MAPPING, ASPEL_PARAMS)
    finally:
        conn.close()
    assert len(result.invalid) == 2
    assert result.duplicates_ignored == 1
    _assert_rows(result.transactions, ASPEL_EXPECTED, "aspel")