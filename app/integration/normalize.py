"""Funciones puras: fechas, importes, moneda, debe/haber e id_externo."""

from __future__ import annotations

import hashlib
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Literal, Mapping

from app.integration.target_schema import TransactionIn

SignConvention = Literal["normal", "invertida"]

_MONTHS: dict[str, int] = {
    "ene": 1,
    "feb": 2,
    "mar": 3,
    "abr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "ago": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dic": 12,
    "jan": 1,
    "apr": 4,
    "aug": 8,
    "dec": 12,
}

_NUMERIC_CURRENCY = {
    "484": "MXN",
    "840": "USD",
    "858": "UYU",
}

_CARGO_MARKERS = frozenset({"cargo", "debito", "débito", "1"})
_ABONO_MARKERS = frozenset({"abono", "credito", "crédito", "2"})


def _expand_two_digit_year(yy: int) -> int:
    return 2000 + yy if yy < 70 else 1900 + yy


def parse_fecha(value: str | date | datetime) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    text = str(value).strip()
    if not text:
        msg = "fecha vacía"
        raise ValueError(msg)
    if "T" in text:
        text = text.split("T", 1)[0]
    if " " in text:
        text = text.split(" ", 1)[0]

    iso = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if iso:
        return date(int(iso[1]), int(iso[2]), int(iso[3]))

    dmy = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})", text)
    if dmy:
        day, month, year_s = int(dmy[1]), int(dmy[2]), dmy[3]
        year = int(year_s) if len(year_s) == 4 else _expand_two_digit_year(int(year_s))
        return date(year, month, day)

    d_mon_y = re.fullmatch(r"(\d{1,2})[-/]([A-Za-z]{3})[-/](\d{2,4})", text, re.IGNORECASE)
    if d_mon_y:
        day = int(d_mon_y[1])
        month = _MONTHS.get(d_mon_y[2].lower())
        if month is None:
            msg = f"mes desconocido en fecha: {value}"
            raise ValueError(msg)
        year_s = d_mon_y[3]
        year = int(year_s) if len(year_s) == 4 else _expand_two_digit_year(int(year_s))
        return date(year, month, day)

    aammdd = re.fullmatch(r"(\d{6})", text)
    if aammdd:
        chunk = aammdd[1]
        yy, mm, dd = int(chunk[0:2]), int(chunk[2:4]), int(chunk[4:6])
        return date(_expand_two_digit_year(yy), mm, dd)

    msg = f"formato de fecha no reconocido: {value}"
    raise ValueError(msg)


def parse_importe(value: str | int | Decimal) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, int):
        return Decimal(value)

    raw = str(value).strip().replace(" ", "")
    if not raw:
        msg = "importe vacío"
        raise ValueError(msg)

    sign = 1
    if raw[0] in "+-":
        sign = -1 if raw[0] == "-" else 1
        raw = raw[1:]

    if "," in raw and "." in raw:
        if raw.rfind(",") > raw.rfind("."):
            normalized = raw.replace(".", "").replace(",", ".")
        else:
            normalized = raw.replace(",", "")
    elif "," in raw:
        left, right = raw.split(",", 1)
        if right.isdigit() and len(right) <= 2:
            normalized = f"{left.replace('.', '')}.{right}"
        else:
            normalized = raw.replace(",", "")
    elif "." in raw:
        left, right = raw.split(".", 1)
        if right.isdigit() and len(right) <= 2:
            normalized = raw
        else:
            normalized = raw.replace(".", "")
    elif re.fullmatch(r"\d+", raw):
        if len(raw) <= 2:
            normalized = f"0.{raw}"
        else:
            normalized = f"{raw[:-2]}.{raw[-2:]}"
    else:
        normalized = raw

    try:
        amount = Decimal(normalized)
    except InvalidOperation as exc:
        msg = f"importe inválido: {value}"
        raise ValueError(msg) from exc
    return sign * amount


def parse_moneda(value: str | int) -> str:
    key = str(value).strip().upper()
    if key in _NUMERIC_CURRENCY:
        return _NUMERIC_CURRENCY[key]
    if len(key) == 3 and key.isalpha():
        return key
    msg = f"moneda no reconocida: {value}"
    raise ValueError(msg)


def _normalize_tipo(tipo: str | None) -> str | None:
    if tipo is None:
        return None
    return tipo.strip().lower()


def importe_a_debe_haber(
    monto: Decimal,
    *,
    tipo: str | None = None,
    convencion_signo: SignConvention = "normal",
) -> tuple[Decimal | None, Decimal | None]:
    """Palabras/claves mapean literal; sin tipo, el signo define el lado (invertida solo ahí)."""
    abs_monto = abs(monto)
    if abs_monto == 0:
        return None, None

    lado: Literal["debe", "haber"] | None = None
    tipo_norm = _normalize_tipo(tipo)
    if tipo_norm is not None:
        if tipo_norm in _CARGO_MARKERS:
            lado = "debe"
        elif tipo_norm in _ABONO_MARKERS:
            lado = "haber"
        else:
            msg = f"tipo de movimiento no reconocido: {tipo}"
            raise ValueError(msg)
    else:
        if monto < 0:
            lado = "debe"
        else:
            lado = "haber"
        if convencion_signo == "invertida":
            lado = "haber" if lado == "debe" else "debe"

    if lado == "debe":
        return abs_monto, None
    return None, abs_monto


def stable_id_externo(
    *,
    fecha: date,
    cuenta: str | None,
    concepto: str,
    referencia: str | None,
    debe: Decimal | None,
    haber: Decimal | None,
    moneda: str,
    repetition: int = 0,
) -> str:
    payload = "|".join(
        [
            fecha.isoformat(),
            cuenta or "",
            concepto,
            referencia or "",
            str(debe) if debe is not None else "",
            str(haber) if haber is not None else "",
            moneda,
            str(repetition),
        ]
    )
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]
    return digest if repetition == 0 else f"{digest}-{repetition}"


def _row_identity(row: TransactionIn) -> str:
    return stable_id_externo(
        fecha=row.fecha,
        cuenta=row.cuenta,
        concepto=row.concepto,
        referencia=row.referencia,
        debe=row.debe,
        haber=row.haber,
        moneda=row.moneda,
        repetition=0,
    )


def assign_id_externo(rows: list[TransactionIn]) -> list[TransactionIn]:
    """Si varias filas comparten la misma clave, agrega índice de repetición al hash."""
    counts: dict[str, int] = {}
    out: list[TransactionIn] = []
    for row in rows:
        base = _row_identity(row)
        if row.id_externo != base:
            out.append(row)
            continue
        n = counts.get(base, 0)
        counts[base] = n + 1
        new_id = base if n == 0 else stable_id_externo(
            fecha=row.fecha,
            cuenta=row.cuenta,
            concepto=row.concepto,
            referencia=row.referencia,
            debe=row.debe,
            haber=row.haber,
            moneda=row.moneda,
            repetition=n,
        )
        out.append(row.model_copy(update={"id_externo": new_id}))
    return out


def deduplicate_by_id_externo(
    rows: list[TransactionIn],
) -> tuple[list[TransactionIn], list[str]]:
    seen: set[str] = set()
    kept: list[TransactionIn] = []
    ignored: list[str] = []
    for row in rows:
        if row.id_externo in seen:
            ignored.append(row.id_externo)
            continue
        seen.add(row.id_externo)
        kept.append(row)
    return kept, ignored


# Ancho fijo sin discriminador (Itaú upload): mapping.py setea esta clave en el raw.
TARGET_FW_SIN_DISCRIMINADOR_KEY = "_target_fixed_width_sin_discriminador"


def _first(raw: Mapping[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in raw and raw[key] not in (None, ""):
            return raw[key]
    return None


def _descripcion_desde_raw(raw: Mapping[str, Any]) -> tuple[str | None, str]:
    for key in ("concepto", "descripcion", "description"):
        if key in raw and raw[key] not in (None, ""):
            original = str(raw[key])
            return original, original.strip()
    return None, ""


def normalize_movimiento(
    raw: Mapping[str, Any],
    *,
    cuenta: str,
    convencion_signo: SignConvention = "normal",
    origen: str,
    contraparte: str | None = None,
) -> TransactionIn:
    descripcion_original, concepto = _descripcion_desde_raw(raw)
    if raw.get(TARGET_FW_SIN_DISCRIMINADOR_KEY):
        line_original = raw.get("descripcion_original")
        if line_original not in (None, ""):
            descripcion_original = str(line_original)
    if not concepto:
        msg = "falta concepto"
        raise ValueError(msg)

    fecha_raw = _first(raw, "fecha", "date", "fecha_operacion")
    fecha_val_raw = _first(raw, "fecha_valor", "fecha_val", "value_date")
    fecha = parse_fecha(str(fecha_raw))
    fecha_valor = parse_fecha(str(fecha_val_raw)) if fecha_val_raw is not None else None

    importe_raw = _first(raw, "importe", "monto", "amount")
    tipo = _first(raw, "tipo", "tipo_movimiento", "tipo_transaccion", "signo")
    debe_raw = _first(raw, "debe")
    haber_raw = _first(raw, "haber")

    if debe_raw is not None or haber_raw is not None:
        debe = parse_importe(debe_raw) if debe_raw is not None else None
        haber = parse_importe(haber_raw) if haber_raw is not None else None
        if debe is not None and haber is not None:
            msg = "raw no puede traer debe y haber a la vez"
            raise ValueError(msg)
    else:
        if importe_raw is None:
            msg = "falta importe o debe/haber"
            raise ValueError(msg)
        debe, haber = importe_a_debe_haber(
            parse_importe(importe_raw),
            tipo=str(tipo) if tipo is not None else None,
            convencion_signo=convencion_signo,
        )

    moneda_raw = _first(raw, "moneda", "currency", "moneda_codigo")
    if moneda_raw is None:
        msg = "falta moneda"
        raise ValueError(msg)
    moneda = parse_moneda(moneda_raw)

    saldo_raw = _first(raw, "saldo", "balance")
    saldo = parse_importe(saldo_raw) if saldo_raw is not None else None

    if raw.get(TARGET_FW_SIN_DISCRIMINADOR_KEY):
        cuenta_txn = str(_first(raw, "cuenta") or cuenta)
    else:
        cuenta_txn = cuenta

    id_raw = _first(raw, "id_externo", "id", "external_id")
    if id_raw is not None:
        id_externo = str(id_raw)
    else:
        id_externo = stable_id_externo(
            fecha=fecha,
            cuenta=cuenta_txn,
            concepto=concepto,
            referencia=str(_first(raw, "referencia", "reference") or ""),
            debe=debe,
            haber=haber,
            moneda=moneda,
        )

    txn = TransactionIn(
        fecha=fecha,
        concepto=concepto,
        referencia=_first(raw, "referencia", "reference"),
        cuenta=cuenta_txn,
        tipo_transaccion=str(tipo) if tipo is not None else None,
        debe=debe,
        haber=haber,
        moneda=moneda,
        fecha_valor=fecha_valor,
        contraparte=contraparte or _first(raw, "contraparte", "counterparty"),
        numero_documento=_first(raw, "numero_documento", "documento", "num_doc"),
        saldo=saldo,
        id_externo=id_externo,
        descripcion_original=descripcion_original,
        origen=origen,
        metadata=dict(raw.get("metadata") or {}),
    )
    return txn


def normalize_lote(
    rows: list[Mapping[str, Any]],
    *,
    cuenta: str,
    convencion_signo: SignConvention = "normal",
    origen: str,
    contraparte: str | None = None,
) -> list[TransactionIn]:
    parsed = [
        normalize_movimiento(
            row,
            cuenta=cuenta,
            convencion_signo=convencion_signo,
            origen=origen,
            contraparte=contraparte,
        )
        for row in rows
    ]
    with_ids = assign_id_externo(parsed)
    kept, _ignored = deduplicate_by_id_externo(with_ids)
    return kept