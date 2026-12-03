"""Render del cliente Fintoc autocontenido (sin imports de ``app``)."""

from __future__ import annotations

from pathlib import Path

_TEMPLATE = Path(__file__).with_name("fintoc_standalone_client.py.template")


def render_fintoc_standalone_client(
    *,
    base_url: str,
    movements_path: str,
    cuenta: str,
    source_id: str,
    slug: str,
) -> str:
    body = _TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@SOURCE_ID@@": source_id,
        "@@SLUG@@": slug,
        "@@BASE_URL@@": base_url,
        "@@MOVEMENTS_PATH@@": movements_path,
        "@@CUENTA@@": cuenta,
    }
    for token, value in replacements.items():
        body = body.replace(token, value)
    if "app.integration" in body or "from app" in body:
        msg = "plantilla autocontenida no debe importar app"
        raise RuntimeError(msg)
    return body