"""Troceado de texto por estimación de tokens (sin tiktoken)."""

from __future__ import annotations

DEFAULT_CHARS_PER_TOKEN = 2.5
DEFAULT_MAX_INPUT_TOKENS = 20_000

_active_chars_per_token: float = DEFAULT_CHARS_PER_TOKEN


def set_chars_per_token(value: float) -> None:
    global _active_chars_per_token
    if value <= 0:
        msg = "CHARS_PER_TOKEN debe ser positivo"
        raise ValueError(msg)
    _active_chars_per_token = value


def chars_per_token() -> float:
    return _active_chars_per_token


def estimate_tokens(text: str) -> int:
    return max(1, int(len(text) / _active_chars_per_token))


def chunk_text(text: str, *, max_tokens: int = DEFAULT_MAX_INPUT_TOKENS) -> list[str]:
    max_chars = int(max_tokens * _active_chars_per_token)
    if len(text) <= max_chars:
        return [text]
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        if end < len(text):
            split_at = text.rfind(" ", start, end)
            if split_at > start + max_chars // 2:
                end = split_at
        chunks.append(text[start:end].strip())
        start = end if end > start else start + max_chars
    return [c for c in chunks if c]


MIN_SPLIT_CHARS = 400


def split_text_half(text: str) -> tuple[str, str]:
    """Divide el texto en dos mitades cercanas a un salto de línea."""
    if len(text) < 2:
        return text, ""
    mid = len(text) // 2
    window = max(len(text) // 8, 80)
    pivot = text.rfind("\n", max(0, mid - window), mid + window)
    if pivot <= 0:
        pivot = text.find("\n", mid, min(len(text), mid + window))
    if pivot <= 0:
        pivot = mid
    left = text[:pivot].strip()
    right = text[pivot:].strip()
    if not left or not right:
        pivot = mid
        left = text[:pivot].strip()
        right = text[pivot:].strip()
    return left, right