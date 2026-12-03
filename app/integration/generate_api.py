"""Generación determinista de guía y cliente desde ApiSpec."""

from __future__ import annotations

from pathlib import Path

from app.integration.api_spec import DESCONOCIDO, ApiSpec, EvidencedAssertion, EvidencedField
from app.integration.fintoc_standalone_template import render_fintoc_standalone_client

ASSUMPTIONS_COMMON = """## Supuestos del cliente (comportamiento implementado)

1. **Autenticación:** envía la API key desde `FINTOC_SECRET_KEY` en el header `Authorization` tal cual indica la especificación (sin prefijo adicional si la fuente no lo exige).
2. **Path:** sustituye `{id}` en el path por `FINTOC_ACCOUNT_ID`; `link_token` sale de `FINTOC_LINK_TOKEN`.
3. **Paginación:** sigue `Link` con `rel="next"` cuando está presente; si no, incrementa `page` hasta una página vacía o con menos de `per_page` ítems. `X-Total-Count` se usa solo para verificar el total recibido.
4. **429:** reintentos con `Retry-After` son defensivos ante rate limiting no detallado en la spec.
5. **Montos:** MXN, USD y UYU con 2 decimales; CLP sin decimales (la fuente puede no listar todas las monedas).
"""


def api_slug(source_id: str) -> str:
    if source_id.startswith("mx-fintoc"):
        return "fintoc"
    parts = source_id.split("-", 1)
    if len(parts) == 2 and parts[0] in ("mx", "uy"):
        return parts[1].replace("-", "_")
    return source_id.replace("-", "_")


def _cite(field: EvidencedField | EvidencedAssertion) -> str:
    quote = field.quote or "—"
    url = field.source_url or "—"
    return f"- **Cita:** `{quote}`\n- **Fuente:** {url}"


def _field_section(title: str, field: EvidencedField) -> list[str]:
    lines = [f"### {title}", "", f"**Valor:** {field.value}", ""]
    if field.value == DESCONOCIDO:
        lines.append("*(Sin evidencia en la especificación — ver supuestos del cliente.)*")
        lines.append("")
    else:
        lines.append(_cite(field))
        lines.append("")
    return lines


def build_guide_markdown(spec: ApiSpec, *, source_id: str) -> str:
    lines: list[str] = [
        f"# Guía de integración API — `{source_id}`",
        "",
        f"Generado desde `integration_specs` (fuentes: {', '.join(spec.source_ids)}).",
        "",
        "## Autenticación",
        "",
    ]
    lines.extend(_field_section("Credenciales", spec.authentication))

    lines.append("## Endpoints (orden de la especificación)")
    lines.append("")
    for idx, ep in enumerate(spec.endpoints, start=1):
        lines.append(f"### {idx}. `{ep.method} {ep.path}`")
        lines.append("")
        lines.append(_cite(ep))  # type: ignore[arg-type]
        lines.append("")
        if ep.parametros:
            lines.append("**Parámetros:**")
            lines.append("")
            lines.append("| nombre | ubicación | obligatorio | tipo | descripción | cita |")
            lines.append("| --- | --- | --- | --- | --- | --- |")
            for par in ep.parametros:
                quote = (par.quote or "—").replace("|", "\\|")
                lines.append(
                    f"| {par.nombre} | {par.ubicacion} | {par.obligatorio} | {par.tipo} | "
                    f"{par.descripcion} | {quote} |"
                )
            lines.append("")
        if ep.campos_respuesta:
            lines.append("**Campos del objeto movimiento:**")
            lines.append("")
            lines.append("| nombre | tipo | descripción | cita |")
            lines.append("| --- | --- | --- | --- |")
            for field in ep.campos_respuesta:
                quote = (field.quote or "—").replace("|", "\\|")
                lines.append(
                    f"| {field.nombre} | {field.tipo} | {field.descripcion} | {quote} |"
                )
            lines.append("")

    lines.append("## Base URL")
    lines.append("")
    lines.extend(_field_section("URL base", spec.base_url))

    lines.append("## Paginación")
    lines.append("")
    for item in spec.pagination.items:
        lines.append(f"- **{item.value}**")
        if item.quote:
            lines.append(_cite(item))
        lines.append("")

    lines.append("## Límites de uso")
    lines.append("")
    lines.extend(_field_section("Rate limits", spec.rate_limits))

    lines.append("## Manejo de errores (por código)")
    lines.append("")
    for item in spec.error_handling.items:
        lines.append(f"- **{item.value}**")
        if item.quote:
            lines.append(_cite(item))
        lines.append("")
    lines.append(
        "El cliente lanza excepciones tipadas para los códigos documentados (incluido **400** cuando aplica)."
    )
    lines.append("")

    lines.append("## Idempotencia")
    lines.append("")
    lines.extend(_field_section("Idempotencia", spec.idempotency))

    lines.append("## Mapeo a las 16 columnas IntegrationMapper")
    lines.append("")
    lines.append("| Columna IntegrationMapper | Campo fuente |")
    lines.append("| --- | --- |")
    mapping = [
        ("fecha", "`transaction_date` o `post_date`"),
        ("concepto", "`description`"),
        ("referencia", "`reference_id`"),
        ("cuenta", "configuración local / env"),
        ("tipo_transaccion", "`type`"),
        ("debe / haber", "signo de `amount` (unidad mínima → decimal)"),
        ("moneda", "`currency`"),
        ("fecha_valor", "`post_date`"),
        ("contraparte", "vacío (no en fuente)"),
        ("numero_documento", "`document_number`"),
        ("saldo", "vacío (no en fuente)"),
        ("id_externo", "`id`"),
        ("descripcion_original", "`description`"),
        ("origen", "`fintoc|api`"),
        ("metadata", "`status`, `pending`, `transfer_id`, `comment`"),
    ]
    for col, src in mapping:
        lines.append(f"| {col} | {src} |")
    lines.append("")
    lines.append(ASSUMPTIONS_COMMON)
    return "\n".join(lines)


def build_client_python(spec: ApiSpec, *, source_id: str) -> str:
    if spec.base_url.value == DESCONOCIDO:
        msg = f"base_url desconocida para {source_id}"
        raise ValueError(msg)
    if not spec.endpoints:
        msg = f"sin endpoints en la spec de {source_id}"
        raise ValueError(msg)
    base = spec.base_url.value
    path = spec.endpoints[0].path
    slug = api_slug(source_id)
    if source_id.startswith("mx-fintoc"):
        return render_fintoc_standalone_client(
            base_url=base,
            movements_path=path,
            cuenta="fintoc-link",
            source_id=source_id,
            slug=slug,
        )
    msg = f"generación autocontenida no implementada para {source_id}"
    raise ValueError(msg)


def write_generated_files(
    *,
    slug: str,
    guide_markdown: str,
    client_python: str,
    root: Path | None = None,
) -> tuple[Path, Path]:
    base = root or Path(__file__).resolve().parents[2]
    out_dir = base / "integrations" / "api" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    guide_path = out_dir / "guide.md"
    client_path = out_dir / "client.py"
    guide_path.write_text(guide_markdown, encoding="utf-8")
    client_path.write_text(client_python, encoding="utf-8")
    init_path = out_dir / "__init__.py"
    if not init_path.exists():
        init_path.write_text("", encoding="utf-8")
    return guide_path, client_path


def load_spec_from_fixture(source_id: str) -> tuple[ApiSpec, int]:
    from app.integration.api_spec_validate import validate_api_spec_draft
    from app.integration.api_spec_extract import draft_from_fixture

    fixtures = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "integration"
    txt = fixtures / f"{source_id}.txt"
    js = fixtures / f"{source_id}.json"
    page = txt.read_text(encoding="utf-8")
    url = "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"
    if source_id != "mx-fintoc-movements-v1":
        url = f"https://fixture.local/{source_id}"
    draft = draft_from_fixture(js.read_text(encoding="utf-8"))
    spec = validate_api_spec_draft(
        draft,
        pages={url: page},
        source_ids=[source_id],
        source_urls=[url],
    )
    return spec, 1


def cli_main(argv: list[str] | None = None) -> int:
    import argparse
    import sys

    from app.config import get_settings
    from app.db import close_pool, get_pool
    from app.integration.api_spec_repository import load_latest_api_spec
    from app.integration.integration_guides_repository import insert_integration_guide
    from app.logging import setup_logging

    parser = argparse.ArgumentParser(description="Genera guía y cliente desde integration_specs")
    parser.add_argument("--source-id", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    settings = get_settings()
    setup_logging(settings.log_level)

    if settings.discovery_offline:
        spec, spec_version = load_spec_from_fixture(args.source_id)
    else:
        get_pool(settings)
        try:
            loaded = load_latest_api_spec(args.source_id)
        finally:
            close_pool()
        if loaded is None:
            print(f"Sin especificación para {args.source_id}", file=sys.stderr)
            return 1
        spec, spec_version = loaded

    guide = build_guide_markdown(spec, source_id=args.source_id)
    client = build_client_python(spec, source_id=args.source_id)
    slug = api_slug(args.source_id)

    if args.dry_run:
        print(guide)
        return 0

    guide_path, client_path = write_generated_files(
        slug=slug,
        guide_markdown=guide,
        client_python=client,
    )
    print(f"Escrito: {guide_path}")
    print(f"Escrito: {client_path}")

    if not settings.discovery_offline:
        get_pool(settings)
        try:
            row_id = insert_integration_guide(
                source_id=args.source_id,
                spec_version=spec_version,
                slug=slug,
                guide_markdown=guide,
                client_python=client,
            )
        finally:
            close_pool()
        if row_id is None:
            print("Sin cambios en integration_guides (mismo hash)")
        else:
            print(f"integration_guides id={row_id}")
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(cli_main())