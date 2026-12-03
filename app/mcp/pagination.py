"""Respuestas paginadas MCP."""

from __future__ import annotations

from typing import Any

MAX_LIMITE = 50


def clamp_limite(limite: int) -> int:
    if limite < 1:
        return 1
    return min(limite, MAX_LIMITE)


def paginate_dict(*, total: int, limite: int, offset: int, items: list[Any]) -> dict[str, Any]:
    limite = clamp_limite(limite)
    offset = max(0, offset)
    return {
        "total": total,
        "offset": offset,
        "limite": limite,
        "hay_mas": offset + len(items) < total,
        "items": items,
    }