"""CLI: python -m app.integration.extract_api_spec --source-ids mx-fintoc-movements-v1"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.config import get_settings
from app.db import close_pool, get_pool
from app.discovery.chunking import estimate_tokens, set_chars_per_token
from app.discovery.fetcher import PoliteFetcher
from app.discovery.llm_client import build_llm_client
from app.discovery.sources import load_sources
from app.discovery.survey_report import estimate_cost_usd
from app.discovery.tls import enable_system_certificates
from app.integration.extract_api_spec.runner import (
    FailedSource,
    extract_and_persist_one_offline,
    extract_and_persist_one_online,
    fetch_online_sources,
    format_failed_summary,
    load_offline_sources,
)
from app.logging import setup_logging

FIXTURES = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "integration"


def _parse_source_ids(raw: str | None) -> list[str] | None:
    if not raw:
        return None
    parts = [part.strip() for part in raw.split(",")]
    cleaned = [part for part in parts if part]
    return cleaned or None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extrae especificación API con evidencia")
    parser.add_argument("--source-ids", metavar="ID,ID", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--sources-path", type=Path, default=None)
    args = parser.parse_args(argv)

    settings = get_settings()
    setup_logging(settings.log_level)
    set_chars_per_token(settings.chars_per_token)

    source_ids = _parse_source_ids(args.source_ids)
    if not source_ids:
        print("source-ids vacío", file=sys.stderr)
        return 2

    sources = load_sources(args.sources_path, source_ids=source_ids)
    sources_by_id = {item.id: item for item in sources}
    process_failures: list = []
    register_channel = not settings.discovery_offline

    if settings.discovery_offline:
        loaded, load_failed = load_offline_sources(sources, FIXTURES)
    else:
        enable_system_certificates()
        cache = Path(settings.discovery_cache_dir)
        fetcher = PoliteFetcher(
            user_agent=settings.discovery_user_agent,
            cache_dir=cache,
            min_interval_s=0.5,
        )
        loaded, load_failed = fetch_online_sources(fetcher, sources)

    all_failed = list(load_failed)

    if args.dry_run:
        est_in = sum(estimate_tokens(item.text) for item in loaded)
        est_out = int(est_in * 0.25)
        usd = estimate_cost_usd(
            est_in,
            input_usd_per_mtok=settings.llm_estimate_input_usd_per_mtok,
            output_usd_per_mtok=settings.llm_estimate_output_usd_per_mtok,
        )
        print(f"Fuentes solicitadas: {', '.join(source_ids)}")
        print(f"Fuentes con página: {len(loaded)} | fallidas: {len(load_failed)}")
        print(f"Tokens estimados entrada: {est_in} | salida: ~{est_out}")
        print(f"Costo estimado USD: {usd:.6f}")
        summary = format_failed_summary(load_failed)
        if summary:
            print(summary)
        if not loaded and sources:
            return 1
        return 0

    messages: list[str] = []
    tokens_total = 0

    get_pool(settings)
    try:
        client = None
        if not settings.discovery_offline:
            client = build_llm_client(
                settings.llm_provider,
                model=settings.llm_model,
                anthropic_api_key=settings.anthropic_api_key,
                openai_api_key=settings.openai_api_key,
                max_output_tokens=settings.llm_max_output_tokens,
            )

        for item in loaded:
            source_entry = sources_by_id[item.source_id]
            if settings.discovery_offline:
                msgs, err = extract_and_persist_one_offline(
                    item,
                    source=source_entry,
                    fixtures_dir=FIXTURES,
                    register_channel=register_channel,
                )
                if err:
                    process_failures.append(FailedSource(item.source_id, item.url, err))
                    continue
                if msgs:
                    messages.extend(msgs)
            else:
                assert client is not None
                msgs, err, tokens = extract_and_persist_one_online(
                    item,
                    source=source_entry,
                    client=client,
                    max_output_tokens=settings.llm_max_output_tokens,
                    register_channel=register_channel,
                )
                tokens_total += tokens
                if err:
                    process_failures.append(FailedSource(item.source_id, item.url, err))
                    continue
                if msgs:
                    messages.extend(msgs)
    finally:
        close_pool()

    all_failed.extend(process_failures)
    for line in messages:
        print(line)

    summary = format_failed_summary(all_failed)
    if summary:
        print(summary)

    if not loaded and not messages and sources:
        return 1
    if not loaded and all_failed and len(all_failed) == len(sources):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())