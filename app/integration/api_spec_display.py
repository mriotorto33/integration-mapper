"""Tabla legible de una especificación API."""

from __future__ import annotations

from app.integration.api_spec import ApiSpec, DESCONOCIDO


def _clip(text: str | None, width: int = 72) -> str:
    if not text:
        return "—"
    one = " ".join(text.split())
    if len(one) <= width:
        return one
    return one[: width - 1] + "…"


def format_api_spec_table(spec: ApiSpec) -> str:
    lines: list[str] = []
    lines.append(f"Fuentes: {', '.join(spec.source_ids)}")
    lines.append("")

    def row(section: str, detail: str, quote: str | None) -> None:
        lines.append(f"| {section} | {detail} | { _clip(quote) } |")

    lines.extend(["| sección | detalle | cita |", "| --- | --- | --- |"])
    row("base_url", spec.base_url.value, spec.base_url.quote)
    row("authentication", spec.authentication.value, spec.authentication.quote)

    for ep in spec.endpoints:
        row("endpoint", f"{ep.method} {ep.path}", ep.quote)
        for par in ep.parametros:
            detail = (
                f"{par.nombre} [{par.ubicacion}] "
                f"obligatorio={par.obligatorio} tipo={par.tipo}: {par.descripcion}"
            )
            row("  parámetro", detail, par.quote)
        for field in ep.campos_respuesta:
            detail = f"{field.nombre} ({field.tipo}): {field.descripcion}"
            row("  campo respuesta", detail, field.quote)

    for item in spec.pagination.items:
        row("paginación", item.value, item.quote)

    row("rate_limits", spec.rate_limits.value, spec.rate_limits.quote)

    for item in spec.error_handling.items:
        row("error", item.value, item.quote)

    row("idempotency", spec.idempotency.value, spec.idempotency.quote)

    if all(i.value == DESCONOCIDO for i in spec.pagination.items):
        pass
    return "\n".join(lines)