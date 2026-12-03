"""Persistencia de ciclos del scheduler."""

from __future__ import annotations

from typing import Any, Literal

from app.db import connection

CycleStatus = Literal["running", "success", "partial", "failed"]

SCHEDULER_ADVISORY_LOCK_KEY = 8_230_010_042


def start_cycle() -> int:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO scheduler_cycles (status)
                VALUES ('running')
                RETURNING id
                """,
            )
            cycle_id = int(cur.fetchone()["id"])
        conn.commit()
    return cycle_id


def finish_cycle(
    cycle_id: int,
    *,
    status: CycleStatus,
    error: str | None = None,
    survey_skipped: bool = False,
    survey_exit_code: int | None = None,
) -> None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE scheduler_cycles
                SET finished_at = now(),
                    status = %s,
                    error = %s,
                    survey_skipped = %s,
                    survey_exit_code = %s
                WHERE id = %s
                """,
                (status, error, survey_skipped, survey_exit_code, cycle_id),
            )
        conn.commit()


def get_cycle(cycle_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, status, survey_skipped, error FROM scheduler_cycles WHERE id = %s",
                (cycle_id,),
            )
            row = cur.fetchone()
    return dict(row) if row else None