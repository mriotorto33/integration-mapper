"""Cliente LLM intercambiable (Anthropic / OpenAI)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal

ProviderName = Literal["anthropic", "openai"]


@dataclass(frozen=True)
class LLMUsage:
    input_tokens: int
    output_tokens: int

    @property
    def total(self) -> int:
        return self.input_tokens + self.output_tokens


class LLMClient(ABC):
    @abstractmethod
    def complete(
        self,
        *,
        system: str,
        user: str,
        max_output_tokens: int | None = None,
    ) -> tuple[str, LLMUsage]:
        """Devuelve texto de respuesta y uso de tokens reportado por el proveedor."""


class AnthropicLLMClient(LLMClient):
    def __init__(self, api_key: str, model: str, *, default_max_output_tokens: int = 16_000) -> None:
        self.api_key = api_key
        self.model = model
        self.default_max_output_tokens = default_max_output_tokens

    def complete(
        self,
        *,
        system: str,
        user: str,
        max_output_tokens: int | None = None,
    ) -> tuple[str, LLMUsage]:
        from anthropic import Anthropic

        cap = max_output_tokens if max_output_tokens is not None else self.default_max_output_tokens
        client = Anthropic(api_key=self.api_key)
        message = client.messages.create(
            model=self.model,
            max_tokens=cap,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        text_blocks = [b.text for b in message.content if b.type == "text"]
        usage = LLMUsage(
            input_tokens=int(message.usage.input_tokens or 0),
            output_tokens=int(message.usage.output_tokens or 0),
        )
        return "".join(text_blocks).strip(), usage


class OpenAILLMClient(LLMClient):
    def __init__(self, api_key: str, model: str, *, default_max_output_tokens: int = 16_000) -> None:
        self.api_key = api_key
        self.model = model
        self.default_max_output_tokens = default_max_output_tokens

    def complete(
        self,
        *,
        system: str,
        user: str,
        max_output_tokens: int | None = None,
    ) -> tuple[str, LLMUsage]:
        from openai import OpenAI

        cap = max_output_tokens if max_output_tokens is not None else self.default_max_output_tokens
        client = OpenAI(api_key=self.api_key)
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_completion_tokens=cap,
            response_format={"type": "json_object"},
        )
        choice = response.choices[0].message.content or "{}"
        usage_raw = response.usage
        usage = LLMUsage(
            input_tokens=int(usage_raw.prompt_tokens if usage_raw else 0),
            output_tokens=int(usage_raw.completion_tokens if usage_raw else 0),
        )
        return choice.strip(), usage


def build_llm_client(
    provider: str,
    *,
    model: str,
    anthropic_api_key: str | None,
    openai_api_key: str | None,
    max_output_tokens: int = 16_000,
) -> LLMClient:
    normalized = provider.strip().lower()
    if normalized == "anthropic":
        if not anthropic_api_key:
            msg = "ANTHROPIC_API_KEY requerida cuando LLM_PROVIDER=anthropic"
            raise RuntimeError(msg)
        return AnthropicLLMClient(
            anthropic_api_key,
            model,
            default_max_output_tokens=max_output_tokens,
        )
    if normalized == "openai":
        if not openai_api_key:
            msg = "OPENAI_API_KEY requerida cuando LLM_PROVIDER=openai"
            raise RuntimeError(msg)
        return OpenAILLMClient(
            openai_api_key,
            model,
            default_max_output_tokens=max_output_tokens,
        )
    msg = f"LLM_PROVIDER no soportado: {provider}"
    raise RuntimeError(msg)