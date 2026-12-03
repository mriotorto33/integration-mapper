"""Exportación en solo lectura de datos relevados (sin LLM)."""

from __future__ import annotations

import argparse
import csv
import io
import json
import logging
import os
import sys
import tempfile
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID

from app.db import connection
from app.integration.field_mappings_repository import (
    FUENTE_BLOQUE_SOURCE,
    META_ILUSTRATIVO_SOURCE,
    load_latest_field_mapping_rows,
    load_latest_fuente_block,
)
from app.integration.mapping import MappingFuente, parse_constant_transform, parse_ilustrativo_meta
from app.mcp.provenance import provenance_for_channel_version

logger = logging.getLogger(__name__)

CONTRAPARTE_COLUMNS = (
    "canonical_id",
    "nombre",
    "pais",
    "subtipo",
    "tax_id",
    "sitio_web",
    "valid_at",
)

CANAL_COLUMNS = (
    "contraparte",
    "tipo",
    "estado",
    "proposito",
    "evidencia_url",
    "fecha_verificacion",
)

CAMBIOS_COLUMNS = (
    "id",
    "run_id",
    "subject_type",
    "subject_id",
    "change_type",
    "before",
    "after",
    "detected_at",
)


def _iso_dt(value: object) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def _json_default(value: object) -> str:
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, UUID):
        return str(value)
    raise TypeError(f"no serializable: {type(value)}")


def _dumps_json(data: Any) -> bytes:
    text = json.dumps(
        data,
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
        default=_json_default,
    )
    return (text + "\n").encode("utf-8")


def _atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _write_csv(path: Path, columns: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(columns), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        out: dict[str, str] = {}
        for col in columns:
            val = row.get(col)
            if val is None:
                out[col] = ""
            elif col in ("before", "after") and not isinstance(val, str):
                out[col] = json.dumps(val, ensure_ascii=False, sort_keys=True, default=_json_default)
            else:
                out[col] = str(val)
        writer.writerow(out)
    _atomic_write(path, buf.getvalue().encode("utf-8"))


def _load_contrapartes() -> list[dict[str, Any]]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT lcv.canonical_id,
                       lcv.name AS nombre,
                       cp.country AS pais,
                       lcv.subtype AS subtipo,
                       lcv.tax_id,
                       lcv.website AS sitio_web,
                       lcv.valid_at
                FROM latest_counterparty_versions lcv
                JOIN counterparties cp ON cp.id = lcv.counterparty_id
                ORDER BY lcv.canonical_id
                """
            )
            rows = [dict(r) for r in cur.fetchall()]
    for row in rows:
        row["valid_at"] = _iso_dt(row.get("valid_at"))
    return rows


def _load_canales() -> list[dict[str, Any]]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT lcp.name AS contraparte,
                       lcv.type AS tipo,
                       lcv.status AS estado,
                       lcv.details,
                       lcv.id AS channel_version_id,
                       lcv.verified_at
                FROM latest_channel_versions lcv
                JOIN latest_counterparty_versions lcp ON lcp.canonical_id = lcv.canonical_id
                ORDER BY lcv.canonical_id, lcv.type
                """
            )
            raw = [dict(r) for r in cur.fetchall()]
    out: list[dict[str, Any]] = []
    for row in raw:
        details = row.pop("details") or {}
        proposito = None
        if isinstance(details, dict):
            proposito = details.get("proposito")
        prov = provenance_for_channel_version(int(row["channel_version_id"]))
        procedencia = prov.get("procedencia") or {}
        out.append(
            {
                "contraparte": row["contraparte"],
                "tipo": row["tipo"],
                "estado": row["estado"],
                "proposito": proposito,
                "evidencia_url": procedencia.get("source_url"),
                "fecha_verificacion": procedencia.get("verified_at")
                or _iso_dt(row.get("verified_at")),
            },
        )
    return out


def _load_cambios() -> list[dict[str, Any]]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id,
                       run_id,
                       subject_type,
                       subject_id,
                       change_type,
                       before,
                       after,
                       detected_at
                FROM change_log
                ORDER BY id
                """
            )
            rows = [dict(r) for r in cur.fetchall()]
    for row in rows:
        row["detected_at"] = _iso_dt(row.get("detected_at"))
    return rows


def _mapeo_desde_channel_version(
    *,
    channel_version_id: int,
    canonical_id: int,
    contraparte: str,
    canal: str,
) -> dict[str, Any]:
    """Último lote de field_mappings; misma semántica que integracion() del MCP (no API)."""
    batch_rows = load_latest_field_mapping_rows(channel_version_id)
    campos: list[dict[str, Any]] = []
    constantes: list[dict[str, Any]] = []
    fuente: MappingFuente | None = None
    ilustrativo: bool | None = None
    for row in batch_rows:
        src = str(row["source_field"])
        if src == META_ILUSTRATIVO_SOURCE:
            ilustrativo = parse_ilustrativo_meta(
                str(row["transform"]) if row.get("transform") is not None else None,
            )
            continue
        if src == FUENTE_BLOQUE_SOURCE:
            if row.get("transform"):
                fuente = MappingFuente.model_validate(json.loads(str(row["transform"])))
            continue
        if src.startswith("constante:"):
            valor, nota = parse_constant_transform(
                str(row["transform"]) if row.get("transform") is not None else None,
            )
            constantes.append(
                {
                    "target": row["target_field"],
                    "valor": valor,
                    "nota": nota,
                },
            )
            continue
        campos.append(
            {
                "source_field": src,
                "target_field": row["target_field"],
                "transform": row.get("transform"),
            },
        )
    if fuente is None and batch_rows:
        fuente = load_latest_fuente_block(channel_version_id)
    prov = provenance_for_channel_version(channel_version_id)
    return {
        "canonical_id": canonical_id,
        "contraparte": contraparte,
        "canal": canal,
        "channel_version_id": channel_version_id,
        "mapeo_disponible": bool(campos or constantes or fuente),
        "ilustrativo": ilustrativo,
        "campos": campos,
        "constantes": constantes,
        "fuente": fuente.model_dump() if fuente else None,
        "procedencia": prov.get("procedencia"),
    }


def _load_mapeos() -> list[dict[str, Any]]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT lcv.id AS channel_version_id,
                       lcv.canonical_id,
                       lcv.type AS canal,
                       lcp.name AS contraparte
                FROM latest_channel_versions lcv
                JOIN latest_counterparty_versions lcp ON lcp.canonical_id = lcv.canonical_id
                WHERE EXISTS (
                    SELECT 1 FROM field_mappings fm WHERE fm.channel_version_id = lcv.id
                )
                ORDER BY lcv.canonical_id, lcv.type
                """
            )
            rows = [dict(r) for r in cur.fetchall()]
    return [
        _mapeo_desde_channel_version(
            channel_version_id=int(row["channel_version_id"]),
            canonical_id=int(row["canonical_id"]),
            contraparte=str(row["contraparte"]),
            canal=str(row["canal"]),
        )
        for row in rows
    ]


def export_all(out_dir: Path) -> None:
    """Escribe contrapartes, canales, mapeos y cambios en out_dir (escritura atómica)."""
    contrapartes = _load_contrapartes()
    canales = _load_canales()
    cambios = _load_cambios()
    mapeos = _load_mapeos()

    _write_csv(out_dir / "contrapartes.csv", CONTRAPARTE_COLUMNS, contrapartes)
    _atomic_write(out_dir / "contrapartes.json", _dumps_json(contrapartes))
    _write_csv(out_dir / "canales.csv", CANAL_COLUMNS, canales)
    _atomic_write(out_dir / "canales.json", _dumps_json(canales))
    _atomic_write(out_dir / "mapeos.json", _dumps_json(mapeos))
    _write_csv(out_dir / "cambios.csv", CAMBIOS_COLUMNS, cambios)
    _atomic_write(out_dir / "cambios.json", _dumps_json(cambios))
    logger.info(
        "Exportación completada",
        extra={
            "component": "export",
            "out_dir": str(out_dir),
            "contrapartes": len(contrapartes),
            "canales": len(canales),
            "mapeos": len(mapeos),
            "cambios": len(cambios),
        },
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Exporta datos relevados (solo lectura)")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("exports"),
        help="Directorio destino (por defecto exports/)",
    )
    args = parser.parse_args(argv)
    from app.config import get_settings
    from app.db import close_pool, get_pool
    from app.logging import setup_logging

    setup_logging()
    get_pool(get_settings())
    try:
        export_all(args.out_dir)
        return 0
    except Exception:
        logger.exception("Exportación fallida", extra={"component": "export"})
        return 1
    finally:
        close_pool()


if __name__ == "__main__":
    sys.exit(main())