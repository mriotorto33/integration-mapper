"""Persistencia idempotente de field_mappings."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from app.db import connection
from app.discovery.repository import find_channel_id, resolve_existing_counterparty_id
from app.integration.mapping import (
    FIELD_MAPPING_PERSIST_SCHEMA,
    FileMappingSpec,
    MappingFuente,
    serialize_constant_transform,
    serialize_ilustrativo_meta,
)


class MappingChannelNotFoundError(Exception):
    """No hay canal del tipo indicado para la contraparte."""


def resolve_channel_version_id_for_mapping(spec: FileMappingSpec) -> int:
    """Ãšltima channel_version del canal declarado en el mapping."""
    cp_id = resolve_existing_counterparty_id(country=spec.country, name=spec.counterparty)
    channel_id = find_channel_id(cp_id, spec.channel)
    if channel_id is None:
        raise MappingChannelNotFoundError(
            f"No existe canal {spec.channel!r} para {spec.counterparty!r} "
            f"({spec.country}). EjecutÃ¡ discovery antes de registrar el mapeo."
        )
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
        raise MappingChannelNotFoundError(
            f"Sin channel_version para canal {spec.channel!r} de {spec.counterparty!r}."
        )
    return int(row["id"])


def _hash_payload_base(spec: FileMappingSpec) -> dict[str, Any]:
    schema = FIELD_MAPPING_PERSIST_SCHEMA
    if spec.format == "database":
        payload: dict[str, Any] = {
            "persist_schema": schema,
            "format": spec.format,
            "dialect": spec.dialect,
            "query": (spec.query or "").strip(),
            "query_params": list(spec.query_params),
            "columnas": [
                {
                    "fuente": col.fuente,
                    "target": col.target,
                    "transform": col.transform,
                }
                for col in spec.columnas
            ],
            "constantes": [
                {"target": c.target, "valor": c.valor, "nota": c.nota}
                for c in spec.constantes
            ],
            "decimal_separator": spec.decimal_separator,
            "date_format": spec.date_format,
            "convencion_signo": spec.convencion_signo,
        }
    elif spec.format == "fixed_width":
        payload = {
            "persist_schema": schema,
            "format": spec.format,
            "line_length": spec.line_length,
            "record_type": spec.record_type.model_dump(),
            "record_types": [
                {
                    "code": rt.code,
                    "role": rt.role,
                    "fields": [f.model_dump() for f in rt.fields],
                }
                for rt in spec.record_types
            ],
            "encoding": spec.encoding,
            "convencion_signo": spec.convencion_signo,
            "constantes": [
                {"target": c.target, "valor": c.valor, "nota": c.nota}
                for c in spec.constantes
            ],
        }
    else:
        payload = {
            "persist_schema": schema,
            "format": spec.format,
            "columnas": [
                {
                    "fuente": col.fuente,
                    "target": col.target,
                    "transform": col.transform,
                }
                for col in spec.columnas
            ],
            "constantes": [
                {"target": c.target, "valor": c.valor, "nota": c.nota}
                for c in spec.constantes
            ],
            "delimiter": spec.delimiter,
            "encoding": spec.encoding,
            "header": spec.header,
            "decimal_separator": spec.decimal_separator,
            "date_format": spec.date_format,
            "convencion_signo": spec.convencion_signo,
        }
    if spec.fuente is not None:
        payload["fuente"] = spec.fuente.model_dump()
    payload["ejemplo_ilustrativo"] = spec.ejemplo_ilustrativo
    return payload


def mapping_definition_hash(spec: FileMappingSpec) -> str:
    payload = _hash_payload_base(spec)
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


FUENTE_BLOQUE_SOURCE = "fuente:bloque"
FUENTE_BLOQUE_TARGET = "_fuente"
META_ILUSTRATIVO_SOURCE = "meta:ilustrativo"
META_ILUSTRATIVO_TARGET = "_meta_ilustrativo"


def _latest_mapping_hash(channel_version_id: int) -> str | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT notes FROM field_mappings
                WHERE channel_version_id = %s
                  AND notes LIKE 'mapping_hash:%%'
                ORDER BY id DESC
                LIMIT 1
                """,
                (channel_version_id,),
            )
            row = cur.fetchone()
    if not row:
        return None
    notes = str(row["notes"] or "")
    prefix = "mapping_hash:"
    if notes.startswith(prefix):
        return notes[len(prefix) :].strip()
    return None


def persist_field_mappings(
    *,
    channel_version_id: int,
    spec: FileMappingSpec,
) -> int | None:
    """Inserta filas append-only; omitir si el hash no cambiÃ³."""
    content_hash = mapping_definition_hash(spec)
    if _latest_mapping_hash(channel_version_id) == content_hash:
        return None
    hash_note = f"mapping_hash:{content_hash}"
    # La marca va solo en la primera fila del lote; el resto comparte created_at (misma transacción).
    first_id: int | None = None
    with connection() as conn:
        with conn.cursor() as cur:
            rows = _mapping_rows_for_persist(spec)
            for idx, (source_field, target_field, transform) in enumerate(rows):
                cur.execute(
                    """
                    INSERT INTO field_mappings
                        (channel_version_id, source_field, target_field, transform, notes)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        channel_version_id,
                        source_field,
                        target_field,
                        transform,
                        hash_note if idx == 0 else None,
                    ),
                )
                rid = int(cur.fetchone()["id"])
                if idx == 0:
                    first_id = rid
        conn.commit()
    return first_id


def _append_fuente_y_ilustrativo(
    spec: FileMappingSpec,
    out: list[tuple[str, str, str | None]],
) -> None:
    if spec.fuente is not None:
        out.append(
            (
                FUENTE_BLOQUE_SOURCE,
                FUENTE_BLOQUE_TARGET,
                json.dumps(spec.fuente.model_dump(), sort_keys=True, ensure_ascii=False),
            ),
        )
    out.append(
        (
            META_ILUSTRATIVO_SOURCE,
            META_ILUSTRATIVO_TARGET,
            serialize_ilustrativo_meta(spec.ejemplo_ilustrativo),
        ),
    )


def _mapping_rows_for_persist(
    spec: FileMappingSpec,
) -> list[tuple[str, str, str | None]]:
    if spec.format == "fixed_width":
        out: list[tuple[str, str, str | None]] = []
        for rt in spec.record_types:
            for fw in rt.fields:
                target_field = fw.target or (f"role:{rt.role}" if rt.role != "continuation" else "concepto")
                transform = f"{fw.type};decimals={fw.decimals}"
                if fw.date_format:
                    transform += f";date={fw.date_format}"
                out.append((f"{rt.code}:{fw.name}", target_field, transform))
        for const in spec.constantes:
            out.append(
                (f"constante:{const.target}", const.target, serialize_constant_transform(const)),
            )
        _append_fuente_y_ilustrativo(spec, out)
        return out
    out = [
        (
            col.fuente,
            col.target,
            ",".join(col.transform) if col.transform else None,
        )
        for col in spec.columnas
    ]
    for const in spec.constantes:
        out.append((f"constante:{const.target}", const.target, serialize_constant_transform(const)))
    _append_fuente_y_ilustrativo(spec, out)
    return out


def _latest_mapping_marker_row(channel_version_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, notes, created_at
                FROM field_mappings
                WHERE channel_version_id = %s
                  AND notes LIKE 'mapping_hash:%%'
                ORDER BY id DESC
                LIMIT 1
                """,
                (channel_version_id,),
            )
            row = cur.fetchone()
    return dict(row) if row else None


def load_latest_field_mapping_rows(channel_version_id: int) -> list[dict[str, Any]]:
    """Filas del último lote append-only (marcador mapping_hash + mismo created_at)."""
    marker = _latest_mapping_marker_row(channel_version_id)
    if not marker:
        return []
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT source_field, target_field, transform, notes, created_at
                FROM field_mappings
                WHERE channel_version_id = %s
                  AND created_at = %s
                ORDER BY id ASC
                """,
                (channel_version_id, marker["created_at"]),
            )
            return [dict(r) for r in cur.fetchall()]


def load_latest_fuente_block(channel_version_id: int) -> MappingFuente | None:
    """Bloque fuente del último mapeo persistido para el canal."""
    for row in load_latest_field_mapping_rows(channel_version_id):
        if str(row.get("source_field")) != FUENTE_BLOQUE_SOURCE:
            continue
        if not row.get("transform"):
            return None
        data = json.loads(str(row["transform"]))
        return MappingFuente.model_validate(data)
    return None
