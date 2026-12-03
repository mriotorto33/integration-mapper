"""Búsqueda de contrapartes por nombre o alias (lógica reutilizable por MCP)."""

from __future__ import annotations

from dataclasses import dataclass, field

from app.discovery.naming import normalize_name


@dataclass
class CounterpartySearchHit:
    canonical_id: int
    country: str
    kind: str
    slug: str
    name: str
    subtype: str | None
    aliases: list[str] = field(default_factory=list)


def query_matches_entity(
    query: str,
    *,
    country: str,
    name: str,
    aliases: list[str],
) -> bool:
    needle = normalize_name(query, country=country)
    if not needle:
        return True
    haystacks = {normalize_name(name, country=country)}
    haystacks.update(normalize_name(alias, country=country) for alias in aliases)
    haystacks.discard("")
    return any(needle in h or h in needle for h in haystacks)


def dedupe_hits(hits: list[CounterpartySearchHit]) -> list[CounterpartySearchHit]:
    by_id: dict[int, CounterpartySearchHit] = {}
    for hit in hits:
        existing = by_id.get(hit.canonical_id)
        if existing is None:
            by_id[hit.canonical_id] = hit
            continue
        merged_aliases = sorted(set(existing.aliases) | set(hit.aliases))
        by_id[hit.canonical_id] = CounterpartySearchHit(
            canonical_id=hit.canonical_id,
            country=hit.country,
            kind=hit.kind,
            slug=hit.slug,
            name=existing.name or hit.name,
            subtype=existing.subtype or hit.subtype,
            aliases=merged_aliases,
        )
    return sorted(by_id.values(), key=lambda h: (h.country, h.slug))