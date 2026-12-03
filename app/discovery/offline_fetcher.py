"""Fetcher de fixtures locales para tests y modo offline."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from app.discovery.fetcher import FetchResult
from app.discovery.text import html_to_text


class FixtureFetcher:
    def __init__(self, pages_dir: Path, url_map_path: Path) -> None:
        self.pages_dir = pages_dir
        self.url_map = json.loads(url_map_path.read_text(encoding="utf-8"))

    def fetch(self, url: str, *, use_cache: bool = True, **kwargs: object) -> FetchResult:
        key = self.url_map[url]
        raw = (self.pages_dir / f"{key}.html").read_text(encoding="utf-8")
        text = html_to_text(raw)
        content_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        return FetchResult(
            url=url,
            original_url=url,
            status_code=200,
            raw_body=raw,
            text=text,
            content_hash=content_hash,
            from_cache=True,
            bytes_len=len(raw.encode("utf-8")),
        )