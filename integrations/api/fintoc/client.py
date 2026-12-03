#!/usr/bin/env python3
"""Cliente generado — mx-fintoc-movements-v1. Autocontenido; no editar a mano; usar generate_api."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any, Iterator
from urllib.parse import urljoin

import httpx

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

SOURCE_ID = "mx-fintoc-movements-v1"
SLUG = "fintoc"
BASE_URL = "https://api.fintoc.com"
MOVEMENTS_PATH = "/v1/accounts/{id}/movements"
CUENTA = "fintoc-link"
DEFAULT_PER_PAGE = 300


class FintocBadRequestError(Exception):
    """HTTP 400."""


class FintocAuthError(Exception):
    """HTTP 401."""


class FintocPaymentRequiredError(Exception):
    """HTTP 402."""


class FintocForbiddenError(Exception):
    """HTTP 403."""


class FintocNotFoundError(Exception):
    """HTTP 404."""


@dataclass(frozen=True)
class FintocClientConfig:
    base_url: str
    movements_path: str
    cuenta: str


CONFIG = FintocClientConfig(
    base_url=BASE_URL,
    movements_path=MOVEMENTS_PATH,
    cuenta=CUENTA,
)


def resolve_movements_path(path_template: str, account_id: str) -> str:
    return path_template.replace("{id}", account_id)


def parse_link_next(link_header: str | None) -> str | None:
    if not link_header:
        return None
    for segment in link_header.split(","):
        piece = segment.strip()
        if 'rel="next"' not in piece and "rel=next" not in piece:
            continue
        if piece.startswith("<"):
            end = piece.find(">")
            if end > 1:
                return piece[1:end]
        match = re.search(r"<([^>]+)>", piece)
        if match:
            return match.group(1)
    return None


def _auth_header(secret_key: str) -> dict[str, str]:
    return {"Authorization": secret_key}


def _raise_for_client_error(code: int) -> None:
    if code == 400:
        raise FintocBadRequestError("Solicitud inválida (400)")
    if code == 401:
        raise FintocAuthError("API key inválida (401)")
    if code == 402:
        raise FintocPaymentRequiredError("Pago requerido (402)")
    if code == 403:
        raise FintocForbiddenError("Acceso denegado (403)")
    if code == 404:
        raise FintocNotFoundError("Recurso no encontrado (404)")


def _request_with_retries(
    client: httpx.Client,
    method: str,
    url: str,
    *,
    headers: dict[str, str],
    params: dict[str, Any] | None,
    max_attempts: int = 5,
) -> httpx.Response:
    delay = 1.0
    for attempt in range(max_attempts):
        response = client.request(method, url, headers=headers, params=params, timeout=60.0)
        if response.status_code in (400, 401, 402, 403, 404):
            _raise_for_client_error(response.status_code)
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            wait = float(retry_after) if retry_after and retry_after.isdigit() else delay
            logger.warning("429 rate limit; reintento en %ss (intento %s)", wait, attempt)
            time.sleep(wait)
            delay = min(delay * 2, 60.0)
            continue
        if response.status_code >= 500:
            logger.warning("error %s; reintento", response.status_code)
            time.sleep(delay)
            delay = min(delay * 2, 60.0)
            continue
        if response.status_code >= 400:
            _raise_for_client_error(response.status_code)
        response.raise_for_status()
        return response
    msg = f"agotados reintentos contra {url}"
    raise RuntimeError(msg)


def _absolute_url(base_url: str, ref: str) -> str:
    if ref.startswith("http://") or ref.startswith("https://"):
        return ref
    return urljoin(base_url.rstrip("/") + "/", ref.lstrip("/"))


def _parse_items(payload: Any) -> list[dict[str, Any]]:
    items = payload if isinstance(payload, list) else payload.get("data") if isinstance(payload, dict) else []
    if not isinstance(items, list):
        return []
    return [item for item in items if isinstance(item, dict)]


def iter_movements(
    config: FintocClientConfig,
    *,
    secret_key: str,
    link_token: str,
    account_id: str,
    since: date,
    until: date,
    per_page: int = DEFAULT_PER_PAGE,
) -> Iterator[dict[str, Any]]:
    path = resolve_movements_path(config.movements_path, account_id)
    base_list_url = urljoin(config.base_url.rstrip("/") + "/", path.lstrip("/"))
    headers = _auth_header(secret_key)
    next_url: str | None = None
    page = 1
    total_collected = 0
    total_expected: int | None = None

    with httpx.Client() as client:
        while True:
            if next_url:
                request_url = _absolute_url(config.base_url, next_url)
                params: dict[str, Any] | None = None
            else:
                request_url = base_list_url
                params = {
                    "link_token": link_token,
                    "since": since.isoformat(),
                    "until": until.isoformat(),
                    "per_page": per_page,
                    "page": page,
                }
            response = _request_with_retries(
                client,
                "GET",
                request_url,
                headers=headers,
                params=params,
            )
            total_hdr = response.headers.get("X-Total-Count")
            if total_hdr is not None and total_hdr.isdigit():
                total_expected = int(total_hdr)
            items = _parse_items(response.json())
            if not items:
                break
            for item in items:
                yield item
            total_collected += len(items)
            if total_expected is not None and total_collected > total_expected:
                logger.warning(
                    "X-Total-Count (%s) menor que ítems recopilados (%s)",
                    total_expected,
                    total_collected,
                )
            link_next = parse_link_next(response.headers.get("Link"))
            if link_next:
                next_url = link_next
                continue
            next_url = None
            if len(items) < per_page:
                break
            if total_expected is not None and total_collected >= total_expected:
                break
            page += 1


def minor_unit_to_decimal(amount: int, currency: str) -> Decimal:
    code = currency.strip().upper()
    value = Decimal(int(amount))
    if code == "CLP":
        return value
    if code in ("MXN", "USD", "UYU"):
        return value / Decimal(100)
    return value / Decimal(100)


def _parse_fecha_iso(value: object) -> date:
    text = str(value).strip()
    if "T" in text:
        text = text.split("T", 1)[0]
    if " " in text:
        text = text.split(" ", 1)[0]
    return date.fromisoformat(text)


def importe_a_debe_haber(monto: Decimal) -> tuple[Decimal | None, Decimal | None]:
    abs_monto = abs(monto)
    if abs_monto == 0:
        return None, None
    if monto < 0:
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
            "0",
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def movement_to_transaction(movement: dict[str, Any], *, cuenta: str) -> dict[str, Any]:
    amount_int = int(movement.get("amount") or 0)
    currency = str(movement.get("currency") or "MXN").upper()[:3]
    amount = minor_unit_to_decimal(amount_int, currency)
    fecha_src = movement.get("transaction_date") or movement.get("post_date") or date.today().isoformat()
    fecha = _parse_fecha_iso(fecha_src)
    fecha_valor = _parse_fecha_iso(movement["post_date"]) if movement.get("post_date") else None
    debe, haber = importe_a_debe_haber(amount)
    concepto = str(movement.get("description") or "movimiento")
    id_externo = str(movement.get("id") or "")
    if not id_externo:
        id_externo = stable_id_externo(
            fecha=fecha,
            cuenta=cuenta,
            concepto=concepto,
            referencia=str(movement.get("reference_id") or ""),
            debe=debe,
            haber=haber,
            moneda=currency,
        )
    metadata = {
        key: movement.get(key)
        for key in ("status", "pending", "transfer_id", "comment")
        if movement.get(key) is not None
    }

    def _dec(v: Decimal | None) -> float | None:
        return float(v) if v is not None else None

    return {
        "fecha": fecha.isoformat(),
        "concepto": concepto,
        "referencia": movement.get("reference_id"),
        "cuenta": cuenta,
        "tipo_transaccion": movement.get("type"),
        "debe": _dec(debe),
        "haber": _dec(haber),
        "moneda": currency,
        "fecha_valor": fecha_valor.isoformat() if fecha_valor else None,
        "contraparte": None,
        "numero_documento": movement.get("document_number"),
        "saldo": None,
        "id_externo": id_externo,
        "descripcion_original": concepto,
        "origen": "fintoc|api",
        "metadata": metadata,
    }


def deduplicate_transactions(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    kept: list[dict[str, Any]] = []
    for row in rows:
        ext_id = str(row["id_externo"])
        if ext_id in seen:
            continue
        seen.add(ext_id)
        kept.append(row)
    return kept


def movements_to_transactions(movements: list[dict[str, Any]], *, cuenta: str) -> list[dict[str, Any]]:
    rows = [movement_to_transaction(m, cuenta=cuenta) for m in movements]
    return deduplicate_transactions(rows)


def post_transactions(transactions: list[dict[str, Any]], *, target_base_url: str) -> dict[str, Any]:
    url = target_base_url.rstrip("/") + "/api/transacciones"
    with httpx.Client() as client:
        response = client.post(url, json=transactions, timeout=120.0)
        response.raise_for_status()
        return response.json()


def run_fintoc_sync(config: FintocClientConfig) -> dict[str, Any]:
    secret = os.environ["FINTOC_SECRET_KEY"]
    link_token = os.environ["FINTOC_LINK_TOKEN"]
    account_id = os.environ["FINTOC_ACCOUNT_ID"]
    target_api_url = os.environ.get("TARGET_API_URL", "http://localhost:8000")
    since = date.fromisoformat(os.environ.get("FINTOC_SINCE", "2025-01-01"))
    until = date.fromisoformat(os.environ.get("FINTOC_UNTIL", date.today().isoformat()))
    movements = list(
        iter_movements(
            config,
            secret_key=secret,
            link_token=link_token,
            account_id=account_id,
            since=since,
            until=until,
        )
    )
    transactions = movements_to_transactions(movements, cuenta=config.cuenta)
    if not transactions:
        return {"aceptados": 0, "rechazados": [], "ignorados": 0}
    return post_transactions(transactions, target_base_url=target_api_url)


def main() -> None:
    result = run_fintoc_sync(CONFIG)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()