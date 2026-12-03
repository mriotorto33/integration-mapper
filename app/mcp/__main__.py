"""CLI: python -m app.mcp --stdio | --http"""

from __future__ import annotations

import argparse
import sys

from app.config import get_settings
from app.db import close_pool, get_pool
from app.logging import configure_mcp_stdio_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MCP IntegrationMapper (solo lectura)")
    parser.add_argument(
        "--stdio",
        action="store_true",
        help="Transporte stdio (recomendado para clientes MCP locales)",
    )
    parser.add_argument(
        "--http",
        action="store_true",
        help="Transporte streamable HTTP (FastMCP) con autenticación Bearer",
    )
    args = parser.parse_args(argv)
    if args.stdio and args.http:
        parser.error("Usá solo uno de --stdio o --http.")
    if not args.stdio and not args.http:
        parser.error("Indicá --stdio o --http.")

    settings = get_settings()
    configure_mcp_stdio_logging(settings.log_level)

    if args.http:
        from app.mcp.http_transport import require_mcp_token_or_exit

        token = require_mcp_token_or_exit()
        get_pool(settings)
        from app.mcp.server import run_http

        try:
            run_http(
                host=settings.mcp_host,
                port=settings.mcp_port,
                token=token,
                log_level=settings.log_level,
            )
        finally:
            close_pool()
        return 0

    get_pool(settings)
    from app.mcp.server import run_stdio

    try:
        run_stdio()
    finally:
        close_pool()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())