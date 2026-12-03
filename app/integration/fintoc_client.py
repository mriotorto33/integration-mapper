"""Cliente HTTP Fintoc (movimientos) → normalización → API destino simulada."""

from __future__ import annotations

import logging
import os
import re
import time
from dataclasses import dataclass
from datetime import date
from typing import Any, Iterator
from urllib.parse import urljoin

import httpx

from app.integration.target_schema import TransactionIn
from app.integration.fintoc_mapping import (
    FintocAuthError,
    FintocBadRequestError,
    FintocForbiddenError,
    FintocNotFoundError,
    FintocPaymentRequiredError,
    movement_to_transaction,
)
from app.integration.normalize import deduplicate_by_id_externo

logger = logging.getLogger(__name__)

DEFAULT_PER_PAGE = 300


@dataclass(frozen=True)
class FintocClientConfig:
    base_url: str
    movements_path: str
    cuenta: str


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
            logger.warning("429 rate limit; reintento", extra={"wait_s": wait, "attempt": attempt})
            time.sleep(wait)
            delay = min(delay * 2, 60.0)
            continue
        if response.status_code >= 500:
            logger.warning("error 5xx; reintento", extra={"status": response.status_code, "attempt": attempt})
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
                    "X-Total-Count menor que ítems recopilados",
                    extra={"expected": total_expected, "collected": total_collected},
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


def movements_to_transactions(
    movements: list[dict[str, Any]],
    *,
    cuenta: str,
) -> list[TransactionIn]:
    rows = [movement_to_transaction(m, cuenta=cuenta) for m in movements]
    kept, _ignored = deduplicate_by_id_externo(rows)
    return kept


def post_transactions(
    transactions: list[TransactionIn],
    *,
    target_base_url: str,
) -> dict[str, Any]:
    url = target_base_url.rstrip("/") + "/api/transacciones"
    payload = [t.model_dump(mode="json") for t in transactions]
    with httpx.Client() as client:
        response = client.post(url, json=payload, timeout=120.0)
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