"""API simulada de IntegrationMapper: POST /api/transacciones (lote) y GET para inspección."""

from __future__ import annotations

from contextlib import asynccontextmanager
from threading import Lock
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from pydantic import ValidationError

from app.target_schema import TransactionIn
from app.logging import setup_logging

_store: list[dict[str, Any]] = []
_lock = Lock()

@asynccontextmanager
async def _lifespan(_app: FastAPI):
    setup_logging("INFO")
    yield


app = FastAPI(title="mock-source", version="0.1.0", lifespan=_lifespan)


def reset_store() -> None:
    """Solo para tests: vacía el almacén en memoria."""
    with _lock:
        _store.clear()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/transacciones", status_code=201)
async def create_transactions(request: Request) -> dict[str, Any]:
    body = await request.json()
    if not isinstance(body, list):
        raise HTTPException(
            status_code=422,
            detail="El cuerpo debe ser una lista JSON de movimientos",
        )

    aceptados: list[dict[str, Any]] = []
    rechazados: list[dict[str, Any]] = []
    ignorados: list[dict[str, Any]] = []

    with _lock:
        known_ids = {item["id_externo"] for item in _store}
        batch_ids: set[str] = set()

        for index, raw in enumerate(body):
            id_hint = raw.get("id_externo") if isinstance(raw, dict) else None
            try:
                tx = TransactionIn.model_validate(raw)
            except ValidationError as exc:
                rechazados.append(
                    {
                        "indice": index,
                        "id_externo": id_hint,
                        "motivo": _format_validation_errors(exc),
                    }
                )
                continue

            if tx.id_externo in known_ids or tx.id_externo in batch_ids:
                ignorados.append(
                    {
                        "indice": index,
                        "id_externo": tx.id_externo,
                        "motivo": "id_externo repetido",
                    }
                )
                continue

            record = tx.model_dump(mode="json")
            _store.append(record)
            known_ids.add(tx.id_externo)
            batch_ids.add(tx.id_externo)
            aceptados.append(record)

    return {
        "aceptados": len(aceptados),
        "rechazados": rechazados,
        "ignorados": len(ignorados),
        "detalle_ignorados": ignorados,
        "total_almacenados": len(_store),
    }


def _format_validation_errors(exc: ValidationError) -> str:
    parts: list[str] = []
    for err in exc.errors():
        loc = ".".join(str(x) for x in err.get("loc", ()))
        msg = err.get("msg", "error de validación")
        parts.append(f"{loc}: {msg}" if loc else msg)
    return "; ".join(parts)


@app.get("/api/transacciones")
def list_transactions() -> dict[str, Any]:
    with _lock:
        return {"count": len(_store), "items": list(_store)}