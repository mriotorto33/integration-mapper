"""Resolución de contraparte YAML → fila canónica en base (latest_counterparty_versions + aliases)."""

from __future__ import annotations

from dataclasses import dataclass

from app.db import connection
from app.discovery.alias_catalog import AliasCatalog, load_alias_catalog
from app.discovery.counterparty_identity import canonical_slug_for_name
from app.discovery.naming import name_aliases, normalize_name


def counterparty_name_candidates(
    name: str,
    *,
    country: str,
    catalog: AliasCatalog | None = None,
) -> set[str]:
    """Formas normalizadas equivalentes según aliases.yaml."""
    catalog = catalog or load_alias_catalog()
    country_u = country.upper()
    keys: set[str] = set()
    for alias in name_aliases(name):
        norm = normalize_name(alias, country=country_u)
        if norm:
            keys.add(norm)
    group = catalog.find_group(country_u, name)
    if group is not None:
        for nombre in group.nombres:
            for alias in name_aliases(nombre):
                norm = normalize_name(alias, country=country_u)
                if norm:
                    keys.add(norm)
    return keys


@dataclass(frozen=True)
class ResolvedMappingCounterparty:
    counterparty_id: int
    canonical_name: str


def _match_counterparty_rows(
    rows: list[dict],
    *,
    country_u: str,
    candidates: set[str],
    expected_slug: str,
) -> ResolvedMappingCounterparty | None:
    for row in rows:
        cp_id = int(row["id"])
        slug = str(row["slug"])
        display = str(row["name"])
        if slug == expected_slug:
            return ResolvedMappingCounterparty(cp_id, display)
        if normalize_name(display, country=country_u) in candidates:
            return ResolvedMappingCounterparty(cp_id, display)
        for alias in name_aliases(display):
            if normalize_name(alias, country=country_u) in candidates:
                return ResolvedMappingCounterparty(cp_id, display)
    return None


def resolve_mapping_counterparty_detail(
    *,
    country: str,
    counterparty_name: str,
) -> ResolvedMappingCounterparty | None:
    """Match YAML → snapshot en latest_counterparty_versions (con aliases)."""
    country_u = country.upper()
    catalog = load_alias_catalog()
    candidates = counterparty_name_candidates(counterparty_name, country=country_u, catalog=catalog)
    expected_slug = canonical_slug_for_name(counterparty_name, country=country_u, catalog=catalog)

    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT cc.canonical_id AS id, c.slug, lcv.name
                FROM counterparties c
                JOIN counterparties_canonical cc ON cc.id = c.id
                JOIN latest_counterparty_versions lcv ON lcv.canonical_id = cc.canonical_id
                WHERE c.country = %s
                ORDER BY cc.canonical_id ASC, c.id ASC
                """,
                (country_u,),
            )
            rows = cur.fetchall()

    return _match_counterparty_rows(
        rows,
        country_u=country_u,
        candidates=candidates,
        expected_slug=expected_slug,
    )


def resolve_mapping_counterparty_id(*, country: str, counterparty_name: str) -> int | None:
    found = resolve_mapping_counterparty_detail(country=country, counterparty_name=counterparty_name)
    return found.counterparty_id if found else None


def find_mapping_counterparty_candidates(
    counterparty_name: str,
    *,
    limit: int = 5,
) -> list[tuple[str, ResolvedMappingCounterparty]]:
    """Coincidencias por país (aliases + nombre visible), hasta `limit` filas."""
    hits: list[tuple[str, ResolvedMappingCounterparty]] = []
    seen: set[tuple[str, int]] = set()
    for country in ("UY", "MX"):
        found = resolve_mapping_counterparty_detail(country=country, counterparty_name=counterparty_name)
        if found is not None:
            key = (country, found.counterparty_id)
            if key not in seen:
                seen.add(key)
                hits.append((country, found))
    if hits:
        return hits[:limit]

    catalog = load_alias_catalog()
    candidates = counterparty_name_candidates(counterparty_name, country="UY", catalog=catalog)
    candidates |= counterparty_name_candidates(counterparty_name, country="MX", catalog=catalog)
    needle = normalize_name(counterparty_name, country=None) if counterparty_name else ""

    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT cc.canonical_id AS id, c.country, c.slug, lcv.name, lcv.id AS cp_version_id
                FROM counterparties c
                JOIN counterparties_canonical cc ON cc.id = c.id
                JOIN latest_counterparty_versions lcv ON lcv.canonical_id = cc.canonical_id
                ORDER BY c.country, lcv.name, cc.canonical_id, c.id
                """
            )
            rows = cur.fetchall()

    for row in rows:
        if len(hits) >= limit:
            break
        country_u = str(row["country"])
        display = str(row["name"])
        norms = {normalize_name(display, country=country_u)}
        for alias in name_aliases(display):
            norms.add(normalize_name(alias, country=country_u))
        match = False
        if needle and any(needle in n or n in needle for n in norms if n):
            match = True
        if candidates and any(n in candidates for n in norms if n):
            match = True
        if not match:
            continue
        key = (country_u, int(row["id"]))
        if key in seen:
            continue
        seen.add(key)
        hits.append(
            (
                country_u,
                ResolvedMappingCounterparty(int(row["id"]), display),
            ),
        )
    return hits[:limit]


def unresolved_mapping_counterparty_names(paths: list) -> list[tuple[str, str, str]]:
    """Lista (ruta_relativa, counterparty, country) sin resolución en base."""
    from pathlib import Path

    from app.integration.mapping import load_mapping_yaml

    missing: list[tuple[str, str, str]] = []
    for path in paths:
        try:
            spec = load_mapping_yaml(path)
        except (ValueError, OSError):
            continue
        if resolve_mapping_counterparty_id(country=spec.country, counterparty_name=spec.counterparty) is None:
            rel = path.relative_to(Path.cwd()) if path.is_absolute() else path
            try:
                from app.paths import ROOT

                rel = path.relative_to(ROOT)
            except ValueError:
                rel = Path(path)
            missing.append((str(rel).replace("\\", "/"), spec.counterparty, spec.country))
    return missing