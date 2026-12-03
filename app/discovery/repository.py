"""Persistencia append-only del relevamiento."""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

logger = logging.getLogger(__name__)

from psycopg.types.json import Jsonb

from app.db import connection
from app.discovery.alias_catalog import load_alias_catalog
from app.discovery.counterparty_identity import (
    all_name_forms,
    canonical_slug_for_name,
    normalized_alias_forms,
)
from app.discovery.naming import normalize_name, slug_from_name


def slugify(name: str, *, country: str | None = None) -> str:
    if country:
        return canonical_slug_for_name(name, country=country)
    return slug_from_name(name)


def create_survey_run(config: dict[str, Any]) -> int:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO survey_runs (status, config)
                VALUES ('running', %s)
                RETURNING id
                """,
                (Jsonb(config),),
            )
            row = cur.fetchone()
        conn.commit()
    return int(row["id"])


def finish_survey_run(run_id: int, status: str, config: dict[str, Any]) -> None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE survey_runs
                SET status = %s, finished_at = now(), config = %s
                WHERE id = %s
                """,
                (status, Jsonb(config), run_id),
            )
        conn.commit()


def upsert_source(url: str, kind: str, country: str, notes: str) -> int:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO sources (url, kind, country, notes)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (url) DO UPDATE SET
                    kind = EXCLUDED.kind,
                    country = EXCLUDED.country,
                    notes = EXCLUDED.notes
                RETURNING id
                """,
                (url, kind, country.upper(), notes),
            )
            row = cur.fetchone()
        conn.commit()
    return int(row["id"])


def source_url_registered(url: str) -> bool:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM sources WHERE url = %s", (url,))
            return cur.fetchone() is not None


def find_counterparty_by_slug(country: str, slug: str) -> int | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id FROM counterparties
                WHERE country = %s AND slug = %s
                """,
                (country.upper(), slug),
            )
            row = cur.fetchone()
    return int(row["id"]) if row else None


def find_counterparty_by_alias(country: str, alias_normalizado: str) -> int | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT ca.counterparty_id AS id
                FROM counterparty_aliases ca
                JOIN counterparties c ON c.id = ca.counterparty_id
                WHERE c.country = %s AND ca.alias_normalizado = %s
                LIMIT 1
                """,
                (country.upper(), alias_normalizado),
            )
            row = cur.fetchone()
    if row:
        return int(row["id"])
    return None


def get_or_create_counterparty(slug: str, country: str, kind: str) -> int:
    country_u = country.upper()
    existing = find_counterparty_by_slug(country_u, slug)
    if existing is not None:
        return existing
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO counterparties (slug, country, kind)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (slug, country_u, kind),
            )
            row = cur.fetchone()
        conn.commit()
    return int(row["id"])


def insert_counterparty_alias(
    *,
    counterparty_id: int,
    alias: str,
    alias_normalizado: str,
    run_id: int | None,
    source_url: str | None,
) -> None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO counterparty_aliases
                    (counterparty_id, alias, alias_normalizado, run_id, source_url)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (counterparty_id, alias_normalizado) DO NOTHING
                """,
                (counterparty_id, alias, alias_normalizado, run_id, source_url),
            )
        conn.commit()


def record_name_aliases(
    counterparty_id: int,
    name: str,
    *,
    country: str,
    run_id: int,
    source_url: str,
) -> None:
    country_u = country.upper()
    for alias in all_name_forms(name):
        norm = normalize_name(alias, country=country_u)
        if not norm:
            continue
        insert_counterparty_alias(
            counterparty_id=counterparty_id,
            alias=alias,
            alias_normalizado=norm,
            run_id=run_id,
            source_url=source_url,
        )


class CounterpartyNotFoundError(Exception):
    """Contraparte inexistente (no se crea desde integración)."""


def resolve_existing_counterparty_id(*, country: str, name: str) -> int:
    """Resuelve contraparte por slug/alias/catálogo; error si no existe."""
    country_u = country.upper()
    catalog = load_alias_catalog()
    slug = canonical_slug_for_name(name, country=country_u, catalog=catalog)

    cp_id = find_counterparty_by_slug(country_u, slug)
    if cp_id is None:
        for norm in normalized_alias_forms(name, country=country_u):
            cp_id = find_counterparty_by_alias(country_u, norm)
            if cp_id is not None:
                break

    if cp_id is None:
        group = catalog.find_group(country_u, name)
        if group is not None:
            cp_id = find_counterparty_by_slug(country_u, group.canonical_slug())

    if cp_id is None:
        raise CounterpartyNotFoundError(
            f"No existe contraparte {name!r} en {country_u}. "
            "Ejecutá el relevamiento de descubrimiento antes de registrar el canal desde la especificación API."
        )
    return cp_id


def find_channel_id(counterparty_id: int, channel_type: str) -> int | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id FROM channels
                WHERE counterparty_id = %s AND type = %s
                """,
                (counterparty_id, channel_type),
            )
            row = cur.fetchone()
    return int(row["id"]) if row else None


def resolve_counterparty_id(
    *,
    country: str,
    kind: str,
    name: str,
    run_id: int,
    source_url: str,
) -> int:
    country_u = country.upper()
    catalog = load_alias_catalog()
    slug = canonical_slug_for_name(name, country=country_u, catalog=catalog)

    cp_id = find_counterparty_by_slug(country_u, slug)
    if cp_id is None:
        for norm in normalized_alias_forms(name, country=country_u):
            cp_id = find_counterparty_by_alias(country_u, norm)
            if cp_id is not None:
                break

    if cp_id is None:
        group = catalog.find_group(country_u, name)
        if group is not None:
            cp_id = find_counterparty_by_slug(country_u, group.canonical_slug())

    if cp_id is None:
        cp_id = get_or_create_counterparty(slug, country_u, kind)

    record_name_aliases(cp_id, name, country=country_u, run_id=run_id, source_url=source_url)
    return cp_id


def latest_counterparty_snapshot(counterparty_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT name, subtype, tax_id, website
                FROM latest_counterparty_versions
                WHERE canonical_id = (
                    SELECT canonical_id FROM counterparties_canonical WHERE id = %s
                )
                LIMIT 1
                """,
                (counterparty_id,),
            )
            row = cur.fetchone()
    return dict(row) if row else None


def latest_display_counterparty_version(counterparty_id: int) -> dict[str, Any] | None:
    """Fila que gana en latest_counterparty_versions para el canonical_id dado."""
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT lcv.id,
                       lcv.counterparty_id,
                       lcv.canonical_id,
                       lcv.name,
                       lcv.subtype,
                       lcv.tax_id,
                       lcv.website
                FROM latest_counterparty_versions lcv
                WHERE lcv.canonical_id = (
                    SELECT canonical_id FROM counterparties_canonical WHERE id = %s
                )
                LIMIT 1
                """,
                (counterparty_id,),
            )
            row = cur.fetchone()
    return dict(row) if row else None


def copy_counterparty_version_evidence(
    *,
    source_version_id: int,
    target_version_id: int,
) -> int:
    """Copia evidencia append-only para que la nueva versión mantenga source_priority."""
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO evidence
                    (subject_type, subject_version_id, claim, source_url,
                     quote, content_hash, quote_verified, fetched_at)
                SELECT subject_type, %s, claim, source_url,
                       quote, content_hash, quote_verified, now()
                FROM evidence
                WHERE subject_type = 'counterparty_version'
                  AND subject_version_id = %s
                """,
                (target_version_id, source_version_id),
            )
            n = cur.rowcount
        conn.commit()
    return int(n)


def touch_counterparty_version_valid_at(version_id: int) -> None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE counterparty_versions SET valid_at = now() WHERE id = %s",
                (version_id,),
            )
        conn.commit()


def insert_counterparty_version(
    *,
    counterparty_id: int,
    run_id: int,
    name: str,
    subtype: str,
    tax_id: str | None,
    website: str | None,
) -> int:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO counterparty_versions
                    (counterparty_id, run_id, name, subtype, tax_id, website)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (counterparty_id, run_id, name, subtype, tax_id, website),
            )
            row = cur.fetchone()
        conn.commit()
    return int(row["id"])


def get_or_create_channel(counterparty_id: int, channel_type: str) -> tuple[int, bool]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO channels (counterparty_id, type)
                VALUES (%s, %s)
                ON CONFLICT (counterparty_id, type) DO NOTHING
                RETURNING id
                """,
                (counterparty_id, channel_type),
            )
            row = cur.fetchone()
            created = row is not None
            if not created:
                cur.execute(
                    "SELECT id FROM channels WHERE counterparty_id = %s AND type = %s",
                    (counterparty_id, channel_type),
                )
                row = cur.fetchone()
        conn.commit()
    return int(row["id"]), created


def latest_channel_snapshot(channel_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT status, details
                FROM latest_channel_versions
                WHERE channel_id = %s
                LIMIT 1
                """,
                (channel_id,),
            )
            row = cur.fetchone()
    return dict(row) if row else None


def insert_channel_version(
    *,
    channel_id: int,
    run_id: int,
    status: str,
    details: dict[str, Any],
) -> int:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO channel_versions (channel_id, run_id, status, details)
                VALUES (%s, %s, %s, %s)
                RETURNING id
                """,
                (channel_id, run_id, status, Jsonb(details)),
            )
            row = cur.fetchone()
        conn.commit()
    return int(row["id"])


def insert_evidence(
    *,
    subject_type: str,
    subject_version_id: int,
    claim: str,
    source_url: str,
    quote: str,
    content_hash: str,
    quote_verified: bool,
) -> None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO evidence
                    (subject_type, subject_version_id, claim, source_url,
                     quote, content_hash, quote_verified)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    subject_type,
                    subject_version_id,
                    claim,
                    source_url,
                    quote,
                    content_hash,
                    quote_verified,
                ),
            )
        conn.commit()
    if not source_url_registered(source_url):
        logger.warning(
            "versión con source_url ausente en sources",
            extra={
                "source_url": source_url,
                "subject_type": subject_type,
                "subject_version_id": subject_version_id,
            },
        )


def insert_change_log(
    *,
    run_id: int,
    subject_type: str,
    subject_id: int,
    change_type: str,
    before: dict[str, Any] | None,
    after: dict[str, Any] | None,
    cur: Any | None = None,
) -> None:
    sql = """
        INSERT INTO change_log
            (run_id, subject_type, subject_id, change_type, before, after)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    params = (run_id, subject_type, subject_id, change_type, Jsonb(before), Jsonb(after))
    if cur is not None:
        cur.execute(sql, params)
        return
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()


def fingerprint_counterparty(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def count_coverage() -> dict[str, Any]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.country, c.kind, COUNT(DISTINCT lcv.canonical_id) AS n
                FROM counterparties c
                JOIN counterparties_canonical cc ON cc.id = c.id
                JOIN latest_counterparty_versions lcv ON lcv.canonical_id = cc.canonical_id
                GROUP BY c.country, c.kind
                ORDER BY c.country, c.kind
                """
            )
            by_country_kind = [dict(r) for r in cur.fetchall()]

            cur.execute(
                """
                SELECT ch.type, COUNT(DISTINCT ch.id) AS n
                FROM channels ch
                JOIN latest_channel_versions lcv ON lcv.channel_id = ch.id
                WHERE lcv.status = 'active'
                GROUP BY ch.type
                ORDER BY ch.type
                """
            )
            channels_by_type = [dict(r) for r in cur.fetchall()]

            cur.execute(
                """
                SELECT COUNT(DISTINCT lcv.canonical_id) AS erps
                FROM counterparties c
                JOIN counterparties_canonical cc ON cc.id = c.id
                JOIN latest_counterparty_versions lcv ON lcv.canonical_id = cc.canonical_id
                WHERE c.kind = 'management_system' AND lcv.subtype = 'erp'
                """
            )
            erps = int(cur.fetchone()["erps"])

            cur.execute(
                """
                SELECT c.country, COUNT(DISTINCT lcv.canonical_id) AS n
                FROM counterparties c
                JOIN counterparties_canonical cc ON cc.id = c.id
                JOIN latest_counterparty_versions lcv ON lcv.canonical_id = cc.canonical_id
                GROUP BY c.country
                """
            )
            by_country = {r["country"]: int(r["n"]) for r in cur.fetchall()}
    active_channels = {row["type"]: int(row["n"]) for row in channels_by_type}
    return {
        "by_country_kind": by_country_kind,
        "channels_active_by_type": active_channels,
        "erps": erps,
        "uy_counterparties": by_country.get("UY", 0),
        "mx_counterparties": by_country.get("MX", 0),
        "minimums": {
            "uy_6": by_country.get("UY", 0) >= 6,
            "mx_4": by_country.get("MX", 0) >= 4,
            "all_channels": all(active_channels.get(t, 0) >= 1 for t in ("api", "email", "sftp", "db")),
            "erps_2": erps >= 2,
        },
    }


def insert_counterparty_merge(
    *,
    merged_id: int,
    canonical_id: int,
    reason: str,
    run_id: int,
) -> None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO counterparty_merges (merged_id, canonical_id, reason, run_id)
                VALUES (%s, %s, %s, %s)
                """,
                (merged_id, canonical_id, reason, run_id),
            )
        conn.commit()


def load_counterparty_records() -> list:
    from app.discovery.consolidate_core import CounterpartyRecord

    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.id, c.country, c.slug, c.kind,
                       lcv.name, lcv.subtype,
                       COALESCE(vc.n, 0) AS version_count,
                       COALESCE(reg.has_registry, FALSE) AS has_registry
                FROM counterparties c
                LEFT JOIN LATERAL (
                    SELECT cv.name, cv.subtype
                    FROM counterparty_versions cv
                    WHERE cv.counterparty_id = c.id
                    ORDER BY (
                        SELECT COALESCE(
                            MAX(
                                CASE
                                    WHEN s.kind = 'registry' THEN 3
                                    WHEN s.kind = 'evidence' THEN 2
                                    ELSE 1
                                END
                            ),
                            1
                        )
                        FROM evidence e
                        LEFT JOIN sources s ON s.url = e.source_url
                        WHERE e.subject_type = 'counterparty_version'
                          AND e.subject_version_id = cv.id
                    ) DESC,
                    cv.valid_at DESC,
                    cv.id DESC
                    LIMIT 1
                ) lcv ON TRUE
                LEFT JOIN LATERAL (
                    SELECT BOOL_OR(s.kind = 'registry') AS has_registry
                    FROM counterparty_versions cv
                    JOIN evidence e ON e.subject_type = 'counterparty_version'
                                   AND e.subject_version_id = cv.id
                    JOIN sources s ON s.url = e.source_url
                    WHERE cv.counterparty_id = c.id
                ) reg ON TRUE
                LEFT JOIN LATERAL (
                    SELECT COUNT(*)::int AS n
                    FROM counterparty_versions cv
                    WHERE cv.counterparty_id = c.id
                ) vc ON TRUE
                WHERE NOT EXISTS (
                    SELECT 1 FROM counterparty_merges_latest m WHERE m.merged_id = c.id
                )
                ORDER BY c.country, c.slug, c.id
                """
            )
            base_rows = [dict(row) for row in cur.fetchall()]

            sources_by_cp: dict[int, dict[str, Any]] = {}
            cur.execute(
                """
                SELECT cv.counterparty_id AS id,
                       array_agg(DISTINCT COALESCE(s.kind, 'unknown')) AS kinds,
                       array_agg(DISTINCT e.source_url) AS urls
                FROM counterparty_versions cv
                JOIN evidence e ON e.subject_type = 'counterparty_version'
                               AND e.subject_version_id = cv.id
                LEFT JOIN sources s ON s.url = e.source_url
                GROUP BY cv.counterparty_id
                """
            )
            for row in cur.fetchall():
                kinds = row.get("kinds") or []
                registry = "registry" if "registry" in kinds else "evidence" if "evidence" in kinds else "unknown"
                sources_by_cp[int(row["id"])] = {
                    "kind": registry,
                    "urls": list(row.get("urls") or [])[:5],
                }

    out: list[CounterpartyRecord] = []
    for row in base_rows:
        meta = sources_by_cp.get(int(row["id"]), {})
        out.append(
            CounterpartyRecord(
                id=int(row["id"]),
                country=str(row["country"]),
                slug=str(row["slug"]),
                kind=str(row["kind"]),
                name=str(row.get("name") or row["slug"]),
                subtype=row.get("subtype"),
                source_kind=str(meta.get("kind", "unknown")),
                has_registry=bool(row.get("has_registry")),
                version_count=int(row["version_count"]),
                sources=list(meta.get("urls", [])),
            )
        )
    return out


def existing_merge_pairs() -> set[tuple[int, int]]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT merged_id, canonical_id FROM counterparty_merges_latest",
            )
            rows = cur.fetchall()
    return {(int(r["merged_id"]), int(r["canonical_id"])) for r in rows}


def apply_consolidation_plan(plan) -> None:
    from app.discovery.consolidate_core import merge_pairs_are_idempotent

    run_id = create_survey_run({"consolidate": True, "merges_planned": len(plan.merges)})
    try:
        existing = existing_merge_pairs()
        merges = merge_pairs_are_idempotent(existing, plan.merges)
        if not merges and not plan.aliases_to_add:
            finish_survey_run(run_id, "success", {"applied": 0})
            return
        with connection() as conn:
            with conn.cursor() as cur:
                for action in merges:
                    cur.execute(
                        """
                        INSERT INTO counterparty_merges
                            (merged_id, canonical_id, reason, run_id)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (action.merged_id, action.canonical_id, action.reason, run_id),
                    )
                    cur.execute(
                        """
                        INSERT INTO change_log
                            (run_id, subject_type, subject_id, change_type, before, after)
                        VALUES (%s, 'counterparty', %s, 'modified', %s, %s)
                        """,
                        (
                            run_id,
                            action.merged_id,
                            Jsonb({"merged_id": action.merged_id, "name": action.merged_name}),
                            Jsonb(
                                {
                                    "canonical_id": action.canonical_id,
                                    "name": action.canonical_name,
                                    "reason": action.reason,
                                }
                            ),
                        ),
                    )
                for cp_id, alias, alias_norm in plan.aliases_to_add:
                    cur.execute(
                        """
                        INSERT INTO counterparty_aliases
                            (counterparty_id, alias, alias_normalizado, run_id)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (counterparty_id, alias_normalizado) DO NOTHING
                        """,
                        (cp_id, alias, alias_norm, run_id),
                    )
            conn.commit()
        finish_survey_run(run_id, "success", {"applied": len(merges)})
    except Exception:
        finish_survey_run(run_id, "failed", {"error": "consolidate_apply_failed"})
        raise


def search_counterparties(
    query: str,
    *,
    country: str | None = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    from app.discovery.counterparty_search import CounterpartySearchHit, dedupe_hits, query_matches_entity

    params: list[Any] = []
    country_filter = ""
    if country:
        country_filter = " AND c.country = %s"
        params.append(country.upper())

    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT cc.canonical_id,
                       c.country,
                       c.kind,
                       c.slug,
                       lcv.name,
                       lcv.subtype,
                       COALESCE(array_agg(DISTINCT ca.alias) FILTER (WHERE ca.alias IS NOT NULL), '{{}}') AS aliases
                FROM counterparties_canonical cc
                JOIN counterparties c ON c.id = cc.canonical_id
                JOIN latest_counterparty_versions lcv ON lcv.canonical_id = cc.canonical_id
                LEFT JOIN counterparty_aliases ca ON ca.counterparty_id = cc.canonical_id
                WHERE 1=1 {country_filter}
                GROUP BY cc.canonical_id, c.country, c.kind, c.slug, lcv.name, lcv.subtype
                ORDER BY c.country, c.slug
                LIMIT 500
                """,
                params,
            )
            rows = [dict(r) for r in cur.fetchall()]

    hits: list[CounterpartySearchHit] = []
    for row in rows:
        aliases = list(row.get("aliases") or [])
        if not query_matches_entity(
            query,
            country=str(row["country"]),
            name=str(row["name"]),
            aliases=aliases,
        ):
            continue
        hits.append(
            CounterpartySearchHit(
                canonical_id=int(row["canonical_id"]),
                country=str(row["country"]),
                kind=str(row["kind"]),
                slug=str(row["slug"]),
                name=str(row["name"]),
                subtype=row.get("subtype"),
                aliases=aliases,
            )
        )
    deduped = dedupe_hits(hits)[:limit]
    return [
        {
            "canonical_id": h.canonical_id,
            "country": h.country,
            "kind": h.kind,
            "slug": h.slug,
            "name": h.name,
            "subtype": h.subtype,
            "aliases": h.aliases,
        }
        for h in deduped
    ]