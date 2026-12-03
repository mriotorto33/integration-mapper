"""Resolución de nombre de contraparte para herramientas MCP."""

from __future__ import annotations

from dataclasses import dataclass

from app.integration.mapping_counterparty import (
    ResolvedMappingCounterparty,
    find_mapping_counterparty_candidates,
    resolve_mapping_counterparty_detail,
)
from app.mcp.counterparty_cluster import canonical_counterparty_id
from app.mcp.errors import McpToolError


@dataclass(frozen=True)
class ResolvedContraparte:
    counterparty_id: int
    canonical_name: str
    country: str


def _resolved_with_canonical_id(
    counterparty_id: int,
    canonical_name: str,
    country: str,
) -> ResolvedContraparte:
    canonical_id = canonical_counterparty_id(counterparty_id)
    return ResolvedContraparte(canonical_id, canonical_name, country)


def resolve_contraparte(contraparte: str) -> ResolvedContraparte:
    name = (contraparte or "").strip()
    if not name:
        raise McpToolError(
            mensaje="Falta el nombre de la contraparte.",
            como_corregir='Pasá un nombre o alias, por ejemplo contraparte="BCU" o "Aspel SAE".',
        )

    candidates = find_mapping_counterparty_candidates(name, limit=6)
    if len(candidates) == 1:
        country, detail = candidates[0]
        return _resolved_with_canonical_id(
            detail.counterparty_id,
            detail.canonical_name,
            country,
        )

    if len(candidates) > 1:
        ids = {d.counterparty_id for _, d in candidates}
        canonical_ids = {canonical_counterparty_id(i) for i in ids}
        if len(ids) == 1 or len(canonical_ids) == 1:
            country, detail = candidates[0]
            return _resolved_with_canonical_id(
                detail.counterparty_id,
                detail.canonical_name,
                country,
            )
        candidatos_json = [
            {
                "contraparte_id": d.counterparty_id,
                "nombre": d.canonical_name,
                "pais": c,
            }
            for c, d in candidates[:5]
        ]
        raise McpToolError(
            mensaje=f"El nombre {name!r} es ambiguo: hay varias contrapartes coincidentes.",
            como_corregir="Acotá con el nombre completo del relevamiento o indicá el país en buscar_contrapartes.",
            candidatos=candidatos_json,
        )

    candidatos_json = _fuzzy_candidatos(name)
    raise McpToolError(
        mensaje=f"No se resolvió ninguna contraparte para {name!r}.",
        como_corregir="Verificá el nombre en buscar_contrapartes o cargá el relevamiento de descubrimiento.",
        candidatos=candidatos_json,
    )


def _fuzzy_candidatos(name: str) -> list[dict]:
    found = find_mapping_counterparty_candidates(name, limit=5)
    if found:
        return [
            {"contraparte_id": d.counterparty_id, "nombre": d.canonical_name, "pais": c}
            for c, d in found
        ]
    # Último intento: prefijos cortos en ambos países
    partial: list[dict] = []
    for country in ("UY", "MX"):
        d = resolve_mapping_counterparty_detail(country=country, counterparty_name=name)
        if d:
            partial.append(
                {"contraparte_id": d.counterparty_id, "nombre": d.canonical_name, "pais": country},
            )
    return partial[:5]