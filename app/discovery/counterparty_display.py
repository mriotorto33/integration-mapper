"""Selección del nombre mostrado (misma regla que la vista latest_*)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class VersionDisplayRow:
    id: int
    name: str
    source_kind: str
    valid_at: datetime


def _priority(source_kind: str) -> int:
    if source_kind == "registry":
        return 3
    if source_kind == "evidence":
        return 2
    return 1


def select_display_name_version(rows: list[VersionDisplayRow]) -> VersionDisplayRow:
    """Registry gana sobre evidence; a igualdad, la versión más reciente."""
    return max(rows, key=lambda row: (_priority(row.source_kind), row.valid_at, row.id))