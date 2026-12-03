"""Análisis y reporte de diagnóstico de fuentes (sin relevamiento completo)."""

from __future__ import annotations

import logging
import sys
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from app.discovery.fetcher import (
    FetchRejected,
    FetchResult,
    PoliteFetcher,
    extract_links,
)
from app.discovery.redirects import url_requires_login
from app.discovery.models import SourceEntry
from app.discovery.sources import DEFAULT_SOURCES_PATH, load_sources
from app.discovery.text import normalize_for_quote_match

logger = logging.getLogger(__name__)

PROBE_COMMAND_BUDGET_S = 600.0

FILE_SUFFIXES = (".pdf", ".xls", ".xlsx", ".csv", ".json")
DOMAIN_PROBE_PATHS = ("/llms.txt", "/sitemap.xml", "/openapi.json", "/swagger.json")

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_REPORT_PATH = ROOT / "exports" / "probe_report.md"

SourceOutcome = Literal[
    "ok",
    "redirect",
    "error",
    "timeout",
    "blocked",
    "omitted",
    "requiere_login",
    "truncada_no_procesable",
    "sin_texto",
]


@dataclass
class SourceProbeResult:
    source_id: str
    outcome: SourceOutcome
    http_status: str
    html_bytes: int
    text_chars: int
    link_count: int
    js_likely: bool
    file_links: list[str] = field(default_factory=list)
    markers: str = "n/a"
    truncated: bool = False
    override_used: bool = False
    final_url: str = ""
    elapsed_s: float = 0.0
    error: str | None = None
    pdf_pages: int | None = None


@dataclass
class DomainProbeResult:
    domain: str
    found: list[str] = field(default_factory=list)
    blocked: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    error: str | None = None


def _domain_base_url(domain: str) -> str:
    host = domain.lower()
    if host.startswith("127.0.0.1") or host.startswith("localhost"):
        return f"http://{domain}"
    return f"https://{domain}"


def file_asset_links(links: list[str]) -> list[str]:
    lower_suffixes = FILE_SUFFIXES
    out: list[str] = []
    for link in links:
        path = urlparse(link).path.lower()
        if any(path.endswith(s) for s in lower_suffixes):
            out.append(link)
    return sorted(set(out))


def looks_js_rendered(html_bytes: int, text_chars: int, link_count: int) -> bool:
    if html_bytes > 20_000 and text_chars < 400:
        return True
    return html_bytes > 8_000 and link_count < 2


def marker_check(text: str, markers: list[str]) -> str:
    if not markers:
        return "n/a"
    normalized = normalize_for_quote_match(text)
    for marker in markers:
        if normalize_for_quote_match(marker) not in normalized:
            return "mismatch"
    return "ok"


def classify_error_outcome(reason: str) -> SourceOutcome:
    lowered = reason.lower()
    if "requiere_login" in lowered:
        return "requiere_login"
    if "timeout" in lowered:
        return "timeout"
    if "robots" in lowered:
        return "blocked"
    return "error"


def classify_success_outcome(fetch: FetchResult) -> SourceOutcome:
    if fetch.original_url.rstrip("/") != fetch.url.rstrip("/"):
        return "redirect"
    return "ok"


def analyze_fetch(source: SourceEntry, fetch: FetchResult) -> SourceProbeResult:
    links = extract_links(fetch.raw_body, fetch.url) if not fetch.is_pdf else []
    file_links = file_asset_links(links)
    markers = marker_check(fetch.text, source.expect_markers)
    if fetch.truncated_unprocessable:
        outcome: SourceOutcome = "truncada_no_procesable"
    elif fetch.is_pdf and fetch.pdf_text_empty:
        outcome = "sin_texto"
    elif url_requires_login(fetch.url):
        outcome = "requiere_login"
    else:
        outcome = classify_success_outcome(fetch)
    return SourceProbeResult(
        source_id=source.id,
        outcome=outcome,
        http_status=str(fetch.status_code),
        html_bytes=fetch.bytes_len,
        text_chars=len(fetch.text),
        link_count=len(links),
        js_likely=looks_js_rendered(fetch.bytes_len, len(fetch.text), len(links)),
        file_links=file_links,
        markers=markers,
        truncated=fetch.truncated,
        override_used=source.robots_override,
        final_url=fetch.url,
        pdf_pages=fetch.pdf_pages,
    )


def omitted_row(source: SourceEntry, *, reason: str) -> SourceProbeResult:
    return SourceProbeResult(
        source_id=source.id,
        outcome="omitted",
        http_status="—",
        html_bytes=0,
        text_chars=0,
        link_count=0,
        js_likely=False,
        markers="n/a" if not source.expect_markers else "mismatch",
        error=reason,
    )


def probe_source(source: SourceEntry, fetcher: PoliteFetcher) -> SourceProbeResult:
    started = time.monotonic()
    try:
        result = fetcher.fetch(
            source.url,
            use_cache=False,
            source_id=source.id,
            robots_override=source.robots_override,
            override_reason=source.override_reason,
        )
    except FetchRejected as exc:
        elapsed = time.monotonic() - started
        outcome = classify_error_outcome(exc.reason)
        return SourceProbeResult(
            source_id=source.id,
            outcome=outcome,
            http_status="—",
            html_bytes=0,
            text_chars=0,
            link_count=0,
            js_likely=False,
            markers="n/a" if not source.expect_markers else "mismatch",
            override_used=source.robots_override,
            elapsed_s=elapsed,
            error=exc.reason,
        )
    row = analyze_fetch(source, result)
    row.elapsed_s = time.monotonic() - started
    return row


def probe_domain_assets(domain: str, fetcher: PoliteFetcher) -> DomainProbeResult:
    base = _domain_base_url(domain)
    out = DomainProbeResult(domain=domain)
    try:
        sample_url = base + "/"
        if fetcher.host_robots_unreadable(sample_url):
            out.blocked.extend(list(DOMAIN_PROBE_PATHS))
            return out
        for path in DOMAIN_PROBE_PATHS:
            try:
                url = f"{base}{path}"
                if not fetcher.robots_allows(url):
                    out.blocked.append(path)
                    continue
                result = fetcher.fetch(url, use_cache=False, source_id=f"domain:{domain}")
                if (
                    200 <= result.status_code < 300
                    and result.bytes_len > 0
                    and not url_requires_login(result.url)
                ):
                    out.found.append(path)
                else:
                    out.missing.append(path)
            except FetchRejected:
                out.missing.append(path)
            except Exception as exc:
                out.error = f"{path}: {exc}"
    except Exception as exc:
        out.error = str(exc)
    return out


def probe_domains_for_sources(
    sources: list[SourceEntry],
    fetcher: PoliteFetcher,
    *,
    deadline: float | None = None,
) -> list[DomainProbeResult]:
    domains = sorted({urlparse(s.url).netloc.lower() for s in sources})
    rows: list[DomainProbeResult] = []
    for domain in domains:
        if deadline is not None and time.monotonic() > deadline:
            break
        try:
            rows.append(probe_domain_assets(domain, fetcher))
        except Exception as exc:
            rows.append(DomainProbeResult(domain=domain, error=str(exc)))
    return rows


def _format_source_row(row: SourceProbeResult) -> str:
    files = ", ".join(row.file_links[:5])
    if len(row.file_links) > 5:
        files += f" (+{len(row.file_links) - 5})"
    js = "sí" if row.js_likely else "no"
    trunc = "sí" if row.truncated else "no"
    override = "sí" if row.override_used else "no"
    err = (row.error or "").replace("|", "\\|")
    final = (row.final_url or "—").replace("|", "\\|")
    pdf_pages = row.pdf_pages if row.pdf_pages is not None else "—"
    return (
        f"| {row.source_id} | {row.outcome} | {row.http_status} | {row.html_bytes} | "
        f"{row.text_chars} | {pdf_pages} | {row.link_count} | {js} | {row.markers} | {trunc} | "
        f"{override} | {final} | {files or '—'} | {err or '—'} | "
        f"{row.elapsed_s:.1f}s |"
    )


TABLE_HEADER = (
    "| id | estado | HTTP | bytes HTML | texto útil | PDF págs | enlaces | ¿JS? | markers | "
    "truncada | override | URL final | archivos | error | tiempo |"
)
TABLE_SEP = (
    "| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- | --- | ---: |"
)


class IncrementalProbeReport:
    def __init__(
        self,
        path: Path,
        *,
        sources_path: Path,
        max_priority: int | None,
    ) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
        header = [
            "# Diagnóstico de fuentes",
            "",
            f"- Generado: {ts}",
            f"- Archivo: `{sources_path.as_posix()}`",
            f"- Filtro priority: {max_priority if max_priority is not None else 'todas'}",
            "",
            "## Fuentes",
            "",
            TABLE_HEADER,
            TABLE_SEP,
        ]
        self.path.write_text("\n".join(header) + "\n", encoding="utf-8")

    def append_source(self, row: SourceProbeResult) -> None:
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(_format_source_row(row) + "\n")

    def finalize(self, domain_rows: list[DomainProbeResult], *, note: str | None = None) -> None:
        lines: list[str] = ["", "## Dominios (archivos estándar)", ""]
        if note:
            lines.extend([f"*{note}*", ""])
        if not domain_rows:
            lines.append("_Sección omitida por tope de tiempo del comando._")
            lines.append("")
        for dom in domain_rows:
            found = ", ".join(dom.found) or "—"
            blocked = ", ".join(dom.blocked) or "—"
            missing = ", ".join(dom.missing) or "—"
            lines.append(f"### `{dom.domain}`")
            if dom.error:
                lines.append(f"- error: {dom.error.replace('|', '\\|')}")
            lines.append(f"- encontrados: {found}")
            lines.append(f"- bloqueados por robots: {blocked}")
            lines.append(f"- no hallados (HTTP): {missing}")
            lines.append("")
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write("\n".join(lines).rstrip() + "\n")


def render_markdown(
    *,
    source_rows: list[SourceProbeResult],
    domain_rows: list[DomainProbeResult],
    sources_path: Path,
    max_priority: int | None,
) -> str:
    ts = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Diagnóstico de fuentes",
        "",
        f"- Generado: {ts}",
        f"- Archivo: `{sources_path.as_posix()}`",
        f"- Filtro priority: {max_priority if max_priority is not None else 'todas'}",
        "",
        "## Fuentes",
        "",
        TABLE_HEADER,
        TABLE_SEP,
    ]
    for row in source_rows:
        lines.append(_format_source_row(row))

    lines.extend(["", "## Dominios (archivos estándar)", ""])
    for dom in domain_rows:
        found = ", ".join(dom.found) or "—"
        blocked = ", ".join(dom.blocked) or "—"
        missing = ", ".join(dom.missing) or "—"
        lines.append(f"### `{dom.domain}`")
        if dom.error:
            lines.append(f"- error: {dom.error.replace('|', '\\|')}")
        lines.append(f"- encontrados: {found}")
        lines.append(f"- bloqueados por robots: {blocked}")
        lines.append(f"- no hallados (HTTP): {missing}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def run_probe(
    *,
    sources_path: Path | None = None,
    report_path: Path | None = None,
    fetcher: PoliteFetcher,
    max_priority: int | None = None,
    command_budget_s: float = PROBE_COMMAND_BUDGET_S,
) -> Path:
    src_path = sources_path or DEFAULT_SOURCES_PATH
    out_path = report_path or DEFAULT_REPORT_PATH
    sources = load_sources(src_path, max_priority=max_priority)
    deadline = time.monotonic() + command_budget_s

    report = IncrementalProbeReport(
        out_path,
        sources_path=src_path,
        max_priority=max_priority,
    )
    source_rows: list[SourceProbeResult] = []
    command_timed_out = False

    for index, source in enumerate(sources):
        if time.monotonic() > deadline:
            command_timed_out = True
            for pending in sources[index:]:
                row = omitted_row(pending, reason="tope de 10 minutos del comando")
                source_rows.append(row)
                report.append_source(row)
                print(
                    f"{row.source_id} {row.outcome} {row.elapsed_s:.1f}s",
                    file=sys.stdout,
                )
            break

        try:
            row = probe_source(source, fetcher)
        except Exception as exc:
            row = SourceProbeResult(
                source_id=source.id,
                outcome="error",
                http_status="—",
                html_bytes=0,
                text_chars=0,
                link_count=0,
                js_likely=False,
                markers="n/a" if not source.expect_markers else "mismatch",
                override_used=source.robots_override,
                error=str(exc),
            )
        source_rows.append(row)
        report.append_source(row)
        print(
            f"{row.source_id} {row.outcome} {row.elapsed_s:.1f}s",
            file=sys.stdout,
        )

    domain_note = None
    if command_timed_out:
        domain_note = "El comando alcanzó el tope de 10 minutos; dominios pueden estar incompletos."

    try:
        domain_rows = probe_domains_for_sources(sources, fetcher, deadline=deadline)
    except Exception as exc:
        logger.exception("probe dominios falló")
        domain_rows = []
        extra = f" Error en sondeo de dominios: {exc}"
        domain_note = (domain_note or "") + extra if domain_note else extra.strip()

    try:
        report.finalize(domain_rows, note=domain_note)
    except Exception as exc:
        logger.exception("probe no pudo finalizar informe")
        with out_path.open("a", encoding="utf-8") as handle:
            handle.write(f"\n\n_Error al finalizar informe: {exc}_\n")
    logger.info("probe report escrito", extra={"path": str(out_path)})
    return out_path