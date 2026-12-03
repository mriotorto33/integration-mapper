"""Reclasificación manual: python -m app.discovery.rename_counterparty"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from typing import Any

from app.config import get_settings
from app.db import close_pool, get_pool
from app.discovery.repository import (
    copy_counterparty_version_evidence,
    create_survey_run,
    finish_survey_run,
    insert_change_log,
    insert_counterparty_version,
    latest_counterparty_snapshot,
    latest_display_counterparty_version,
    touch_counterparty_version_valid_at,
)
from app.logging import setup_logging

# CHECK de counterparty_versions.subtype (001_init.sql).
# counterparties.kind es otro campo (financial | management_system).
VALID_COUNTERPARTY_SUBTYPES = frozenset(
    {
        "bank",
        "card_processor",
        "wallet",
        "fintech",
        "erp",
        "accounting",
        "invoicing",
        "pos",
        "other",
    }
)

MANUAL_RECLASS_NOTE = "reclasificación manual"


@dataclass(frozen=True)
class ReclassPlan:
    counterparty_id: int
    before: dict[str, Any]
    after: dict[str, Any]
    unchanged: bool


def plan_counterparty_reclass(
    *,
    counterparty_id: int,
    name: str | None,
    subtype: str | None,
    snapshot: dict[str, Any] | None,
) -> ReclassPlan:
    if name is None and subtype is None:
        msg = "indicá --name y/o --subtype"
        raise ValueError(msg)
    if snapshot is None:
        msg = f"no hay versiones para contraparte #{counterparty_id}"
        raise ValueError(msg)
    if subtype is not None and subtype not in VALID_COUNTERPARTY_SUBTYPES:
        msg = f"subtype inválido: {subtype!r}"
        raise ValueError(msg)

    before = {
        "name": str(snapshot["name"]),
        "subtype": str(snapshot.get("subtype") or "other"),
        "tax_id": snapshot.get("tax_id"),
        "website": snapshot.get("website"),
    }
    after = {
        "name": name if name is not None else before["name"],
        "subtype": subtype if subtype is not None else before["subtype"],
        "tax_id": before["tax_id"],
        "website": before["website"],
    }
    unchanged = after["name"] == before["name"] and after["subtype"] == before["subtype"]
    return ReclassPlan(
        counterparty_id=counterparty_id,
        before=before,
        after=after,
        unchanged=unchanged,
    )


def apply_counterparty_reclass(plan: ReclassPlan) -> int:
    """Inserta versión nueva y change_log (counterparty_versions no tiene columna nota)."""
    run_id = create_survey_run(
        {
            "rename_counterparty": True,
            "counterparty_id": plan.counterparty_id,
            "reason": MANUAL_RECLASS_NOTE,
            "before": plan.before,
            "after": plan.after,
        },
    )
    try:
        display_before = latest_display_counterparty_version(plan.counterparty_id)
        source_version_id = int(display_before["id"]) if display_before else None

        version_id = insert_counterparty_version(
            counterparty_id=plan.counterparty_id,
            run_id=run_id,
            name=str(plan.after["name"]),
            subtype=str(plan.after["subtype"]),
            tax_id=plan.after.get("tax_id"),
            website=plan.after.get("website"),
        )
        if source_version_id is not None and source_version_id != version_id:
            copy_counterparty_version_evidence(
                source_version_id=source_version_id,
                target_version_id=version_id,
            )
        touch_counterparty_version_valid_at(version_id)

        insert_change_log(
            run_id=run_id,
            subject_type="counterparty",
            subject_id=plan.counterparty_id,
            change_type="modified",
            before=plan.before,
            after={**plan.after, "nota": MANUAL_RECLASS_NOTE},
        )
        finish_survey_run(
            run_id,
            "success",
            {"counterparty_version_id": version_id, "reason": MANUAL_RECLASS_NOTE},
        )
        return version_id
    except Exception:
        finish_survey_run(run_id, "failed", {"error": "rename_counterparty_failed"})
        raise


def load_snapshot(counterparty_id: int) -> dict[str, Any] | None:
    return latest_counterparty_snapshot(counterparty_id)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Nueva counterparty_version (nombre y/o subtype); append-only",
    )
    parser.add_argument("--id", type=int, required=True, help="counterparty_id")
    parser.add_argument("--name", default=None, help="Nuevo nombre canónico")
    parser.add_argument(
        "--subtype",
        choices=sorted(VALID_COUNTERPARTY_SUBTYPES),
        default=None,
        help="Nuevo subtype (CHECK counterparty_versions)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Persistir versión; por defecto solo dry-run",
    )
    args = parser.parse_args(argv)
    if args.name is None and args.subtype is None:
        parser.error("indicá --name y/o --subtype")

    settings = get_settings()
    setup_logging(settings.log_level)
    get_pool(settings)
    try:
        try:
            snap = load_snapshot(args.id)
            plan = plan_counterparty_reclass(
                counterparty_id=args.id,
                name=args.name,
                subtype=args.subtype,
                snapshot=snap,
            )
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 1

        if plan.unchanged:
            print(f"#{args.id} sin cambios respecto a la última versión.")
            return 0

        print(f"#{args.id} actual: name={plan.before['name']!r}, subtype={plan.before['subtype']!r}")
        print(
            f"Nueva versión: name={plan.after['name']!r}, subtype={plan.after['subtype']!r}, "
            f"tax_id={plan.after.get('tax_id')!r}, website={plan.after.get('website')!r}",
        )
        print(
            f"Nota al aplicar: {MANUAL_RECLASS_NOTE!r} "
            "(survey_runs.config + change_log.after.nota; sin columna en counterparty_versions)",
        )
        if not args.apply:
            print("(dry-run: sin cambios en la base)")
            return 0

        version_id = apply_counterparty_reclass(plan)
        print(f"Versión #{version_id} insertada para contraparte #{args.id}.")
        return 0
    finally:
        close_pool()


if __name__ == "__main__":
    sys.exit(main())