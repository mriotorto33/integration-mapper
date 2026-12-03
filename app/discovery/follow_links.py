"""Selección de enlaces hijos por relevancia (include/exclude)."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

from app.discovery.models import SourceEntry

logger = logging.getLogger(__name__)


class _AnchorParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        self._href = None
        self._text_parts = []
        for key, value in attrs:
            if key.lower() == "href" and value:
                self._href = value

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._href:
            text = " ".join(self._text_parts).strip()
            self.items.append((self._href, text))
            self._href = None
            self._text_parts = []


def extract_anchors(raw_html: str, base_url: str) -> list[tuple[str, str]]:
    parser = _AnchorParser()
    parser.feed(raw_html)
    return [(urljoin(base_url, href), text) for href, text in parser.items]


def _pattern_matches(haystack: str, pattern: str) -> bool:
    raw = pattern.strip()
    if not raw:
        return False
    text = haystack.casefold()
    if raw.lower().startswith("re:"):
        expr = raw[3:].strip()
        try:
            return re.search(expr, haystack, re.IGNORECASE) is not None
        except re.error:
            return expr.casefold() in text
    return raw.casefold() in text


def _same_domain_candidates(
    anchors: list[tuple[str, str]],
    base_url: str,
) -> list[tuple[str, str]]:
    base = urlparse(base_url)
    out: list[tuple[str, str]] = []
    seen: set[str] = set()
    for url, anchor_text in anchors:
        parsed = urlparse(url)
        if parsed.scheme != "https":
            continue
        if parsed.netloc.lower() != base.netloc.lower():
            continue
        if "linkedin.com" in parsed.netloc.lower():
            continue
        if url in seen or url.rstrip("/") == base_url.rstrip("/"):
            continue
        seen.add(url)
        out.append((url, anchor_text))
    return out


@dataclass(frozen=True)
class _ScoredLink:
    url: str
    score: int
    matched_include: tuple[str, ...]


def _exclude_reason(url: str, anchor_text: str, patterns: list[str]) -> str | None:
    haystack = f"{url} {anchor_text}"
    for pattern in patterns:
        if _pattern_matches(haystack, pattern):
            return f"link_exclude coincide con «{pattern}»"
    return None


def _include_matches(url: str, anchor_text: str, patterns: list[str]) -> tuple[str, ...]:
    if not patterns:
        return ()
    haystack = f"{url} {anchor_text}"
    return tuple(p for p in patterns if _pattern_matches(haystack, p))


def select_follow_links(
    source: SourceEntry,
    raw_html: str,
    base_url: str,
    *,
    max_children: int,
) -> list[str]:
    """Devuelve hasta max_children URLs del mismo dominio, filtradas y ordenadas."""
    anchors = extract_anchors(raw_html, base_url)
    candidates = _same_domain_candidates(anchors, base_url)
    include = list(source.link_include)
    exclude = list(source.link_exclude)

    scored: list[_ScoredLink] = []
    for url, anchor_text in candidates:
        reason = _exclude_reason(url, anchor_text, exclude)
        if reason is not None:
            logger.info(
                "enlace hijo descartado",
                extra={
                    "source_id": source.id,
                    "url": url,
                    "anchor": anchor_text,
                    "motivo": reason,
                },
            )
            continue
        hits = _include_matches(url, anchor_text, include)
        if include and not hits:
            logger.info(
                "enlace hijo descartado",
                extra={
                    "source_id": source.id,
                    "url": url,
                    "anchor": anchor_text,
                    "motivo": "sin coincidencia en link_include",
                },
            )
            continue
        score = len(hits) if hits else 0
        scored.append(_ScoredLink(url=url, score=score, matched_include=hits))

    if not scored:
        logger.warning(
            "follow_links sin enlaces aplicables",
            extra={
                "source_id": source.id,
                "url_raiz": base_url,
                "candidatos_mismo_dominio": len(candidates),
                "link_include": include,
                "link_exclude": exclude,
            },
        )
        return []

    scored.sort(key=lambda item: (-item.score, item.url))
    chosen = scored[:max_children]
    for item in chosen:
        motivo = (
            f"coincidencias link_include: {', '.join(item.matched_include)}"
            if item.matched_include
            else "sin link_include configurado; no excluido"
        )
        logger.info(
            "enlace hijo seleccionado",
            extra={
                "source_id": source.id,
                "url": item.url,
                "puntuacion": item.score,
                "motivo": motivo,
            },
        )
    return [item.url for item in chosen]