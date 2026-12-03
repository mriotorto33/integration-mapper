import os

import pytest

from app.config import reset_settings_cache
from app.db import close_pool
from tests.db_guard import ensure_database_exists_and_migrated, require_writable_test_database_url

# Valores de prueba; no son secretos reales ni se usan contra servicios externos.
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql://integration_mapper:test-local-only@127.0.0.1:5432/integration_mapper",
)
os.environ.setdefault("MCP_TOKEN", "test-mcp-token-local-only-32chars")
os.environ.setdefault("MCP_HTTP_TOKEN", "test-mcp-token-local-only-32chars")
os.environ.setdefault("LOG_LEVEL", "WARNING")

reset_settings_cache()


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> None:
    reset_settings_cache()


def count_field_mappings_sin_meta(cur, channel_version_id: int) -> int:
    """Filas de mapeo excluyendo marcadores meta:* (p. ej. meta:ilustrativo)."""
    cur.execute(
        """
        SELECT COUNT(*)::int FROM field_mappings
        WHERE channel_version_id = %s
          AND source_field NOT LIKE 'meta:%%'
        """,
        (channel_version_id,),
    )
    return int(cur.fetchone()[0])


@pytest.fixture(autouse=True)
def _release_db_pool_after_test() -> None:
    """Evita que un test deje el pool apuntando a una base efímera ya eliminada."""
    yield
    close_pool()


@pytest.fixture(scope="session")
def writable_test_database_url() -> str:
    """
    Base ``*_test`` migrada (p. ej. integration_mapper_test). Los tests que escriben deben
    usar TEST_DATABASE_URL apuntando aquí, no a la misma base que DATABASE_URL.
    """
    url = require_writable_test_database_url()
    ensure_database_exists_and_migrated(url)
    return url