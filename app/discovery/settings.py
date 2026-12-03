"""Configuración mínima de descubrimiento (probe, tests) sin DB ni MCP."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.paths import ENV_FILE


class DiscoverySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    log_level: str = Field(default="INFO", description="Nivel de logging")
    discovery_offline: bool = Field(default=False)
    discovery_max_pages: int = Field(default=20, ge=1)
    discovery_cache_dir: str = Field(default=".cache/discovery")
    discovery_user_agent: str = Field(
        default="IntegrationMapper/0.1 (relevamiento publico; contacto en README)",
    )
    max_pdf_bytes: int = Field(default=15 * 1024 * 1024, ge=1, validation_alias="MAX_PDF_BYTES")


@lru_cache
def get_discovery_settings() -> DiscoverySettings:
    return DiscoverySettings()


def reset_discovery_settings_cache() -> None:
    get_discovery_settings.cache_clear()