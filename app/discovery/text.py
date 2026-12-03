"""HTML / texto a contenido plano para citas."""

from __future__ import annotations

import re
from html.parser import HTMLParser


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._chunks: list[str] = []

    def handle_data(self, data: str) -> None:
        chunk = data.strip()
        if chunk:
            self._chunks.append(chunk)

    def text(self) -> str:
        return " ".join(self._chunks)


def html_to_text(raw: str) -> str:
    parser = _TextExtractor()
    parser.feed(raw)
    return parser.text()


def clean_pdf_text(text: str) -> str:
    without_hyphens = re.sub(r"-\s*\n\s*", "", text)
    collapsed = re.sub(r"[ \t\f\v]+", " ", without_hyphens)
    collapsed = re.sub(r"\n+", "\n", collapsed)
    return collapsed.strip()


def normalize_for_quote_match(text: str) -> str:
    collapsed = re.sub(r"\s+", " ", text.strip())
    return collapsed.casefold()


def normalize_for_quote_match_pdf(text: str) -> str:
    return normalize_for_quote_match(clean_pdf_text(text))