"""Carga y validación de config/sources.yaml."""

from __future__ import annotations

from pathlib import Path

import yaml

from app.discovery.models import SourceEntry

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_SOURCES_PATH = ROOT / "config" / "sources.yaml"


def validate_sources_file(path: Path | None = None) -> list[SourceEntry]:
    """Valida el esquema completo del archivo (ids únicos, kinds, países, URLs)."""
    src_path = path or DEFAULT_SOURCES_PATH
    data = yaml.safe_load(src_path.read_text(encoding="utf-8"))
    raw_rows = data.get("sources", [])
    if not isinstance(raw_rows, list):
        msg = "sources debe ser una lista"
        raise ValueError(msg)

    seen_ids: set[str] = set()
    entries: list[SourceEntry] = []
    for row in raw_rows:
        entry = SourceEntry.model_validate(row)
        if entry.id in seen_ids:
            msg = f"id duplicado en sources.yaml: {entry.id}"
            raise ValueError(msg)
        seen_ids.add(entry.id)
        entries.append(entry)
    return entries


def load_sources(
    path: Path | None = None,
    *,
    country: str | None = None,
    max_priority: int | None = None,
    source_ids: list[str] | None = None,
) -> list[SourceEntry]:
    all_entries = validate_sources_file(path)
    entries = list(all_entries)
    if source_ids:
        wanted = [s.strip() for s in source_ids if s.strip()]
        all_ids = {e.id for e in all_entries}
        unknown = [sid for sid in wanted if sid not in all_ids]
        if unknown:
            sorted_ids = sorted(all_ids)
            missing = ", ".join(unknown)
            valid_preview = ", ".join(sorted_ids[:12])
            suffix = "…" if len(sorted_ids) > 12 else ""
            msg = (
                f"source id desconocido: {missing}. "
                f"Ids válidos en el archivo ({len(sorted_ids)}): {valid_preview}{suffix}"
            )
            raise ValueError(msg)
        wanted_set = set(wanted)
        entries = [e for e in entries if e.id in wanted_set]
        order = {sid: index for index, sid in enumerate(wanted)}
        entries.sort(key=lambda e: order.get(e.id, 9999))
    if max_priority is not None:
        entries = [e for e in entries if e.priority <= max_priority]
    if not country or country == "all":
        return entries
    country_up = country.upper()
    return [e for e in entries if e.country == country_up]