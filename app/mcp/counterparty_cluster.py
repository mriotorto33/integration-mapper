"""Ids de contraparte agrupados por fusión (canónica + fusionados)."""

from __future__ import annotations

from app.db import connection


def canonical_counterparty_id(counterparty_id: int) -> int:
    """Id canónico de la entidad (mismo id si no está fusionado)."""
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT canonical_id
                FROM counterparties_canonical
                WHERE id = %s
                LIMIT 1
                """,
                (counterparty_id,),
            )
            row = cur.fetchone()
    if not row:
        return counterparty_id
    return int(row["canonical_id"])


def counterparty_cluster_ids(canonical_id: int) -> list[int]:
    """Id canónico + todos los merged_id que apuntan a esa canónica."""
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.id
                FROM counterparties c
                JOIN counterparties_canonical cc ON cc.id = c.id
                WHERE cc.canonical_id = %s
                ORDER BY c.id
                """,
                (canonical_id,),
            )
            rows = cur.fetchall()
    return [int(r["id"]) for r in rows]


def find_channel_id_in_cluster(canonical_id: int, channel_type: str) -> int | None:
    """channel.id para el tipo dado en cualquier miembro del cluster (prefiere la canónica)."""
    cluster = counterparty_cluster_ids(canonical_id)
    if not cluster:
        return None
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id
                FROM channels
                WHERE counterparty_id = ANY(%s) AND type = %s
                ORDER BY CASE WHEN counterparty_id = %s THEN 0 ELSE 1 END, counterparty_id
                LIMIT 1
                """,
                (cluster, channel_type, canonical_id),
            )
            row = cur.fetchone()
    return int(row["id"]) if row else None


SQL_CHANNEL_EXISTS_ON_SAME_CANONICAL = """
    EXISTS (
        SELECT 1
        FROM channels ch2
        JOIN latest_channel_versions lcv2 ON lcv2.channel_id = ch2.id
        JOIN counterparties_canonical cc_ch ON cc_ch.id = ch2.counterparty_id
        WHERE cc_ch.canonical_id = cc.canonical_id
          AND ch2.type = %s
    )
"""