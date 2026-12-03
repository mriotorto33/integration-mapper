"""Normalización de nombres y slugs de contrapartas (funciones puras)."""

from __future__ import annotations

import re
import unicodedata

_SUFFIX_PATTERNS: tuple[str, ...] = (
    r"\bs a de c v\b",
    r"\bs a p i de c v\b",
    r"\bs a\b",
    r"\bs r l\b",
    r"\bn a\b",
    r"\bsucursal\b",
    r"\binstitucion de banca multiple\b",
    r"\bgrupo financiero\b.*$",
)

_PREFIX_PATTERNS: tuple[str, ...] = (
    r"^banco\s+",
    r"^banque\s+",
)

_COUNTRY_TOKENS: dict[str, tuple[str, ...]] = {
    "UY": ("uruguay",),
    "MX": ("mexico", "méxico"),
}


def strip_diacritics(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def normalize_name(name: str, *, country: str | None = None) -> str:
    """NFKD, sin tildes, minúsculas, sin puntuación y sufijos ruidosos."""
    text = name.strip()
    text = strip_diacritics(text)
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    for pattern in _SUFFIX_PATTERNS:
        text = re.sub(pattern, " ", text)
    if country:
        country_key = country.upper()
        for token in _COUNTRY_TOKENS.get(country_key, ()):
            text = re.sub(rf"\b{re.escape(strip_diacritics(token.lower()))}\b", " ", text)
    for pattern in _PREFIX_PATTERNS:
        text = re.sub(pattern, " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def slug_from_normalized(normalized: str) -> str:
    slug = normalized.replace(" ", "-")
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug or "sin-nombre"


def slug_from_name(name: str, *, country: str | None = None) -> str:
    return slug_from_normalized(normalize_name(name, country=country))


def name_aliases(raw: str) -> list[str]:
    """Variantes explícitas: nombre completo y partes separadas por « - »."""
    base = raw.strip()
    if not base:
        return []
    parts = [base]
    if " - " in base:
        left, right = base.split(" - ", 1)
        parts.extend([left.strip(), right.strip()])
    seen: set[str] = set()
    ordered: list[str] = []
    for part in parts:
        if part and part not in seen:
            seen.add(part)
            ordered.append(part)
    return ordered


def normalized_keys(name: str, *, country: str | None = None) -> list[str]:
    return [normalize_name(alias, country=country) for alias in name_aliases(name)]