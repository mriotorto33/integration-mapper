"""Ejemplos de normalización (6 fuentes distintas)."""

from __future__ import annotations

import json
from typing import Any

from app.integration.normalize import normalize_movimiento


def _print_pair(label: str, raw: dict[str, Any], *, cuenta: str, origen: str, convencion: str = "normal") -> None:
    print(f"\n=== {label} ===")
    print("ANTES:", json.dumps(raw, ensure_ascii=False, indent=2))
    txn = normalize_movimiento(
        raw,
        cuenta=cuenta,
        convencion_signo=convencion,  # type: ignore[arg-type]
        origen=origen,
    )
    print("DESPUÉS:", txn.model_dump_json(indent=2))


def main() -> None:
    _print_pair(
        "BROU extracto (DD/MM/YYYY, coma decimal)",
        {
            "fecha": "18/11/2025",
            "concepto": "COMISION MANTENIMIENTO",
            "importe": "-1.234,56",
            "moneda": "UYU",
            "referencia": "OP-9981",
        },
        cuenta="UY-BROU-001",
        origen="brou|sftp",
    )
    _print_pair(
        "API ISO (fecha y importe US)",
        {
            "date": "2025-11-18",
            "description": "Wire transfer received",
            "amount": "1,234.56",
            "currency": "USD",
            "reference": "WT-77",
        },
        cuenta="MX-FINTOC-01",
        origen="fintoc|api",
    )
    _print_pair(
        "Banorte layout (AAMMDD, centavos implícitos)",
        {
            "fecha": "251118",
            "descripcion": "PAGO SPEI",
            "importe": "150075",
            "tipo": "2",
            "moneda_codigo": "484",
        },
        cuenta="MX-BANORTE-CC",
        origen="banorte|sftp",
    )
    _print_pair(
        "Citibank con fecha valor y hora",
        {
            "fecha_operacion": "2025-11-18T14:22:00",
            "fecha_valor": "19-NOV-25",
            "concepto": "Host to host file",
            "importe": "+5000.00",
            "moneda": "USD",
        },
        cuenta="UY-CITI-H2H",
        origen="citibank|sftp",
    )
    _print_pair(
        "ERP Aspel (cargo explícito → debe)",
        {
            "fecha": "18/11/2025",
            "concepto": "Factura cliente 1203",
            "importe": "890,50",
            "tipo_movimiento": "cargo",
            "moneda": "MXN",
        },
        cuenta="MX-ASPEL-SAE",
        origen="aspel|db",
    )
    _print_pair(
        "Alegra API (abono con clave 2)",
        {
            "fecha": "2025-11-18",
            "concepto": "Cobro POS",
            "monto": "3200.00",
            "tipo": "2",
            "currency": "MXN",
            "id_externo": "alegra-invoice-8831",
        },
        cuenta="MX-ALEGRA",
        origen="alegra|api",
    )


if __name__ == "__main__":
    main()