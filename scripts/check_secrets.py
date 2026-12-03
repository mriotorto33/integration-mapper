#!/usr/bin/env python3
"""Busca patrones de claves en archivos versionados del repositorio."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
    "tests",
}

SKIP_FILES = {".env", ".env.example"}

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("anthropic_key", re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}", re.IGNORECASE)),
    ("generic_sk", re.compile(r"\bsk-[A-Za-z0-9]{24,}\b")),
    ("bearer_token", re.compile(r"Bearer\s+[A-Za-z0-9._~+/=-]{20,}")),
]


def iter_files() -> list[Path]:
    found: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.name in SKIP_FILES:
            continue
        if path.suffix in {".pyc", ".png", ".jpg"}:
            continue
        found.append(path)
    return found


def main() -> int:
    hits: list[str] = []
    for path in iter_files():
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = path.relative_to(ROOT)
        for label, pattern in PATTERNS:
            if pattern.search(text):
                hits.append(f"{rel} ({label})")
    if hits:
        print("Se encontraron posibles secretos en el repositorio:", file=sys.stderr)
        for line in sorted(set(hits)):
            print(f"  - {line}", file=sys.stderr)
        return 1
    print("check-secrets: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())