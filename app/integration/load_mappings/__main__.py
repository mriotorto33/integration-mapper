"""CLI: python -m app.integration.load_mappings [--apply]"""

from __future__ import annotations

import argparse
import sys

from app.config import get_settings, reset_settings_cache
from app.db import close_pool, get_pool
from app.integration.load_mappings.runner import format_load_report, load_all_mappings
from app.logging import setup_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Carga mapping.yaml declarativos a field_mappings (dry-run por defecto)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Persistir en base; sin este flag solo informa",
    )
    args = parser.parse_args(argv)

    settings = get_settings()
    setup_logging(settings.log_level)
    reset_settings_cache()
    get_pool(settings)

    try:
        results = load_all_mappings(apply=args.apply)
        print(format_load_report(results))
    finally:
        close_pool()

    from app.integration.load_mappings.runner import LoadMappingStatus

    had_errors = any(r.status == LoadMappingStatus.ERROR_VALIDACION for r in results)
    return 1 if had_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())