"""Errores legibles para herramientas MCP."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class McpToolError(Exception):
    mensaje: str
    como_corregir: str
    candidatos: list[dict[str, Any]] = field(default_factory=list)

    def to_json(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "error": True,
            "mensaje": self.mensaje,
            "como_corregir": self.como_corregir,
        }
        if self.candidatos:
            out["candidatos"] = self.candidatos[:5]
        return out