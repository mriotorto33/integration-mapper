"""Scheduler: relevamiento + generate_api en ciclos con lock y historial."""

from __future__ import annotations

import argparse
import logging
import signal
import sys
import time

from app.config import get_settings
from app.db import close_pool, connection, get_pool
from app.integration.api_spec_repository import list_integration_spec_source_ids
from app.logging import setup_logging
from app.scheduler_cycles import (
    SCHEDULER_ADVISORY_LOCK_KEY,
    finish_cycle,
    start_cycle,
)

logger = logging.getLogger(__name__)

# Códigos de salida de app.discovery.survey.__main__.main (ver ese módulo).
SURVEY_EXIT_COMPLETED_PARTIAL = 1
SURVEY_EXIT_CONFIG = 2
SURVEY_EXIT_COVERAGE_GAP = 3

_SURVEY_OMITIDO_MSG = "Relevamiento omitido: ANTHROPIC_API_KEY no configurada"

_shutdown = False


def _handle_signal(signum: int, _frame: object) -> None:
    global _shutdown
    logger.info("Señal de apagado recibida", extra={"signum": signum, "component": "scheduler"})
    _shutdown = True


def _run_survey() -> int | None:
    """Relevamiento vía CLI existente. None = omitido (sin clave o flag)."""
    settings = get_settings()
    if settings.scheduler_skip_survey or not settings.anthropic_api_key:
        logger.info(
            _SURVEY_OMITIDO_MSG,
            extra={
                "component": "scheduler",
                "phase": "survey",
                "skipped": True,
                "scheduler_skip_survey": settings.scheduler_skip_survey,
            },
        )
        return None
    from app.discovery.survey.__main__ import main as survey_main

    logger.info("Inicio relevamiento", extra={"component": "scheduler", "phase": "survey"})
    return int(survey_main(["--country", "all"]))


def _survey_cycle_notes_and_errors(survey_code: int | None) -> tuple[list[str], list[str]]:
    """Notas informativas vs errores de ciclo según código del relevamiento."""
    if survey_code is None:
        return [], []
    notes: list[str] = []
    errors: list[str] = []
    if survey_code == SURVEY_EXIT_COMPLETED_PARTIAL:
        notes.append("relevamiento parcial por tope")
    elif survey_code != 0:
        errors.append(f"survey exit={survey_code}")
    return notes, errors


def _run_export() -> list[str]:
    """Exportación al final del ciclo; fallo → mensaje de error."""
    from pathlib import Path

    from app.export import export_all

    out_dir = Path("exports")
    try:
        export_all(out_dir)
    except Exception as exc:
        logger.warning(
            "Exportación fallida",
            extra={"component": "scheduler", "phase": "export", "error": str(exc)},
        )
        return [f"export: {exc}"]
    logger.info(
        "Exportación ok",
        extra={"component": "scheduler", "phase": "export", "out_dir": str(out_dir)},
    )
    return []


def _run_generate_api_all() -> list[str]:
    """generate_api por cada source_id en integration_specs."""
    from app.integration.generate_api import cli_main

    errors: list[str] = []
    source_ids = list_integration_spec_source_ids()
    if not source_ids:
        logger.info(
            "generate_api: sin source_id en integration_specs",
            extra={"component": "scheduler", "phase": "generate_api"},
        )
        return errors
    for source_id in source_ids:
        logger.info(
            "generate_api",
            extra={"component": "scheduler", "phase": "generate_api", "source_id": source_id},
        )
        code = int(cli_main(["--source-id", source_id]))
        if code != 0:
            errors.append(f"generate_api {source_id} exit={code}")
    return errors


def run_scheduler_cycle() -> int | None:
    """
    Un ciclo completo. Devuelve cycle_id si corrió, None si no obtuvo lock.
    """
    with connection() as lock_conn:
        with lock_conn.cursor() as cur:
            cur.execute("SELECT pg_try_advisory_lock(%s)", (SCHEDULER_ADVISORY_LOCK_KEY,))
            row = cur.fetchone()
            got_lock = bool(row and row["pg_try_advisory_lock"])
        if not got_lock:
            logger.info(
                "Ciclo omitido: otro proceso tiene el advisory lock",
                extra={"component": "scheduler", "event": "lock_busy"},
            )
            return None
        cycle_id: int | None = None
        try:
            cycle_id = start_cycle()
            logger.info(
                "Ciclo iniciado",
                extra={"component": "scheduler", "cycle_id": cycle_id, "event": "cycle_start"},
            )
            errors: list[str] = []
            notes: list[str] = []
            survey_code = _run_survey()
            survey_skipped = survey_code is None
            survey_notes, survey_errors = _survey_cycle_notes_and_errors(survey_code)
            notes.extend(survey_notes)
            errors.extend(survey_errors)
            errors.extend(_run_generate_api_all())
            errors.extend(_run_export())
            if errors:
                finish_cycle(
                    cycle_id,
                    status="partial",
                    error="; ".join(errors),
                    survey_skipped=survey_skipped,
                    survey_exit_code=survey_code,
                )
                logger.warning(
                    "Ciclo con errores parciales",
                    extra={
                        "component": "scheduler",
                        "cycle_id": cycle_id,
                        "event": "cycle_end",
                        "status": "partial",
                        "errors": errors,
                    },
                )
            else:
                finish_cycle(
                    cycle_id,
                    status="success",
                    error="; ".join(notes) if notes else None,
                    survey_skipped=survey_skipped,
                    survey_exit_code=survey_code,
                )
                logger.info(
                    "Ciclo completado",
                    extra={
                        "component": "scheduler",
                        "cycle_id": cycle_id,
                        "event": "cycle_end",
                        "status": "success",
                        "survey_skipped": survey_skipped,
                    },
                )
            return cycle_id
        except Exception:
            if cycle_id is not None:
                finish_cycle(cycle_id, status="failed", error="excepción no controlada")
            logger.exception(
                "Ciclo falló",
                extra={"component": "scheduler", "cycle_id": cycle_id, "event": "cycle_failed"},
            )
            return cycle_id
        finally:
            with lock_conn.cursor() as cur:
                cur.execute("SELECT pg_advisory_unlock(%s)", (SCHEDULER_ADVISORY_LOCK_KEY,))


def _sleep_interval(seconds: int) -> None:
    for _ in range(seconds):
        if _shutdown:
            return
        time.sleep(1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scheduler IntegrationMapper")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Ejecuta un ciclo y termina",
    )
    args = parser.parse_args(argv)

    settings = get_settings()
    setup_logging(settings.log_level)
    get_pool(settings)

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    interval_seconds = settings.scheduler_interval_minutes * 60
    run_on_start = settings.scheduler_run_on_start

    logger.info(
        "Scheduler iniciado",
        extra={
            "component": "scheduler",
            "interval_minutes": settings.scheduler_interval_minutes,
            "run_on_start": run_on_start,
            "once": args.once,
        },
    )

    try:
        if args.once:
            try:
                run_scheduler_cycle()
            except Exception:
                logger.exception("Error en ciclo --once", extra={"component": "scheduler"})
            return 0

        if run_on_start:
            try:
                run_scheduler_cycle()
            except Exception:
                logger.exception("Error en ciclo inicial", extra={"component": "scheduler"})

        while not _shutdown:
            _sleep_interval(interval_seconds)
            if _shutdown:
                break
            try:
                run_scheduler_cycle()
            except Exception:
                logger.exception("Error en ciclo programado", extra={"component": "scheduler"})

    finally:
        close_pool()
    logger.info("Scheduler detenido", extra={"component": "scheduler"})
    return 0


if __name__ == "__main__":
    sys.exit(main())