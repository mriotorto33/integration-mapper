"""CLI: python -m app.integration.show_api_spec --source-id mx-fintoc-movements-v1"""

from __future__ import annotations

import argparse
import sys

from app.config import get_settings
from app.db import close_pool, get_pool
from app.integration.api_spec_display import format_api_spec_table
from app.integration.api_spec_repository import load_latest_api_spec
from app.logging import setup_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Muestra la última especificación API guardada")
    parser.add_argument("--source-id", required=True, help="Id de config/sources.yaml")
    args = parser.parse_args(argv)

    settings = get_settings()
    setup_logging(settings.log_level)
    get_pool(settings)
    try:
        loaded = load_latest_api_spec(args.source_id)
    finally:
        close_pool()

    if loaded is None:
        print(f"No hay especificación para source_id={args.source_id}", file=sys.stderr)
        return 1
    spec, version = loaded
    print(f"Versión: {version}")
    print(format_api_spec_table(spec))
    return 0


if __name__ == "__main__":
    sys.exit(main())