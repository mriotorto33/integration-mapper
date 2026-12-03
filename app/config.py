"""Configuración desde variables de entorno (.env local, no versionado)."""

from functools import lru_cache

from typing import Literal

from pydantic import AliasChoices, Field, PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.paths import ENV_FILE


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: PostgresDsn = Field(
        ...,
        description="URL de PostgreSQL (postgresql://user:pass@host:port/db)",
    )
    mcp_http_token: str | None = Field(
        default=None,
        min_length=8,
        description="Token Bearer para MCP HTTP (opcional salvo modo --http)",
        validation_alias=AliasChoices("MCP_TOKEN", "MCP_HTTP_TOKEN"),
    )
    mcp_host: str = Field(default="127.0.0.1", validation_alias="MCP_HOST")
    mcp_port: int = Field(default=8000, ge=1, le=65535, validation_alias="MCP_PORT")
    log_level: str = Field(default="INFO", description="Nivel de logging")

    llm_provider: Literal["anthropic", "openai"] = Field(default="anthropic")
    llm_model: str = Field(default="claude-haiku-5-5")
    anthropic_api_key: str | None = Field(default=None)
    openai_api_key: str | None = Field(default=None)
    max_tokens_per_run: int = Field(default=80_000, ge=1000)
    llm_max_input_tokens_per_call: int = Field(default=20_000, ge=1000)
    llm_max_output_tokens: int = Field(
        default=16_000,
        ge=256,
        description="Tope de tokens de salida por llamada al LLM",
        validation_alias="LLM_MAX_OUTPUT_TOKENS",
    )
    registry_max_items_per_fragment: int = Field(
        default=150,
        ge=1,
        description="Máximo de contrapartes por fragmento LLM en fuentes registry",
        validation_alias="REGISTRY_MAX_ITEMS_PER_FRAGMENT",
    )
    discovery_offline: bool = Field(
        default=False,
        description="Modo sin red: fixtures + extractor determinista",
    )
    discovery_max_pages: int = Field(default=20, ge=1)
    discovery_cache_dir: str = Field(default=".cache/discovery")
    discovery_user_agent: str = Field(
        default="IntegrationMapper/0.1 (relevamiento publico; contacto en README)",
    )
    max_pdf_bytes: int = Field(default=15 * 1024 * 1024, ge=1, validation_alias="MAX_PDF_BYTES")
    llm_estimate_input_usd_per_mtok: float = Field(
        default=1.0,
        ge=0.0,
        description="Precio estimado USD por millón de tokens de entrada (dry-run)",
        validation_alias="LLM_ESTIMATE_INPUT_USD_PER_MTOK",
    )
    llm_estimate_output_usd_per_mtok: float = Field(
        default=5.0,
        ge=0.0,
        description="Precio estimado USD por millón de tokens de salida (dry-run)",
        validation_alias="LLM_ESTIMATE_OUTPUT_USD_PER_MTOK",
    )
    survey_max_children: int = Field(
        default=5,
        ge=0,
        description="Máximo de enlaces hijos por fuente con follow_links",
        validation_alias="SURVEY_MAX_CHILDREN",
    )
    chars_per_token: float = Field(
        default=2.5,
        gt=0.0,
        description="Heurística chars/token para dry-run y troceado",
        validation_alias="CHARS_PER_TOKEN",
    )
    scheduler_interval_minutes: int = Field(
        default=1440,
        ge=1,
        description="Intervalo entre ciclos del scheduler",
        validation_alias="SCHEDULER_INTERVAL_MINUTES",
    )
    scheduler_run_on_start: bool = Field(
        default=False,
        description="Si true, corre un ciclo al arrancar (false para docker compose up)",
        validation_alias="SCHEDULER_RUN_ON_START",
    )
    scheduler_skip_survey: bool = Field(
        default=False,
        description="Si true, no corre relevamiento en el scheduler (solo generate_api, etc.)",
        validation_alias="SCHEDULER_SKIP_SURVEY",
    )

    @field_validator("database_url", mode="before")
    @classmethod
    def _strip_database_url(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("mcp_http_token", mode="before")
    @classmethod
    def _reject_placeholder_token(cls, value: object) -> object:
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        if isinstance(value, str) and value.strip().upper().startswith("REEMPLAZAR"):
            msg = (
                "MCP_TOKEN no está configurado: definilo en .env "
                "(no uses el placeholder de .env.example)"
            )
            raise ValueError(msg)
        return value

    @field_validator("anthropic_api_key", "openai_api_key", mode="before")
    @classmethod
    def _reject_placeholder_api_keys(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, str) and value.strip().upper().startswith("REEMPLAZAR"):
            return None
        return value


@lru_cache
def get_settings() -> Settings:
    """Singleton de configuración; falla al importar si faltan variables obligatorias."""
    try:
        return Settings()
    except Exception as exc:
        msg = (
            "Error de configuración: revisá .env (copiá desde .env.example). "
            f"Detalle: {exc}"
        )
        raise RuntimeError(msg) from exc


def reset_settings_cache() -> None:
    get_settings.cache_clear()