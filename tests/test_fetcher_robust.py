from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import pytest

from app.discovery.fetcher import (
    MAX_RESPONSE_BYTES,
    FetchRejected,
    PoliteFetcher,
    REQUEST_TIMEOUT_S,
    SOURCE_BUDGET_S,
    _HostRobots,
)
from app.discovery.models import SourceEntry
from app.discovery.probe_core import IncrementalProbeReport, probe_domain_assets, run_probe
from app.discovery.settings import reset_discovery_settings_cache
from urllib.robotparser import RobotFileParser

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "probe"


class _HandlerState:
    hits: dict[str, int] = {}
    robots_mode: str = "allow"
    page_mode: str = "ok"
    body_size: int | None = None


class _SlowHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return

    def _send(self, status: int, body: bytes, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        extra = headers or {}
        for key, value in extra.items():
            self.send_header(key, value)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        _HandlerState.hits[path] = _HandlerState.hits.get(path, 0) + 1

        if path == "/robots.txt":
            if _HandlerState.robots_mode == "timeout":
                time.sleep(3)
                self._send(200, b"User-agent: *\nAllow: /\n")
                return
            if _HandlerState.robots_mode == "404":
                self._send(404, b"")
                return
            if _HandlerState.robots_mode in ("400", "403"):
                self._send(int(_HandlerState.robots_mode), b"")
                return
            if _HandlerState.robots_mode == "429_always":
                self._send(429, b"rate", {"Retry-After": "0"})
                return
            if _HandlerState.robots_mode == "429":
                if _HandlerState.hits.get(path, 0) < 2:
                    self._send(429, b"rate", {"Retry-After": "0"})
                    return
                self._send(200, b"User-agent: *\nAllow: /\n")
                return
            if _HandlerState.robots_mode == "500":
                self._send(500, b"error")
                return
            if _HandlerState.robots_mode == "disallow":
                self._send(200, b"User-agent: *\nDisallow: /\n")
                return
            self._send(200, b"User-agent: *\nAllow: /\n")
            return

        if path in ("/llms.txt", "/sitemap.xml", "/openapi.json", "/swagger.json"):
            self._send(200, b'{"ok": true}')
            return

        if path in ("/slow", "/delay"):
            time.sleep(3 if path == "/slow" else 0.6)
            self._send(200, b"<html>late</html>")
            return

        if path == "/huge":
            size = _HandlerState.body_size or (MAX_RESPONSE_BYTES + 500_000)
            self._send(200, b"x" * size)
            return

        if path == "/429":
            if _HandlerState.hits[path] == 1:
                self._send(429, b"rate", {"Retry-After": "0"})
                return
            self._send(200, b"<html>ok after retry</html>")
            return

        if path == "/500":
            self._send(500, b"fail")
            return

        if path == "/404":
            self._send(404, b"nf")
            return

        if path == "/redirect":
            self.send_response(302)
            self.send_header("Location", f"http://{self.headers['Host']}/final")
            self.end_headers()
            return

        if path == "/final":
            self._send(200, b"<html>final page</html>")
            return

        self._send(200, b"<html><a href='/doc.pdf'>pdf</a> body</html>")


@pytest.fixture()
def http_server() -> str:
    _HandlerState.hits.clear()
    _HandlerState.robots_mode = "allow"
    _HandlerState.page_mode = "ok"
    _HandlerState.body_size = None
    server = ThreadingHTTPServer(("127.0.0.1", 0), _SlowHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    base = f"http://{host}:{port}"
    yield base
    server.shutdown()


@pytest.fixture()
def fetcher(tmp_path: Path, http_server: str) -> PoliteFetcher:
    # min_interval 0 para tests rápidos
    return PoliteFetcher(
        user_agent="IntegrationMapper-test",
        cache_dir=tmp_path,
        min_interval_s=0.0,
        request_timeout_s=2.0,
        source_budget_s=5.0,
    )


def _url(base: str, path: str) -> str:
    return f"{base}{path}"


def test_request_timeout(fetcher: PoliteFetcher, http_server: str) -> None:
    with pytest.raises(FetchRejected, match="timeout"):
        fetcher.fetch(_url(http_server, "/slow"), use_cache=False)


def test_response_size_truncated(fetcher: PoliteFetcher, http_server: str) -> None:
    result = fetcher.fetch(_url(http_server, "/huge"), use_cache=False)
    assert result.truncated is True
    assert result.bytes_len <= MAX_RESPONSE_BYTES


def test_429_retries_once_then_ok(fetcher: PoliteFetcher, http_server: str) -> None:
    result = fetcher.fetch(_url(http_server, "/429"), use_cache=False)
    assert result.status_code == 200
    assert _HandlerState.hits["/429"] == 2


def test_5xx_retries_once_then_fail(fetcher: PoliteFetcher, http_server: str) -> None:
    with pytest.raises(FetchRejected, match="500"):
        fetcher.fetch(_url(http_server, "/500"), use_cache=False)
    assert _HandlerState.hits["/500"] == 2


def test_404_is_error(fetcher: PoliteFetcher, http_server: str) -> None:
    with pytest.raises(FetchRejected, match="404"):
        fetcher.fetch(_url(http_server, "/404"), use_cache=False)


def test_redirect_records_final_url(fetcher: PoliteFetcher, http_server: str) -> None:
    original = _url(http_server, "/redirect")
    result = fetcher.fetch(original, use_cache=False)
    assert result.original_url == original
    assert result.url.endswith("/final")


def test_robots_404_allows_fetch(fetcher: PoliteFetcher, http_server: str) -> None:
    _HandlerState.robots_mode = "404"
    result = fetcher.fetch(_url(http_server, "/"), use_cache=False)
    assert result.status_code == 200


@pytest.mark.parametrize("mode", ("400", "403"))
def test_robots_4xx_allows_fetch(
    fetcher: PoliteFetcher,
    http_server: str,
    mode: str,
) -> None:
    _HandlerState.hits.clear()
    _HandlerState.robots_mode = mode
    fetcher._host_robots.clear()
    result = fetcher.fetch(_url(http_server, "/"), use_cache=False)
    assert result.status_code == 200


def test_robots_429_blocks_when_persistent(fetcher: PoliteFetcher, http_server: str) -> None:
    _HandlerState.hits.clear()
    _HandlerState.robots_mode = "429_always"
    fetcher._host_robots.clear()
    with pytest.raises(FetchRejected, match="ilegible"):
        fetcher.fetch(_url(http_server, "/"), use_cache=False)


def test_robots_429_retries_then_allows(fetcher: PoliteFetcher, http_server: str) -> None:
    _HandlerState.hits.clear()
    _HandlerState.robots_mode = "429"
    fetcher._host_robots.clear()
    result = fetcher.fetch(_url(http_server, "/"), use_cache=False)
    assert result.status_code == 200
    assert _HandlerState.hits["/robots.txt"] == 2


def test_robots_timeout_blocks_host(tmp_path: Path, http_server: str) -> None:
    _HandlerState.hits.clear()
    _HandlerState.robots_mode = "timeout"
    fetcher = PoliteFetcher(
        user_agent="IntegrationMapper-test",
        cache_dir=tmp_path,
        min_interval_s=0.0,
        request_timeout_s=0.3,
        source_budget_s=5.0,
    )
    with pytest.raises(FetchRejected, match="ilegible"):
        fetcher.fetch(_url(http_server, "/"), use_cache=False)


def test_robots_log_includes_host_and_cause(
    fetcher: PoliteFetcher,
    http_server: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    import logging

    _HandlerState.hits.clear()
    _HandlerState.robots_mode = "500"
    fetcher._host_robots.clear()
    with caplog.at_level(logging.ERROR, logger="app.discovery.fetcher"):
        with pytest.raises(FetchRejected, match="ilegible"):
            fetcher.fetch(_url(http_server, "/"), use_cache=False, source_id="log-test")
    joined = " ".join(r.message for r in caplog.records)
    host = urlparse(http_server).netloc
    assert host in joined
    assert "HTTP 500" in joined
    assert "robots.txt ilegible" in joined


def test_probe_domain_assets_sondeo_local(
    fetcher: PoliteFetcher,
    http_server: str,
) -> None:
    _HandlerState.hits.clear()
    _HandlerState.robots_mode = "404"
    fetcher._host_robots.clear()
    domain = urlparse(http_server).netloc
    row = probe_domain_assets(domain, fetcher)
    assert row.error is None
    assert set(row.found) == {
        "/llms.txt",
        "/sitemap.xml",
        "/openapi.json",
        "/swagger.json",
    }


def test_run_probe_escribe_informe_si_falla_dominio(tmp_path: Path) -> None:
    from unittest.mock import MagicMock

    html = (FIXTURES / "page_rich.html").read_text(encoding="utf-8")
    fetcher = MagicMock()

    def _fetch(url: str, **kwargs: object):
        from app.discovery.fetcher import FetchResult
        from app.discovery.text import html_to_text

        return FetchResult(
            url=url,
            original_url=url,
            status_code=200,
            raw_body=html,
            text=html_to_text(html),
            content_hash="x",
            from_cache=False,
            bytes_len=len(html),
        )

    fetcher.fetch.side_effect = _fetch
    fetcher.robots_allows.side_effect = RuntimeError("fallo en robots_allows")
    fetcher.host_robots_unreadable.return_value = False

    report = tmp_path / "probe_report.md"
    run_probe(
        sources_path=FIXTURES / "sources_probe.yaml",
        report_path=report,
        fetcher=fetcher,
        max_priority=1,
    )
    text = report.read_text(encoding="utf-8")
    assert "probe-registry" in text
    assert "## Dominios" in text
    assert "fallo en robots_allows" in text or "error:" in text


def test_robots_unreadable_blocks_host(fetcher: PoliteFetcher, http_server: str) -> None:
    _HandlerState.robots_mode = "500"
    with pytest.raises(FetchRejected, match="ilegible"):
        fetcher.fetch(_url(http_server, "/"), use_cache=False)
    with pytest.raises(FetchRejected, match="ilegible"):
        fetcher.fetch(_url(http_server, "/other"), use_cache=False)


def test_robots_override_allows_unreadable_host(
    fetcher: PoliteFetcher,
    http_server: str,
) -> None:
    _HandlerState.robots_mode = "500"
    fetcher._host_robots.clear()
    result = fetcher.fetch(
        _url(http_server, "/"),
        use_cache=False,
        robots_override=True,
        override_reason="fuente crítica de registro",
        source_id="test-override",
    )
    assert result.status_code == 200


def test_override_without_reason_invalidates_model() -> None:
    with pytest.raises(ValueError, match="override_reason"):
        SourceEntry.model_validate(
            {
                "id": "x",
                "country": "UY",
                "kind": "registry",
                "url": "https://example.com/",
                "robots_override": True,
            }
        )


def test_source_budget_includes_robots_and_page(tmp_path: Path, http_server: str) -> None:
    _HandlerState.robots_mode = "allow"
    fetcher = PoliteFetcher(
        user_agent="IntegrationMapper-test",
        cache_dir=tmp_path,
        min_interval_s=0.0,
        request_timeout_s=0.2,
        source_budget_s=5.0,
    )
    with pytest.raises(FetchRejected, match="timeout"):
        fetcher.fetch(_url(http_server, "/slow"), use_cache=False)


def test_incremental_probe_report(tmp_path: Path) -> None:
    path = tmp_path / "probe_report.md"
    report = IncrementalProbeReport(
        path,
        sources_path=Path("config/sources.yaml"),
        max_priority=1,
    )
    from app.discovery.probe_core import SourceProbeResult

    row_a = SourceProbeResult("a", "ok", "200", 10, 5, 1, False)
    row_b = SourceProbeResult("b", "error", "—", 0, 0, 0, False, error="HTTP 404")
    report.append_source(row_a)
    report.append_source(row_b)
    report.finalize([])
    text = path.read_text(encoding="utf-8")
    assert "| a | ok |" in text
    assert "| b | error |" in text
    assert "## Dominios" in text


def test_probe_continues_after_error(tmp_path: Path) -> None:
    from unittest.mock import MagicMock

    from app.discovery.fetcher import FetchRejected

    html = (FIXTURES / "page_rich.html").read_text(encoding="utf-8")
    fetcher = MagicMock()
    fetcher.robots_allows.return_value = True
    fetcher.host_robots_unreadable.return_value = False

    def _fetch(url: str, **kwargs: object):
        if kwargs.get("source_id") == "bad-one":
            raise FetchRejected("HTTP 404")
        from app.discovery.text import html_to_text

        from app.discovery.fetcher import FetchResult

        return FetchResult(
            url=url,
            original_url=url,
            status_code=200,
            raw_body=html,
            text=html_to_text(html),
            content_hash="x",
            from_cache=False,
            bytes_len=len(html),
        )

    fetcher.fetch.side_effect = _fetch

    sources = tmp_path / "sources.yaml"
    sources.write_text(
        """
sources:
  - id: bad-one
    country: UY
    kind: registry
    url: https://fixture.local/bad
  - id: good-one
    country: UY
    kind: registry
    url: https://fixture.local/good
""",
        encoding="utf-8",
    )
    report = tmp_path / "report.md"
    run_probe(
        sources_path=sources,
        report_path=report,
        fetcher=fetcher,
        command_budget_s=600,
    )
    text = report.read_text(encoding="utf-8")
    assert "| bad-one | error |" in text
    assert "| good-one | ok |" in text


def test_probe_cli_empty_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    reset_discovery_settings_cache()
    for key in list(os.environ):
        if key.startswith(("DATABASE_", "MCP_", "ANTHROPIC_", "OPENAI_", "LLM_")):
            monkeypatch.delenv(key, raising=False)
    repo_root = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    for key in list(env):
        if key.startswith(("DATABASE_", "MCP_", "ANTHROPIC_", "OPENAI_", "LLM_")):
            env.pop(key, None)
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "app.discovery.probe",
            "--sources",
            str(FIXTURES / "sources_probe.yaml"),
            "--report",
            str(tmp_path / "out.md"),
            "--max-priority",
            "1",
        ],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "out.md").is_file()
    assert "probe-registry" in (tmp_path / "out.md").read_text(encoding="utf-8")


def test_each_source_leaves_result_line(tmp_path: Path) -> None:
    from unittest.mock import MagicMock

    from app.discovery.probe_core import probe_source

    source = SourceEntry.model_validate(
        {
            "id": "line-test",
            "country": "UY",
            "kind": "registry",
            "url": "https://example.com/",
        }
    )
    fetcher = MagicMock()
    fetcher.fetch.side_effect = FetchRejected("HTTP 500 tras reintento")
    row = probe_source(source, fetcher)
    assert row.outcome == "error"
    assert row.error is not None