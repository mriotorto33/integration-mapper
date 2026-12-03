"""CLI: python -m app.discovery.survey --country uy|mx|all"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.config import get_settings
from app.db import close_pool, get_pool
from app.discovery.coverage import print_coverage_report
from app.discovery.chunking import set_chars_per_token
from app.discovery.fetcher import PoliteFetcher
from app.discovery.llm_cache import LLMResponseCache
from app.discovery.runner import SurveyDeps, build_extractor, run_survey
from app.discovery.survey_report import DryRunReport, format_dry_run_report
from app.discovery.tls import enable_system_certificates
from app.discovery.validator import RunBudget
from app.logging import setup_logging


def _parse_source_ids(raw: str | None) -> list[str] | None:
    if not raw:
        return None
    parts = [part.strip() for part in raw.split(",")]
    cleaned = [part for part in parts if part]
    return cleaned or None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Corrida de descubrimiento IntegrationMapper")
    parser.add_argument(
        "--country",
        choices=("uy", "mx", "all"),
        default="all",
    )
    parser.add_argument("--coverage", action="store_true")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Descarga y estima tokens/costo sin LLM ni persistir contrapartes",
    )
    parser.add_argument(
        "--max-priority",
        type=int,
        choices=(1, 2),
        default=None,
        help="Procesar solo fuentes con priority <= N (1 o 2)",
    )
    parser.add_argument(
        "--source-ids",
        metavar="ID,ID",
        default=None,
        help="Lista de ids de config/sources.yaml separados por coma",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        metavar="N",
        help="Tope de páginas HTTP para esta corrida (sin tocar .env)",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        metavar="N",
        help="Tope de tokens LLM para esta corrida (sin tocar .env)",
    )
    parser.add_argument(
        "--max-children",
        type=int,
        default=None,
        metavar="N",
        help="Máximo de enlaces hijos por fuente con follow_links",
    )
    parser.add_argument(
        "--no-llm-cache",
        action="store_true",
        help="No leer ni escribir caché de respuestas LLM en DISCOVERY_CACHE_DIR/llm",
    )
    args = parser.parse_args(argv)

    settings = get_settings()
    enable_system_certificates()
    setup_logging(settings.log_level)
    set_chars_per_token(settings.chars_per_token)

    source_ids = _parse_source_ids(args.source_ids)
    max_pages = args.max_pages if args.max_pages is not None else settings.discovery_max_pages
    max_tokens = args.max_tokens if args.max_tokens is not None else settings.max_tokens_per_run
    max_children = (
        args.max_children if args.max_children is not None else settings.survey_max_children
    )

    if not args.dry_run and not settings.discovery_offline:
        api_key = (
            settings.anthropic_api_key
            if settings.llm_provider == "anthropic"
            else settings.openai_api_key
        )
        if not api_key:
            print(
                "Falta la clave del LLM (ANTHROPIC_API_KEY u OPENAI_API_KEY según LLM_PROVIDER).",
                file=sys.stderr,
            )
            return 2
    get_pool(settings)
    try:
        if args.coverage:
            return print_coverage_report()

        fixtures = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "extractions"
        llm_cache: LLMResponseCache | None = None
        if not args.dry_run and not settings.discovery_offline:
            llm_cache = LLMResponseCache(
                Path(settings.discovery_cache_dir),
                enabled=not args.no_llm_cache,
            )
        extractor = build_extractor(
            offline=settings.discovery_offline,
            dry_run=args.dry_run,
            provider=settings.llm_provider,
            model=settings.llm_model,
            anthropic_key=settings.anthropic_api_key,
            openai_key=settings.openai_api_key,
            fixtures_dir=fixtures,
            max_input_tokens_per_call=settings.llm_max_input_tokens_per_call,
            max_output_tokens=settings.llm_max_output_tokens,
            registry_max_items_per_fragment=settings.registry_max_items_per_fragment,
            llm_cache=llm_cache,
        )
        fetcher = PoliteFetcher(
            user_agent=settings.discovery_user_agent,
            cache_dir=Path(settings.discovery_cache_dir),
            max_pdf_bytes=settings.max_pdf_bytes,
        )
        budget = RunBudget(max_pages=max_pages, max_tokens=max_tokens)
        dry_report: DryRunReport | None = None
        if args.dry_run:
            dry_report = DryRunReport(max_pages=max_pages, max_tokens=max_tokens)
        try:
            outcome = run_survey(
                country=args.country,
                deps=SurveyDeps(
                    fetcher=fetcher,
                    extractor=extractor,
                    budget=budget,
                    dry_run=args.dry_run,
                    max_children=max_children,
                    dry_run_report=dry_report,
                ),
                max_priority=args.max_priority,
                source_ids=source_ids,
            )
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        print(f"survey_run_id={outcome.run_id}")
        print(f"survey_status={outcome.status}")
        if args.dry_run and dry_report is not None:
            print(
                format_dry_run_report(
                    dry_report,
                    input_usd_per_mtok=settings.llm_estimate_input_usd_per_mtok,
                    output_usd_per_mtok=settings.llm_estimate_output_usd_per_mtok,
                )
            )
        coverage_code = print_coverage_report()
        if outcome.status == "completed_partial":
            return 1  # corte por tope de páginas/tokens (completed_partial)
        if coverage_code != 0:
            return 3  # corrida sin error pero cobertura bajo mínimo
        return 0
    finally:
        close_pool()


if __name__ == "__main__":
    sys.exit(main())