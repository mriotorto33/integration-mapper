"""Registro de herramientas MCP (FastMCP / stdio)."""

from __future__ import annotations

import json
from typing import Literal

from mcp.server.fastmcp import FastMCP

from app.mcp.errors import McpToolError

_BUSCAR_PAISES = frozenset({"UY", "MX"})
_BUSCAR_CANALES = frozenset({"api", "email", "sftp", "db"})
PaisTipo = Literal["UY", "MX"]
CanalTipo = Literal["api", "email", "sftp", "db"]


def _normalize_buscar_pais(pais: str | None) -> PaisTipo | None:
    if pais is None:
        return None
    value = pais.strip().upper()
    if not value:
        return None
    if value not in _BUSCAR_PAISES:
        raise McpToolError(
            f"país {pais!r} no válido (solo UY o MX).",
            "Usá UY para Uruguay o MX para México; mayúsculas o minúsculas.",
        )
    return value  # type: ignore[return-value]


def _normalize_buscar_canal(canal: str | None) -> CanalTipo | None:
    if canal is None:
        return None
    value = canal.strip().lower()
    if not value:
        return None
    if value not in _BUSCAR_CANALES:
        raise McpToolError(
            f"canal {canal!r} no válido.",
            "Usá api, email, sftp o db (mayúsculas o minúsculas).",
        )
    return value  # type: ignore[return-value]


def _normalize_buscar_tipo(tipo: str | None) -> str | None:
    if tipo is None:
        return None
    trimmed = tipo.strip()
    return trimmed or None
from app.mcp.services import (
    buscar_contrapartes,
    cambios_recientes,
    canales,
    integracion,
)

mcp = FastMCP(
    "integration-mapper-integrations",
    instructions=(
        "Mapa de integraciones IntegrationMapper (solo lectura). Usá buscar_contrapartes para descubrir "
        "entidades; canales e integracion requieren el nombre canónico o un alias declarado."
    ),
)


def _json_out(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)


def _wrap(tool_fn):
    def inner(*args, **kwargs):
        try:
            return _json_out(tool_fn(*args, **kwargs))
        except McpToolError as exc:
            return _json_out(exc.to_json())

    return inner


@mcp.tool(
    name="buscar_contrapartes",
    description=(
        "Busca contrapartes del mapa con filtros combinables (país, tipo/subtipo, canal, nombre). "
        "Útil para preguntas como «bancos de México con API» o «ERPs en Uruguay con SFTP». "
        "Ejemplo: buscar_contrapartes(pais='MX', tipo='bank', canal='api')."
    ),
)
def tool_buscar_contrapartes(
    nombre: str | None = None,
    pais: str | None = None,
    tipo: str | None = None,
    canal: str | None = None,
    limite: int = 20,
    offset: int = 0,
) -> str:

    def _invoke() -> dict:
        return buscar_contrapartes(
            nombre=nombre,
            pais=_normalize_buscar_pais(pais),
            tipo=_normalize_buscar_tipo(tipo),
            canal=_normalize_buscar_canal(canal),
            limite=limite,
            offset=offset,
        )

    return _wrap(_invoke)()


@mcp.tool(
    name="canales",
    description=(
        "Lista los canales (api, email, sftp, db) de una contraparte con estado y procedencia. "
        "Ejemplo: canales(contraparte='BCU')."
    ),
)
def tool_canales(contraparte: str) -> str:
    return _wrap(canales)(contraparte)


@mcp.tool(
    name="integracion",
    description=(
        "Detalle de integración: guía+código para API; field_mappings + constantes + fuente para "
        "email/sftp/db. No inventa datos si falta la guía o el mapeo. "
        "Ejemplo: integracion(contraparte='Fintoc', canal='api')."
    ),
)
def tool_integracion(contraparte: str, canal: str) -> str:
    return _wrap(integracion)(contraparte, canal)


@mcp.tool(
    name="cambios_recientes",
    description=(
        "Cambios de canales desde una fecha ISO (altas, bajas, modificaciones en change_log). "
        "Canales primero; opcional incluir_contrapartes. "
        "Ejemplo: cambios_recientes(desde='2026-11-01')."
    ),
)
def tool_cambios_recientes(desde: str, incluir_contrapartes: bool = True) -> str:
    return _wrap(cambios_recientes)(desde, incluir_contrapartes=incluir_contrapartes)


def run_stdio() -> None:
    mcp.run(transport="stdio")


def run_http(*, host: str, port: int, token: str, log_level: str = "INFO") -> None:
    from app.mcp.http_transport import run_http as _run_http

    _run_http(host=host, port=port, token=token, log_level=log_level)