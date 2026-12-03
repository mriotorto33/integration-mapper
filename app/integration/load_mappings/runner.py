"""Descubrir mapping.yaml bajo integrations/ y persistir field_mappings."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from pydantic import ValidationError

from app.db import connection
from app.discovery.repository import find_channel_id
from app.integration.field_mappings_repository import (
    MappingChannelNotFoundError,
    mapping_definition_hash,
    persist_field_mappings,
)
from app.integration.mapping import FileMappingSpec, load_mapping_yaml
from app.integration.mapping_counterparty import resolve_mapping_counterparty_detail
from app.paths import ROOT

INTEGRATIONS = ROOT / "integrations"


class LoadMappingStatus(str, Enum):
    NUEVO = "nuevo"
    SIN_CAMBIOS = "sin_cambios"
    CONTRAPARTE_NO_RESUELTA = "contraparte no resuelta"
    CANAL_NO_ENCONTRADO = "canal no encontrado"
    ERROR_VALIDACION = "error de validación"


@dataclass(frozen=True)
class LoadMappingResult:
    path: Path
    status: LoadMappingStatus
    detail: str | None = None
    counterparty_id: int | None = None
    canonical_name: str | None = None
    channel_id: int | None = None
    channel_version_id: int | None = None


def discover_mapping_yaml_files(root: Path | None = None) -> list[Path]:
    base = root or INTEGRATIONS
    return sorted(base.rglob("mapping.yaml"))


@dataclass(frozen=True)
class ChannelTarget:
    channel_id: int
    channel_version_id: int


def _channel_target(counterparty_id: int, channel_type: str) -> ChannelTarget | None:
    channel_id = find_channel_id(counterparty_id, channel_type)
    if channel_id is None:
        return None
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id FROM latest_channel_versions
                WHERE channel_id = %s
                LIMIT 1
                """,
                (channel_id,),
            )
            row = cur.fetchone()
    if not row:
        return None
    return ChannelTarget(channel_id=int(channel_id), channel_version_id=int(row["id"]))


def _relative_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(path)


def _would_persist_new_version(channel_version_id: int, spec: FileMappingSpec) -> bool:
    from app.integration.field_mappings_repository import _latest_mapping_hash

    content_hash = mapping_definition_hash(spec)
    return _latest_mapping_hash(channel_version_id) != content_hash


def load_one_mapping(path: Path, *, apply: bool) -> LoadMappingResult:
    try:
        spec = load_mapping_yaml(path)
    except (ValueError, ValidationError, OSError) as exc:
        return LoadMappingResult(path, LoadMappingStatus.ERROR_VALIDACION, str(exc))

    resolved = resolve_mapping_counterparty_detail(
        country=spec.country,
        counterparty_name=spec.counterparty,
    )
    if resolved is None:
        return LoadMappingResult(
            path,
            LoadMappingStatus.CONTRAPARTE_NO_RESUELTA,
            f"{spec.counterparty!r} ({spec.country})",
        )

    ch_target = _channel_target(resolved.counterparty_id, spec.channel)
    if ch_target is None:
        return LoadMappingResult(
            path,
            LoadMappingStatus.CANAL_NO_ENCONTRADO,
            f"canal {spec.channel!r} para contraparte id={resolved.counterparty_id}",
            counterparty_id=resolved.counterparty_id,
            canonical_name=resolved.canonical_name,
        )

    base_kw = {
        "counterparty_id": resolved.counterparty_id,
        "canonical_name": resolved.canonical_name,
        "channel_id": ch_target.channel_id,
        "channel_version_id": ch_target.channel_version_id,
    }

    if not _would_persist_new_version(ch_target.channel_version_id, spec):
        return LoadMappingResult(path, LoadMappingStatus.SIN_CAMBIOS, None, **base_kw)

    if not apply:
        return LoadMappingResult(path, LoadMappingStatus.NUEVO, "dry-run", **base_kw)

    inserted = persist_field_mappings(channel_version_id=ch_target.channel_version_id, spec=spec)
    if inserted is None:
        return LoadMappingResult(path, LoadMappingStatus.SIN_CAMBIOS, None, **base_kw)
    return LoadMappingResult(path, LoadMappingStatus.NUEVO, f"id={inserted}", **base_kw)


def load_all_mappings(*, apply: bool, root: Path | None = None) -> list[LoadMappingResult]:
    paths = discover_mapping_yaml_files(root)
    return [load_one_mapping(path, apply=apply) for path in paths]


def format_load_report(results: list[LoadMappingResult]) -> str:
    lines: list[str] = []
    unresolved: list[str] = []
    for item in results:
        rel = _relative_path(item.path)
        label = item.status.value
        if item.detail:
            label = f"{label} ({item.detail})"
        if item.counterparty_id is not None:
            nombre = item.canonical_name or "?"
            label = (
                f"{label} | contraparte id={item.counterparty_id} "
                f"nombre={nombre!r}"
            )
            if item.channel_id is not None:
                label = f"{label} canal id={item.channel_id}"
        lines.append(f"{rel}: {label}")
        if item.status == LoadMappingStatus.CONTRAPARTE_NO_RESUELTA:
            unresolved.append(item.detail or rel)
    if unresolved:
        lines.append("")
        lines.append("Contrapartes sin resolución en base:")
        for name in unresolved:
            lines.append(f"  - {name}")
    return "\n".join(lines)