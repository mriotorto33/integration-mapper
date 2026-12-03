"""Caché en disco de respuestas crudas del LLM."""

from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path

from app.discovery.llm_client import LLMUsage

logger = logging.getLogger(__name__)


def llm_cache_key(*, model: str, prompt_version: str, fragment_text: str) -> str:
    digest = hashlib.sha256(
        f"{model}\n{prompt_version}\n{fragment_text}".encode("utf-8")
    ).hexdigest()
    return digest


class LLMResponseCache:
    def __init__(self, cache_dir: Path, *, enabled: bool = True) -> None:
        self.cache_dir = cache_dir / "llm"
        self.enabled = enabled
        if enabled:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        return self.cache_dir / f"{key}.json"

    def get(self, key: str) -> tuple[str, LLMUsage] | None:
        if not self.enabled:
            return None
        path = self._path(key)
        if not path.is_file():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        usage = LLMUsage(
            input_tokens=int(data.get("input_tokens", 0)),
            output_tokens=int(data.get("output_tokens", 0)),
        )
        logger.info("llm cache hit", extra={"key": key[:12]})
        return str(data["raw_text"]), usage

    def put(self, key: str, raw_text: str, usage: LLMUsage) -> None:
        if not self.enabled:
            return
        path = self._path(key)
        payload = {
            "raw_text": raw_text,
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
        }
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info("llm cache guardada", extra={"key": key[:12]})