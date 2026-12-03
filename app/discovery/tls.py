"""Certificados TLS del almacén del sistema operativo (truststore)."""

from __future__ import annotations

import ssl

import truststore


def enable_system_certificates() -> None:
    """Registra el trust store del SO en el módulo ssl (probe/survey al arranque)."""
    truststore.inject_into_ssl()


def system_ssl_context() -> ssl.SSLContext:
    return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)


def is_tls_verification_error(exc: BaseException) -> bool:
    msg = str(exc)
    if "CERTIFICATE_VERIFY_FAILED" in msg.upper():
        return True
    cause: BaseException | None = exc
    while cause is not None:
        if isinstance(cause, ssl.SSLCertVerificationError):
            return True
        cause = cause.__cause__ or cause.__context__
    return False