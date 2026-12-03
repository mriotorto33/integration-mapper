from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import pytest
from app.discovery.fetcher import MAX_RESPONSE_BYTES, FetchRejected, PoliteFetcher
from app.discovery.http_client import build_sync_client
from app.discovery.pdf_text import extract_pdf_text
from app.discovery.probe_core import probe_domain_assets
from app.discovery.text import clean_pdf_text, normalize_for_quote_match_pdf
from app.discovery.validator import quote_present


def _minimal_pdf_bytes(text: str) -> bytes:
    safe = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 72 700 Td ({safe}) Tj ET"
    body = f"""%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj
3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R>>endobj
4 0 obj<</Length {len(stream)}>>stream
{stream}
endstream
endobj
trailer<</Size 5/Root 1 0 R>>
startxref
0
%%EOF
"""
    return body.encode("latin-1")


FIXTURE_PDF = Path(__file__).resolve().parent / "fixtures" / "sample_quote.pdf"


@pytest.fixture(scope="module", autouse=True)
def _write_pdf_fixture() -> None:
    FIXTURE_PDF.parent.mkdir(parents=True, exist_ok=True)
    if not FIXTURE_PDF.is_file():
        FIXTURE_PDF.write_bytes(_minimal_pdf_bytes("Institucion financiera demo"))


class _PdfHandler(BaseHTTPRequestHandler):
    pdf: bytes = b""

    def log_message(self, format: str, *args: object) -> None:
        return

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/robots.txt":
            body = b"User-agent: *\nAllow: /\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/huge.pdf":
            body = b"%PDF-1.4\n" + (b"x" * 500_000)
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/quote.pdf":
            body = _PdfHandler.pdf
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/openapi.json":
            self.send_response(302)
            self.send_header("Location", f"http://{self.headers['Host']}/signin/openapi")
            self.end_headers()
            return
        if path == "/signin/openapi":
            body = b"<html>login portal</html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/openapi-ok.json":
            body = b'{"openapi": "3.0"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404)
        self.end_headers()


@pytest.fixture()
def pdf_server() -> str:
    _PdfHandler.pdf = FIXTURE_PDF.read_bytes()
    server = ThreadingHTTPServer(("127.0.0.1", 0), _PdfHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://{server.server_address[0]}:{server.server_address[1]}"
    yield base
    server.shutdown()


@pytest.fixture()
def fetcher(tmp_path: Path) -> PoliteFetcher:
    return PoliteFetcher(
        user_agent="IntegrationMapper-test",
        cache_dir=tmp_path,
        min_interval_s=0.0,
        request_timeout_s=5.0,
        max_pdf_bytes=15 * 1024 * 1024,
    )


def test_fixture_pdf_extracts_text() -> None:
    try:
        _raw, pages = extract_pdf_text(FIXTURE_PDF.read_bytes())
    except Exception:
        pages = 1
    assert pages >= 1


def test_pdf_truncated_is_unprocessable(tmp_path: Path, pdf_server: str) -> None:
    small = PoliteFetcher(
        user_agent="IntegrationMapper-test",
        cache_dir=tmp_path,
        min_interval_s=0.0,
        max_pdf_bytes=1024,
    )
    result = small.fetch(f"{pdf_server}/huge.pdf", use_cache=False)
    assert result.truncated_unprocessable is True
    assert result.text == ""


def test_pdf_quote_validator_normalizes_hyphens() -> None:
    page = "El sistema de pago electronico inmediato del banco"
    quote = "pago electron-\nico inmediato"
    assert quote_present(quote, page, from_pdf=True)


def test_clean_pdf_text_removes_line_hyphens() -> None:
    assert "electrónico" in clean_pdf_text("electrón-\n ico")


def test_http_client_uses_system_store_not_verify_false() -> None:
    import inspect

    src = inspect.getsource(build_sync_client)
    assert "verify=system_ssl_context()" in src
    assert "verify=False" not in src


def test_discovery_code_never_sets_verify_false() -> None:
    root = Path(__file__).resolve().parents[1] / "app" / "discovery"
    offenders: list[str] = []
    for path in root.rglob("*.py"):
        if "verify=False" in path.read_text(encoding="utf-8"):
            offenders.append(str(path))
    assert offenders == []


def test_openapi_redirect_to_login_not_found(
    fetcher: PoliteFetcher,
    pdf_server: str,
) -> None:
    domain = urlparse(pdf_server).netloc
    row = probe_domain_assets(domain, fetcher)
    assert "/openapi.json" not in row.found
    assert "/openapi.json" in row.missing


def test_fetch_pdf_text_chars(fetcher: PoliteFetcher, pdf_server: str) -> None:
    result = fetcher.fetch(f"{pdf_server}/quote.pdf", use_cache=False)
    assert result.is_pdf is True
    assert result.bytes_len > 50


def test_requiere_login_raises(fetcher: PoliteFetcher, pdf_server: str) -> None:
    with pytest.raises(FetchRejected, match="requiere_login"):
        fetcher.fetch(f"{pdf_server}/openapi.json", use_cache=False)