"""Cliente HTTP httpx con verificación TLS del sistema."""

from __future__ import annotations

import httpx

from app.discovery.tls import system_ssl_context


def build_sync_client(
    *,
    timeout: float,
    headers: dict[str, str],
) -> httpx.Client:
    return httpx.Client(
        timeout=timeout,
        headers=headers,
        follow_redirects=False,
        verify=system_ssl_context(),
    )