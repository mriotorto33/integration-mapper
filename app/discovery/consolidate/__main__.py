"""python -m app.discovery.consolidate [--apply]"""

from __future__ import annotations

import argparse
import sys

from app.config import get_settings
from app.db import close_pool, get_pool
from app.discovery.consolidate_core import plan_consolidation
from app.discovery.repository import apply_consolidation_plan, load_counterparty_records
from app.logging import setup_logging


def _print_plan(plan) -> None:
    if not plan.groups:
        print("No hay grupos para unificar.")
    for group in plan.groups:
        print(
            f"\n== {group.country} / {group.slug} "
            f"(canónica: #{group.canonical.id} «{group.canonical.name}»)",
        )
        for member in group.members:
            src = ", ".join(member.sources[:3]) or "sin fuente"
            print(
                f"  - #{member.id} «{member.name}» "
                f"versiones={member.version_count} fuentes=[{src}]"
            )
    if plan.dubious:
        print("\n-- Pares que NO se unirían --")
        for left, right, reason in plan.dubious:
            print(f"  #{left.id} «{left.name}» vs #{right.id} «{right.name}»: {reason}")
    print(f"\nFusiones planificadas: {len(plan.merges)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Consolidar contrapartes duplicadas")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Aplicar fusiones y alias (transacción); por defecto dry-run",
    )
    args = parser.parse_args(argv)

    settings = get_settings()
    setup_logging(settings.log_level)
    get_pool(settings)
    try:
        rows = load_counterparty_records()
        plan = plan_consolidation(rows)
        _print_plan(plan)
        if not args.apply:
            print("\n(dry-run: sin cambios en la base)")
            return 0
        if not plan.merges and not plan.aliases_to_add:
            print("Nada que aplicar.")
            return 0
        apply_consolidation_plan(plan)
        print("Consolidación aplicada.")
        return 0
    finally:
        close_pool()


if __name__ == "__main__":
    sys.exit(main())