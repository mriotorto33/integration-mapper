"""python -m app.discovery.probe [--max-priority N]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.discovery.fetcher import PoliteFetcher
from app.discovery.probe_core import DEFAULT_REPORT_PATH, run_probe
from app.discovery.settings import get_discovery_settings
from app.discovery.tls import enable_system_certificates
from app.logging import setup_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Diagnóstico HTTP de fuentes configuradas")
    parser.add_argument(
        "--max-priority",
        type=int,
        default=None,
        help="Sondear solo fuentes con priority <= N",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=DEFAULT_REPORT_PATH,
        help="Ruta del reporte markdown",
    )
    parser.add_argument(
        "--sources",
        type=Path,
        default=None,
        help="YAML alternativo (tests)",
    )
    args = parser.parse_args(argv)

    settings = get_discovery_settings()
    enable_system_certificates()
    setup_logging(settings.log_level)

    fetcher = PoliteFetcher(
        user_agent=settings.discovery_user_agent,
        cache_dir=Path(settings.discovery_cache_dir),
        max_pdf_bytes=settings.max_pdf_bytes,
    )
    out = run_probe(
        sources_path=args.sources,
        report_path=args.report,
        fetcher=fetcher,
        max_priority=args.max_priority,
    )
    print(f"probe_report={out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())