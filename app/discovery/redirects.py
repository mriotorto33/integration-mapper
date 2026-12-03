"""Detección de redirecciones a páginas de autenticación."""

from __future__ import annotations

from urllib.parse import urlparse

_LOGIN_PATH_MARKERS = ("login", "signin", "sign-in", "docs-login")
_AUTH_HOST_MARKERS = (
    "auth0.com",
    "okta.com",
    "login.microsoftonline.com",
    "accounts.google.com",
)


def url_requires_login(final_url: str) -> bool:
    parsed = urlparse(final_url)
    path_lower = parsed.path.lower()
    if any(marker in path_lower for marker in _LOGIN_PATH_MARKERS):
        return True
    host = parsed.netloc.lower()
    return any(marker in host for marker in _AUTH_HOST_MARKERS)