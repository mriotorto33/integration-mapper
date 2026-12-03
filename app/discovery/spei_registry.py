"""Mapeo de categorías del listado SPEI (Banxico) a subtype IntegrationMapper."""

from __future__ import annotations

import unicodedata
from app.discovery.models import Subtype

# Orden: coincidencias más específicas primero.
_CATEGORY_RULES: list[tuple[tuple[str, ...], Subtype]] = [
    (
        ("banca multiple", "banca de desarrollo", "banca múltiple"),
        "bank",
    ),
    (
        ("instituciones de fondos de pago electronico", "fondos de pago electronico"),
        "wallet",
    ),
    (
        (
            "sociedades financieras populares",
            "cooperativas",
            "transmisores de dinero",
        ),
        "fintech",
    ),
    (
        (
            "casas de bolsa",
            "afore",
            "deposito de valores",
            "cámara de compensación",
            "camara de compensacion",
            "fondo de inversion",
            "fondo de inversión",
        ),
        "other",
    ),
]


def _normalize_category(value: str) -> str:
    lowered = value.strip().lower()
    decomposed = unicodedata.normalize("NFD", lowered)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def map_spei_category_to_subtype(category: str) -> Subtype | None:
    """Devuelve subtype según la categoría del PDF SPEI, o None si no coincide."""
    norm = _normalize_category(category)
    for phrases, subtype in _CATEGORY_RULES:
        for phrase in phrases:
            if _normalize_category(phrase) in norm:
                return subtype
    if norm == "fondo" or norm.endswith(" fondo"):
        return "other"
    return None


def apply_spei_category_fields(data: dict) -> dict:
    """Si viene registry_category del LLM, mapea subtype y guarda la original en notes."""
    out = dict(data)
    raw_category = out.pop("registry_category", None)
    if not isinstance(raw_category, str) or not raw_category.strip():
        return out
    category = raw_category.strip()
    mapped = map_spei_category_to_subtype(category)
    if mapped is None:
        return out
    out["subtype"] = mapped
    note = f"categoria_spei_original: {category}"
    prev = out.get("notes")
    if prev and str(prev).strip():
        out["notes"] = f"{prev}; {note}"
    else:
        out["notes"] = note
    return out