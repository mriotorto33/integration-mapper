"""Lógica de solo lectura de herramientas MCP (testeable sin transporte)."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Literal

from app.db import connection
from app.discovery.counterparty_search import query_matches_entity
from app.discovery.naming import normalize_name
from app.mcp.counterparty_cluster import (
    SQL_CHANNEL_EXISTS_ON_SAME_CANONICAL,
    canonical_counterparty_id,
    counterparty_cluster_ids,
    find_channel_id_in_cluster,
)
from app.integration.field_mappings_repository import (
    FUENTE_BLOQUE_SOURCE,
    META_ILUSTRATIVO_SOURCE,
    load_latest_field_mapping_rows,
    load_latest_fuente_block,
)
from app.integration.mapping import MappingFuente, parse_constant_transform, parse_ilustrativo_meta

ILUSTRATIVO_ADVERTENCIA = (
    "Mapeo ilustrativo: no está verificado contra un formato oficial publicado por la contraparte."
)
from app.mcp.errors import McpToolError
from app.mcp.pagination import MAX_LIMITE, clamp_limite, paginate_dict
from app.mcp.provenance import provenance_for_channel_version, provenance_for_counterparty_version
from app.mcp.resolver import resolve_contraparte
from app.mcp.subtype_map import parse_tipo_filter

CanalTipo = Literal["api", "email", "sftp", "db"]
PaisTipo = Literal["UY", "MX"]


def _fetch_buscar_rows(
    *,
    pais: PaisTipo | None = None,
    subtype: str | None = None,
    canal: CanalTipo | None = None,
    nombre: str | None = None,
) -> list[dict[str, Any]]:
    conditions = ["1=1"]
    params: list[Any] = []
    if pais:
        conditions.append("c.country = %s")
        params.append(pais.upper())
    if subtype:
        conditions.append("lcv.subtype = %s")
        params.append(subtype)
    if canal:
        conditions.append(SQL_CHANNEL_EXISTS_ON_SAME_CANONICAL)
        params.append(canal)
    where_sql = " AND ".join(conditions)
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT cc.canonical_id AS contraparte_id,
                       c.country,
                       c.slug,
                       c.kind,
                       lcv.name,
                       lcv.subtype,
                       lcv.id AS counterparty_version_id
                FROM counterparties c
                JOIN counterparties_canonical cc ON cc.id = c.id
                JOIN latest_counterparty_versions lcv ON lcv.canonical_id = cc.canonical_id
                WHERE cc.id = cc.canonical_id
                  AND {where_sql}
                ORDER BY c.country, lcv.name, cc.canonical_id
                """,
                params,
            )
            rows = [dict(r) for r in cur.fetchall()]

    if nombre and nombre.strip():
        alias_map: dict[int, list[str]] = {}
        if rows:
            cluster_ids: set[int] = set()
            for row in rows:
                cluster_ids.update(counterparty_cluster_ids(int(row["contraparte_id"])))
            with connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT counterparty_id, alias
                        FROM counterparty_aliases
                        WHERE counterparty_id = ANY(%s)
                        """,
                        (list(cluster_ids),),
                    )
                    for ar in cur.fetchall():
                        alias_map.setdefault(int(ar["counterparty_id"]), []).append(str(ar["alias"]))
                    cur.execute(
                        """
                        SELECT DISTINCT ON (counterparty_id)
                               counterparty_id,
                               name
                        FROM counterparty_versions
                        WHERE counterparty_id = ANY(%s)
                        ORDER BY counterparty_id, valid_at DESC, id DESC
                        """,
                        (list(cluster_ids),),
                    )
                    version_names: dict[int, list[str]] = {}
                    for vr in cur.fetchall():
                        version_names.setdefault(int(vr["counterparty_id"]), []).append(
                            str(vr["name"]),
                        )
        filtered: list[dict] = []
        for row in rows:
            canon_id = int(row["contraparte_id"])
            aliases: list[str] = []
            for cp_id in counterparty_cluster_ids(canon_id):
                aliases.extend(alias_map.get(cp_id, []))
                for ver_name in version_names.get(cp_id, []):
                    if ver_name != row["name"]:
                        aliases.append(ver_name)
            if query_matches_entity(
                nombre,
                country=str(row["country"]),
                name=str(row["name"]),
                aliases=aliases,
            ):
                filtered.append(row)
        rows = filtered
    return rows


def _channel_types_for_counterparty(counterparty_id: int) -> list[str]:
    canonical_id = canonical_counterparty_id(counterparty_id)
    cluster = counterparty_cluster_ids(canonical_id)
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT DISTINCT ch.type
                FROM channels ch
                JOIN latest_channel_versions lcv ON lcv.channel_id = ch.id
                WHERE ch.counterparty_id = ANY(%s)
                ORDER BY ch.type
                """,
                (cluster,),
            )
            return [str(r["type"]) for r in cur.fetchall()]


def _buscar_sugerencia(
    *,
    pais: PaisTipo | None,
    subtype: str | None,
    canal: CanalTipo | None,
    nombre: str | None,
) -> dict[str, Any]:
    filtros_activos = {
        k: v
        for k, v in {
            "pais": pais,
            "tipo": subtype,
            "canal": canal,
            "nombre": nombre.strip() if nombre and nombre.strip() else None,
        }.items()
        if v
    }
    conteos: dict[str, Any] = {}
    if pais:
        conteos["pais"] = {
            "valor": pais,
            "total": len(_fetch_buscar_rows(pais=pais)),
        }
    if subtype:
        conteos["tipo"] = {
            "valor": subtype,
            "total": len(_fetch_buscar_rows(subtype=subtype)),
        }
    if canal:
        conteos["canal"] = {
            "valor": canal,
            "total": len(_fetch_buscar_rows(canal=canal)),
        }
    if nombre and nombre.strip():
        conteos["nombre"] = {
            "valor": nombre.strip(),
            "total": len(_fetch_buscar_rows(nombre=nombre)),
        }

    ejemplo: dict[str, Any] | None = None
    for filt_key, fetch_kw in (
        ("pais", {"pais": pais}),
        ("tipo", {"subtype": subtype}),
        ("canal", {"canal": canal}),
        ("nombre", {"nombre": nombre}),
    ):
        if filt_key == "pais" and not pais:
            continue
        if filt_key == "tipo" and not subtype:
            continue
        if filt_key == "canal" and not canal:
            continue
        if filt_key == "nombre" and not (nombre and nombre.strip()):
            continue
        partial = _fetch_buscar_rows(**fetch_kw)
        if partial:
            row = partial[0]
            cp_id = int(row["contraparte_id"])
            ejemplo = {
                "nombre": str(row["name"]),
                "pais": str(row["country"]),
                "subtype": row.get("subtype"),
                "canales": _channel_types_for_counterparty(cp_id),
                "desde_filtro": filt_key,
            }
            break

    partes = [
        f"Ninguna contraparte cumple todos los filtros activos ({filtros_activos}).",
    ]
    for key, payload in conteos.items():
        partes.append(f"Con solo {key}={payload['valor']!r}: {payload['total']} resultado(s).")
    if ejemplo:
        partes.append(
            f"Ejemplo: {ejemplo['nombre']!r} ({ejemplo['pais']}, subtype={ejemplo.get('subtype')!r}, "
            f"canales={ejemplo.get('canales')})."
        )
    return {
        "mensaje": " ".join(partes),
        "conteos_por_filtro_activo": conteos,
        "ejemplo": ejemplo,
    }


def buscar_contrapartes(
    *,
    nombre: str | None = None,
    pais: PaisTipo | None = None,
    tipo: str | None = None,
    canal: CanalTipo | None = None,
    limite: int = 20,
    offset: int = 0,
) -> dict[str, Any]:
    """
    Busca contrapartes canónicas con filtros combinables.

    Ejemplo: nombre=None, pais='MX', tipo='bank', canal='api' → bancos mexicanos con API activa.
    """
    try:
        subtype = parse_tipo_filter(tipo)
    except ValueError as exc:
        raise McpToolError(str(exc), "Corregí el parámetro `tipo` e intentá de nuevo.") from exc

    limite = clamp_limite(limite)
    offset = max(0, offset)
    rows = _fetch_buscar_rows(pais=pais, subtype=subtype, canal=canal, nombre=nombre)
    total = len(rows)
    page = rows[offset : offset + limite]
    items: list[dict[str, Any]] = []
    for row in page:
        prov = provenance_for_counterparty_version(int(row["counterparty_version_id"]))
        items.append(
            {
                "contraparte_id": int(row["contraparte_id"]),
                "nombre": str(row["name"]),
                "pais": str(row["country"]),
                "slug": str(row["slug"]),
                "kind": str(row["kind"]),
                "subtype": row.get("subtype"),
                "afirmacion": f"Contraparte {row['name']!s} ({row['country']}) en el mapa IntegrationMapper.",
                **prov,
            },
        )
    out = paginate_dict(total=total, limite=limite, offset=offset, items=items)
    if total == 0 and (pais or subtype or canal or (nombre and nombre.strip())):
        out["sugerencia"] = _buscar_sugerencia(
            pais=pais,
            subtype=subtype,
            canal=canal,
            nombre=nombre,
        )
    return out


def canales(contraparte: str) -> dict[str, Any]:
    """Lista canales conocidos de una contraparte. Ejemplo: contraparte='BCU'."""
    resolved = resolve_contraparte(contraparte)
    cluster = counterparty_cluster_ids(resolved.counterparty_id)
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT ch.id AS channel_id,
                       ch.type,
                       lcv.id AS channel_version_id,
                       lcv.status,
                       lcv.verified_at,
                       lcv.details
                FROM channels ch
                JOIN latest_channel_versions lcv ON lcv.channel_id = ch.id
                WHERE ch.counterparty_id = ANY(%s)
                ORDER BY ch.type, ch.counterparty_id
                """,
                (cluster,),
            )
            rows = [dict(r) for r in cur.fetchall()]

    items: list[dict[str, Any]] = []
    for row in rows:
        prov = provenance_for_channel_version(int(row["channel_version_id"]))
        details = row.get("details") or {}
        proposito = details.get("proposito") if isinstance(details, dict) else None
        nota = details.get("notes") if isinstance(details, dict) else None
        if nota is not None:
            nota = str(nota).strip() or None
        verified = row.get("verified_at")
        afirm_parts = [
            f"Canal {row['type']!s} en estado {row['status']!s}",
        ]
        if proposito and str(proposito) != "desconocido":
            afirm_parts.append(f"propósito {proposito!s}")
        if nota:
            afirm_parts.append(f"nota: {nota}")
        items.append(
            {
                "tipo": str(row["type"]),
                "estado": str(row["status"]),
                "proposito": proposito,
                "nota": nota,
                "afirmacion": "; ".join(afirm_parts) + ".",
                "fecha_verificacion": verified.isoformat() if verified else None,
                **prov,
            },
        )
    return {
        "contraparte_id": resolved.counterparty_id,
        "nombre": resolved.canonical_name,
        "pais": resolved.country,
        "canales": items,
    }


def integracion(contraparte: str, canal: str) -> dict[str, Any]:
    """Guía API o mapeo declarativo. Ejemplo: integracion('Fintoc', 'api')."""
    channel = canal.strip().lower()
    if channel not in ("api", "email", "sftp", "db"):
        raise McpToolError(
            mensaje=f"Canal {canal!r} no soportado.",
            como_corregir="Usá uno de: api, email, sftp, db.",
        )
    resolved = resolve_contraparte(contraparte)
    ch_id = find_channel_id_in_cluster(resolved.counterparty_id, channel)
    if ch_id is None:
        raise McpToolError(
            mensaje=f"La contraparte {resolved.canonical_name!r} no tiene canal {channel!r} registrado.",
            como_corregir="Consultá canales(contraparte) para ver tipos disponibles.",
        )

    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id FROM latest_channel_versions
                WHERE channel_id = %s
                LIMIT 1
                """,
                (ch_id,),
            )
            cv = cur.fetchone()
    if not cv:
        raise McpToolError(
            mensaje="No hay channel_version para este canal.",
            como_corregir="Ejecutá el relevamiento de descubrimiento.",
        )
    cv_id = int(cv["id"])

    if channel == "api":
        with connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT flow_markdown, code_python, created_at
                    FROM integration_guides
                    WHERE channel_version_id = %s
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (cv_id,),
                )
                guide = cur.fetchone()
        if not guide:
            return {
                "contraparte_id": resolved.counterparty_id,
                "nombre": resolved.canonical_name,
                "canal": channel,
                "guia_disponible": False,
                "mensaje": "No hay guía de integración API persistida para este canal.",
                "guia_markdown": None,
                "codigo_python": None,
                "campos": [],
                "constantes": [],
                "fuente": None,
            }
        prov = provenance_for_channel_version(cv_id)
        return {
            "contraparte_id": resolved.counterparty_id,
            "nombre": resolved.canonical_name,
            "canal": channel,
            "guia_disponible": True,
            "guia_markdown": str(guide["flow_markdown"]),
            "codigo_python": str(guide["code_python"]),
            "generado_en": guide["created_at"].isoformat() if guide.get("created_at") else None,
            "campos": [],
            "constantes": [],
            "fuente": None,
            **prov,
        }

    all_rows = load_latest_field_mapping_rows(cv_id)
    if not all_rows:
        with connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM field_mappings WHERE channel_version_id = %s LIMIT 1",
                    (cv_id,),
                )
                any_row = cur.fetchone()
        if not any_row:
            fuente = load_latest_fuente_block(cv_id)
            return {
                "contraparte_id": resolved.counterparty_id,
                "nombre": resolved.canonical_name,
                "canal": channel,
                "mapeo_disponible": False,
                "mensaje": "No hay field_mappings cargados para este canal (ejecutá app.integration.load_mappings --apply).",
                "campos": [],
                "constantes": [],
                "fuente": fuente.model_dump() if fuente else None,
            }

    batch_rows = all_rows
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
                    "afirmacion": f"Constante de mapeo hacia {row['target_field']}.",
                },
            )
            continue
        campos.append(
            {
                "source_field": src,
                "target_field": row["target_field"],
                "transform": row.get("transform"),
                "afirmacion": f"Campo {src} → {row['target_field']}.",
            },
        )

    if fuente is None:
        fuente = load_latest_fuente_block(cv_id)

    prov = provenance_for_channel_version(cv_id)
    out: dict[str, Any] = {
        "contraparte_id": resolved.counterparty_id,
        "nombre": resolved.canonical_name,
        "canal": channel,
        "mapeo_disponible": bool(campos or constantes or fuente),
        "ilustrativo": ilustrativo,
        "campos": campos,
        "constantes": constantes,
        "fuente": fuente.model_dump() if fuente else None,
        **prov,
    }
    if ilustrativo is True:
        out["advertencia"] = ILUSTRATIVO_ADVERTENCIA
    return out


_CAMBIOS_SELECT = """
    SELECT cl.id,
           cl.change_type,
           cl.subject_type,
           cl.subject_id,
           cl.before,
           cl.after,
           cl.detected_at,
           cl.run_id
    FROM change_log cl
"""


def _cambios_item_from_row(row: dict[str, Any]) -> dict[str, Any]:
    detected = row.get("detected_at")
    return {
        "change_type": str(row["change_type"]),
        "subject_type": str(row["subject_type"]),
        "subject_id": int(row["subject_id"]),
        "afirmacion": f"Cambio {row['change_type']} en {row['subject_type']} id={row['subject_id']}.",
        "before": row.get("before"),
        "after": row.get("after"),
        "detected_at": detected.isoformat() if detected else None,
        "procedencia": {"source_url": None, "verified_at": detected.isoformat() if detected else None},
        "cita": None,
    }


def _fetch_cambios_recientes(
    *,
    desde_dt: datetime,
    subject_types: tuple[str, ...],
    limit: int | None = None,
) -> list[dict[str, Any]]:
    if not subject_types:
        return []
    placeholders = ", ".join(["%s"] * len(subject_types))
    sql = (
        _CAMBIOS_SELECT
        + f"""
    WHERE cl.detected_at >= %s
      AND cl.subject_type IN ({placeholders})
    ORDER BY cl.detected_at DESC, cl.id DESC
    """
    )
    params: list[Any] = [desde_dt, *subject_types]
    if limit is not None:
        sql += " LIMIT %s"
        params.append(limit)
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return [dict(r) for r in cur.fetchall()]


def _count_cambios_recientes(*, desde_dt: datetime, subject_types: tuple[str, ...]) -> int:
    if not subject_types:
        return 0
    placeholders = ", ".join(["%s"] * len(subject_types))
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT COUNT(*)::int AS n
                FROM change_log cl
                WHERE cl.detected_at >= %s
                  AND cl.subject_type IN ({placeholders})
                """,
                (desde_dt, *subject_types),
            )
            return int(cur.fetchone()["n"])


def cambios_recientes(desde: str, *, incluir_contrapartes: bool = True) -> dict[str, Any]:
    """Cambios de canales (y opcionalmente contrapartes) desde una fecha ISO."""
    try:
        if "T" not in desde:
            desde_dt = datetime.fromisoformat(f"{desde}T00:00:00")
        else:
            desde_dt = datetime.fromisoformat(desde.replace("Z", "+00:00"))
    except ValueError as exc:
        raise McpToolError(
            mensaje=f"Fecha desde inválida: {desde!r}.",
            como_corregir="Usá formato ISO, por ejemplo 2026-11-01 o 2026-11-01T12:00:00.",
        ) from exc

    canal_types = ("channel", "channel_version")
    total_canales = _count_cambios_recientes(desde_dt=desde_dt, subject_types=canal_types)
    canal_rows = _fetch_cambios_recientes(
        desde_dt=desde_dt,
        subject_types=canal_types,
        limit=MAX_LIMITE,
    )

    total_contrapartes = 0
    contraparte_rows: list[dict[str, Any]] = []
    if incluir_contrapartes:
        total_contrapartes = _count_cambios_recientes(desde_dt=desde_dt, subject_types=("counterparty",))
        restante = max(0, MAX_LIMITE - len(canal_rows))
        if restante:
            contraparte_rows = _fetch_cambios_recientes(
                desde_dt=desde_dt,
                subject_types=("counterparty",),
                limit=restante,
            )

    total = total_canales + (total_contrapartes if incluir_contrapartes else 0)
    items = [_cambios_item_from_row(r) for r in canal_rows + contraparte_rows]
    devueltos = len(items)
    truncado = total > devueltos
    out: dict[str, Any] = {
        "desde": desde_dt.isoformat(),
        "total": total,
        "devueltos": devueltos,
        "truncado": truncado,
        "incluir_contrapartes": incluir_contrapartes,
        "items": items,
    }
    if truncado:
        out["sugerencia"] = (
            f"Hay {total} cambios desde esa fecha y solo se devuelven {MAX_LIMITE} "
            f"(canales primero{'' if incluir_contrapartes else '; contrapartes excluidas'}). "
            "Acotá `desde`, poné `incluir_contrapartes=false` o consultá por lotes con fechas más recientes."
        )
    return out