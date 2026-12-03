"""Resolución de identidad canónica (país + slug + catálogo)."""

from __future__ import annotations

from app.discovery.alias_catalog import AliasCatalog, load_alias_catalog
from app.discovery.naming import name_aliases, normalize_name, slug_from_name


def canonical_slug_for_name(
    name: str,
    *,
    country: str,
    catalog: AliasCatalog | None = None,
) -> str:
    catalog = catalog or load_alias_catalog()
    group_slug = catalog.canonical_slug(country, name)
    if group_slug:
        return group_slug
    return slug_from_name(name, country=country)


def all_name_forms(name: str) -> list[str]:
    return name_aliases(name)


def normalized_alias_forms(name: str, *, country: str) -> list[str]:
    country_u = country.upper()
    keys: list[str] = []
    seen: set[str] = set()
    for alias in name_aliases(name):
        norm = normalize_name(alias, country=country_u)
        if norm and norm not in seen:
            seen.add(norm)
            keys.append(norm)
    return keys