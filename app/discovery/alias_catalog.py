"""Carga de config/aliases.yaml y resolución de slugs canónicos."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from app.discovery.naming import name_aliases, normalize_name, slug_from_name
from app.paths import ROOT


@dataclass(frozen=True)
class AliasGroup:
    country: str
    motivo: str
    nombres: tuple[str, ...]

    @property
    def canonical_name(self) -> str:
        return max(self.nombres, key=len)

    def canonical_slug(self) -> str:
        return slug_from_name(self.canonical_name, country=self.country)


class AliasCatalog:
    def __init__(self, groups: list[AliasGroup]) -> None:
        self._groups = groups
        self._by_country: dict[str, list[AliasGroup]] = {}
        self._norm_index: dict[tuple[str, str], AliasGroup] = {}
        for group in groups:
            self._by_country.setdefault(group.country, []).append(group)
            for nombre in group.nombres:
                key = normalize_name(nombre, country=group.country)
                self._norm_index[(group.country, key)] = group

    def find_group(self, country: str, name: str) -> AliasGroup | None:
        country_u = country.upper()
        for alias in name_aliases(name):
            key = normalize_name(alias, country=country_u)
            found = self._norm_index.get((country_u, key))
            if found is not None:
                return found
        key = normalize_name(name, country=country_u)
        return self._norm_index.get((country_u, key))

    def canonical_slug(self, country: str, name: str) -> str | None:
        group = self.find_group(country, name)
        if group is None:
            return None
        return group.canonical_slug()


def _parse_catalog(data: dict[str, Any]) -> list[AliasGroup]:
    groups: list[AliasGroup] = []
    equivalencias = data.get("equivalencias") or {}
    for country, entries in equivalencias.items():
        country_u = str(country).upper()
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            nombres = entry.get("nombres") or []
            motivo = str(entry.get("motivo") or "").strip()
            clean = tuple(str(n).strip() for n in nombres if str(n).strip())
            if len(clean) < 2:
                continue
            groups.append(AliasGroup(country=country_u, motivo=motivo, nombres=clean))
    return groups


@lru_cache
def load_alias_catalog(path: Path | None = None) -> AliasCatalog:
    yaml_path = path or (ROOT / "config" / "aliases.yaml")
    if not yaml_path.is_file():
        return AliasCatalog([])
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    return AliasCatalog(_parse_catalog(data))


def reset_alias_catalog_cache() -> None:
    load_alias_catalog.cache_clear()