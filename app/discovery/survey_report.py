"""Salida de consola para dry-run del relevamiento."""

from __future__ import annotations

from dataclasses import dataclass, field

from app.discovery.chunking import estimate_tokens


@dataclass
class SourceDryRunLine:
    source_id: str
    url: str
    pages: int = 0
    chars: int = 0
    tokens_estimated: int = 0


@dataclass
class SkippedSource:
    source_id: str
    reason: str


@dataclass
class DryRunReport:
    lines: list[SourceDryRunLine] = field(default_factory=list)
    skipped: list[SkippedSource] = field(default_factory=list)
    max_pages: int = 0
    max_tokens: int = 0

    def add_page(self, source_id: str, url: str, text: str) -> None:
        line = self._line(source_id, url)
        line.pages += 1
        line.chars += len(text)
        line.tokens_estimated += estimate_tokens(text)

    def _line(self, source_id: str, url: str) -> SourceDryRunLine:
        for row in self.lines:
            if row.source_id == source_id:
                return row
        row = SourceDryRunLine(source_id=source_id, url=url)
        self.lines.append(row)
        return row


def estimate_cost_usd(
    tokens: int,
    *,
    input_usd_per_mtok: float,
    output_usd_per_mtok: float,
    output_ratio: float = 0.25,
) -> float:
    input_cost = (tokens / 1_000_000) * input_usd_per_mtok
    output_tokens = tokens * output_ratio
    output_cost = (output_tokens / 1_000_000) * output_usd_per_mtok
    return input_cost + output_cost


def format_dry_run_report(
    report: DryRunReport,
    *,
    input_usd_per_mtok: float,
    output_usd_per_mtok: float,
) -> str:
    total_pages = sum(row.pages for row in report.lines)
    total_chars = sum(row.chars for row in report.lines)
    total_tokens = sum(row.tokens_estimated for row in report.lines)
    total_usd = estimate_cost_usd(
        total_tokens,
        input_usd_per_mtok=input_usd_per_mtok,
        output_usd_per_mtok=output_usd_per_mtok,
    )
    lines: list[str] = [
        "",
        "## Dry-run por fuente",
        "",
        "| id | URL | páginas | caracteres | tokens est. |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for row in report.lines:
        url = row.url.replace("|", "\\|")
        lines.append(
            f"| {row.source_id} | {url} | {row.pages} | {row.chars} | "
            f"{row.tokens_estimated} |"
        )
    if report.skipped:
        lines.extend(["", "### Fuentes omitidas", ""])
        for skip in report.skipped:
            lines.append(f"- `{skip.source_id}`: {skip.reason}")
    lines.extend(
        [
            "",
            f"- **Total:** {total_pages} páginas, {total_chars} caracteres, "
            f"{total_tokens} tokens estimados",
            "- _La estimación de tokens es aproximada (heurística CHARS_PER_TOKEN); "
            "la corrida real usa tokens reportados por la API._",
            f"- **Tope páginas:** {total_pages}/{report.max_pages}",
            f"- **Tope tokens (estimado):** {total_tokens}/{report.max_tokens}",
            f"- **Costo estimado (USD):** ${total_usd:.4f}",
            "",
        ]
    )
    return "\n".join(lines)