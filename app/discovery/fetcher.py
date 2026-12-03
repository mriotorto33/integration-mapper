"""Descarga educada con robots.txt, rate limit, timeouts y caché en disco."""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import time
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Literal
from urllib.parse import urljoin, urlparse

import httpx
from urllib.robotparser import RobotFileParser

from app.discovery.http_client import build_sync_client
from app.discovery.pdf_text import extract_pdf_text
from app.discovery.redirects import url_requires_login
from app.discovery.text import html_to_text
from app.discovery.tls import is_tls_verification_error

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT_S = 20.0
SOURCE_BUDGET_S = 45.0
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_PDF_BYTES = 15 * 1024 * 1024
REDIRECT_STATUS = frozenset({301, 302, 303, 307, 308})
MAX_REDIRECTS = 10

ROBOTS_FALLBACK_ALLOW_ALL = "User-agent: *\nAllow: /\n"


class _HrefParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        for key, value in attrs:
            if key.lower() == "href" and value:
                self.hrefs.append(value)


def extract_links(raw_html: str, base_url: str) -> list[str]:
    parser = _HrefParser()
    parser.feed(raw_html)
    return [urljoin(base_url, href) for href in parser.hrefs]


def same_domain_links(raw_html: str, base_url: str, *, limit: int = 30) -> list[str]:
    """Enlaces https del mismo host que la fuente (profundidad 1 desde la página raíz)."""
    base = urlparse(base_url)
    found: list[str] = []
    seen: set[str] = set()
    for href in extract_links(raw_html, base_url):
        absolute = href
        parsed = urlparse(absolute)
        if parsed.scheme != "https":
            continue
        if parsed.netloc.lower() != base.netloc.lower():
            continue
        if "linkedin.com" in parsed.netloc.lower():
            continue
        if absolute in seen or absolute.rstrip("/") == base_url.rstrip("/"):
            continue
        seen.add(absolute)
        found.append(absolute)
        if len(found) >= limit:
            break
    return found


BLOCKED_NETLOCS = {"linkedin.com", "www.linkedin.com"}

RobotsHostStatus = Literal["ok", "missing", "unreadable"]


@dataclass
class _HostRobots:
    status: RobotsHostStatus
    parser: RobotFileParser | None = None


class FetchRejected(Exception):
    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(reason)


@dataclass
class FetchResult:
    """url es la URL final tras redirects (evidencia)."""

    url: str
    original_url: str
    status_code: int
    raw_body: str
    text: str
    content_hash: str
    from_cache: bool
    bytes_len: int
    truncated: bool = False
    is_pdf: bool = False
    pdf_pages: int | None = None
    pdf_text_empty: bool = False
    truncated_unprocessable: bool = False


def _log_issue(
    level: int,
    message: str,
    *,
    source_id: str | None,
    url: str,
    cause: str,
    elapsed_s: float,
) -> None:
    host = urlparse(url).netloc
    text = (
        f"{message} "
        f"source_id={source_id or '—'} host={host} url={url} cause={cause} "
        f"elapsed_s={round(elapsed_s, 3)}"
    )
    logger.log(
        level,
        text,
        extra={
            "source_id": source_id or "—",
            "host": host,
            "url": url,
            "cause": cause,
            "elapsed_s": round(elapsed_s, 3),
        },
    )


def _parse_retry_after(response: httpx.Response) -> float:
    raw = response.headers.get("Retry-After", "").strip()
    if not raw:
        return 1.0
    try:
        return max(float(raw), 0.0)
    except ValueError:
        return 1.0


class PoliteFetcher:
    def __init__(
        self,
        *,
        user_agent: str,
        cache_dir: Path,
        min_interval_s: float = 2.0,
        request_timeout_s: float = REQUEST_TIMEOUT_S,
        source_budget_s: float = SOURCE_BUDGET_S,
        max_response_bytes: int = MAX_RESPONSE_BYTES,
        max_pdf_bytes: int = MAX_PDF_BYTES,
    ) -> None:
        self.user_agent = user_agent
        self.cache_dir = cache_dir
        self.min_interval_s = min_interval_s
        self.request_timeout_s = request_timeout_s
        self.source_budget_s = source_budget_s
        self.max_response_bytes = max_response_bytes
        self.max_pdf_bytes = max_pdf_bytes
        self._host_last_fetch: dict[str, float] = {}
        self._host_robots: dict[str, _HostRobots] = {}
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _request_headers(self) -> dict[str, str]:
        return {
            "User-Agent": self.user_agent,
            "Accept": "text/html, application/xhtml+xml, application/pdf, */*;q=0.8",
            "Accept-Language": "es-UY, es;q=0.9, en;q=0.8",
        }

    def _check_allowed_host(self, url: str) -> None:
        host = urlparse(url).netloc.lower()
        if host in BLOCKED_NETLOCS or host.endswith(".linkedin.com"):
            raise FetchRejected("Dominio prohibido: linkedin.com")

    def _cache_paths(self, url: str) -> tuple[Path, Path]:
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()
        return (
            self.cache_dir / f"{digest}.meta.json",
            self.cache_dir / f"{digest}.body",
        )

    def _read_cache(self, url: str) -> FetchResult | None:
        meta_path, body_path = self._cache_paths(url)
        if not meta_path.is_file() or not body_path.is_file():
            return None
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("original_url") != url and meta.get("url") != url:
            return None
        original = str(meta.get("original_url", url))
        final = str(meta.get("url", url))
        is_pdf = bool(meta.get("is_pdf", False))
        if is_pdf:
            raw_bytes = body_path.read_bytes()
            text = str(meta.get("extracted_text", ""))
            raw_body = base64.b64encode(raw_bytes).decode("ascii")
            byte_len = len(raw_bytes)
        else:
            raw = body_path.read_text(encoding="utf-8", errors="replace")
            text = html_to_text(raw)
            raw_body = raw
            byte_len = len(raw.encode("utf-8"))
        return FetchResult(
            url=final,
            original_url=original,
            status_code=int(meta.get("status_code", 200)),
            raw_body=raw_body,
            text=text,
            content_hash=meta.get("content_hash", ""),
            from_cache=True,
            bytes_len=byte_len,
            truncated=bool(meta.get("truncated", False)),
            is_pdf=is_pdf,
            pdf_pages=meta.get("pdf_pages"),
            pdf_text_empty=bool(meta.get("pdf_text_empty", False)),
            truncated_unprocessable=bool(meta.get("truncated_unprocessable", False)),
        )

    def _write_cache(self, result: FetchResult) -> None:
        meta_path, body_path = self._cache_paths(result.original_url)
        meta = {
            "url": result.url,
            "original_url": result.original_url,
            "status_code": result.status_code,
            "content_hash": result.content_hash,
            "truncated": result.truncated,
            "is_pdf": result.is_pdf,
            "pdf_pages": result.pdf_pages,
            "pdf_text_empty": result.pdf_text_empty,
            "truncated_unprocessable": result.truncated_unprocessable,
        }
        if result.is_pdf:
            meta["extracted_text"] = result.text
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        if result.is_pdf:
            raw_bytes = base64.b64decode(result.raw_body.encode("ascii"))
            body_path.write_bytes(raw_bytes)
        else:
            body_path.write_text(result.raw_body, encoding="utf-8")

    def host_robots_unreadable(self, url: str) -> bool:
        base = self._host_base(url)
        state = self._host_robots.get(base)
        return state is not None and state.status == "unreadable"

    def robots_allows(self, url: str) -> bool:
        base = self._host_base(url)
        if self.host_robots_unreadable(url):
            return False
        budget_deadline = time.monotonic() + self.source_budget_s
        self._ensure_robots(
            url,
            source_id=None,
            robots_override=False,
            override_reason=None,
            budget_deadline=budget_deadline,
        )
        state = self._host_robots.get(base)
        if state is None or state.status == "unreadable":
            return False
        if state.parser is None:
            return True
        return state.parser.can_fetch(self.user_agent, url)

    def _host_base(self, url: str) -> str:
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"

    def _ensure_robots(
        self,
        url: str,
        *,
        source_id: str | None,
        robots_override: bool,
        override_reason: str | None,
        budget_deadline: float,
    ) -> None:
        base = self._host_base(url)
        if base in self._host_robots:
            state = self._host_robots[base]
            if state.status == "unreadable" and robots_override:
                _log_issue(
                    logging.WARNING,
                    "robots_override activo pese a robots.txt ilegible",
                    source_id=source_id,
                    url=url,
                    cause=override_reason or "sin motivo",
                    elapsed_s=0.0,
                )
            return

        robots_url = f"{base}/robots.txt"
        started = time.monotonic()
        response: httpx.Response | None = None
        attempt = 0
        while attempt < 2:
            attempt += 1
            try:
                if time.monotonic() > budget_deadline:
                    raise TimeoutError("tope de tiempo por fuente")
                self._rate_limit(robots_url)
                with build_sync_client(
                    timeout=self.request_timeout_s,
                    headers=self._request_headers(),
                ) as client:
                    response = client.get(robots_url, follow_redirects=True)
            except TimeoutError:
                if attempt < 2:
                    continue
                self._host_robots[base] = _HostRobots("unreadable")
                _log_issue(
                    logging.ERROR,
                    "robots.txt ilegible; host bloqueado",
                    source_id=source_id,
                    url=robots_url,
                    cause="timeout",
                    elapsed_s=time.monotonic() - started,
                )
                return
            except httpx.TimeoutException:
                if attempt < 2:
                    continue
                self._host_robots[base] = _HostRobots("unreadable")
                _log_issue(
                    logging.ERROR,
                    "robots.txt ilegible; host bloqueado",
                    source_id=source_id,
                    url=robots_url,
                    cause="timeout",
                    elapsed_s=time.monotonic() - started,
                )
                return
            except httpx.ConnectError as exc:
                if is_tls_verification_error(exc):
                    cause = f"error de TLS: {exc}"
                    _log_issue(
                        logging.ERROR,
                        "robots.txt error TLS",
                        source_id=source_id,
                        url=robots_url,
                        cause=cause,
                        elapsed_s=time.monotonic() - started,
                    )
                    raise FetchRejected(cause) from exc
                self._host_robots[base] = _HostRobots("unreadable")
                _log_issue(
                    logging.ERROR,
                    "robots.txt ilegible; host bloqueado",
                    source_id=source_id,
                    url=robots_url,
                    cause=str(exc),
                    elapsed_s=time.monotonic() - started,
                )
                return
            except httpx.NetworkError as exc:
                self._host_robots[base] = _HostRobots("unreadable")
                _log_issue(
                    logging.ERROR,
                    "robots.txt ilegible; host bloqueado",
                    source_id=source_id,
                    url=robots_url,
                    cause=str(exc),
                    elapsed_s=time.monotonic() - started,
                )
                return

            if response.status_code == 429:
                if attempt < 2:
                    wait = _parse_retry_after(response)
                    if time.monotonic() + wait > budget_deadline:
                        self._host_robots[base] = _HostRobots("unreadable")
                        _log_issue(
                            logging.ERROR,
                            "robots.txt ilegible; host bloqueado",
                            source_id=source_id,
                            url=robots_url,
                            cause="HTTP 429 (Retry-After supera presupuesto)",
                            elapsed_s=time.monotonic() - started,
                        )
                        return
                    time.sleep(wait)
                    continue
                self._host_robots[base] = _HostRobots("unreadable")
                _log_issue(
                    logging.ERROR,
                    "robots.txt ilegible; host bloqueado",
                    source_id=source_id,
                    url=robots_url,
                    cause="HTTP 429 tras reintento",
                    elapsed_s=time.monotonic() - started,
                )
                return
            break

        if response is None:
            return

        if response.status_code >= 500:
            self._host_robots[base] = _HostRobots("unreadable")
            _log_issue(
                logging.ERROR,
                "robots.txt ilegible; host bloqueado",
                source_id=source_id,
                url=robots_url,
                cause=f"HTTP {response.status_code}",
                elapsed_s=time.monotonic() - started,
            )
            return

        if 400 <= response.status_code < 500:
            rp = RobotFileParser()
            rp.parse(ROBOTS_FALLBACK_ALLOW_ALL.splitlines())
            self._host_robots[base] = _HostRobots("missing", rp)
            _log_issue(
                logging.INFO,
                "robots.txt ausente; se asume permitido (RFC 9309)",
                source_id=source_id,
                url=robots_url,
                cause=f"HTTP {response.status_code}",
                elapsed_s=time.monotonic() - started,
            )
            return

        if not (200 <= response.status_code < 300):
            self._host_robots[base] = _HostRobots("unreadable")
            _log_issue(
                logging.ERROR,
                "robots.txt ilegible; host bloqueado",
                source_id=source_id,
                url=robots_url,
                cause=f"HTTP {response.status_code}",
                elapsed_s=time.monotonic() - started,
            )
            return

        rp = RobotFileParser()
        rp.parse(response.text.splitlines())
        self._host_robots[base] = _HostRobots("ok", rp)
        _log_issue(
            logging.INFO,
            "robots.txt leído",
            source_id=source_id,
            url=robots_url,
            cause=f"HTTP {response.status_code}",
            elapsed_s=time.monotonic() - started,
        )

    def _rate_limit(self, url: str) -> None:
        host = urlparse(url).netloc
        last = self._host_last_fetch.get(host, 0.0)
        wait = self.min_interval_s - (time.monotonic() - last)
        if wait > 0:
            time.sleep(wait)
        self._host_last_fetch[host] = time.monotonic()

    def _content_is_pdf(self, *, content_type: str, url: str) -> bool:
        if "application/pdf" in content_type.lower():
            return True
        return url.lower().split("?", 1)[0].endswith(".pdf")

    def _read_body_limited(
        self,
        response: httpx.Response,
        *,
        url: str,
    ) -> tuple[bytes, bool, int, bool]:
        content_type = response.headers.get("content-type", "")
        is_pdf = self._content_is_pdf(content_type=content_type, url=url)
        limit = self.max_pdf_bytes if is_pdf else self.max_response_bytes
        chunks: list[bytes] = []
        total = 0
        truncated = False
        for chunk in response.iter_bytes():
            if not chunk:
                continue
            remaining = limit - total
            if remaining <= 0:
                truncated = True
                break
            if len(chunk) > remaining:
                chunks.append(chunk[:remaining])
                total += remaining
                truncated = True
                break
            chunks.append(chunk)
            total += len(chunk)
        return b"".join(chunks), truncated, total, is_pdf

    def _ensure_redirect_host_allowed(
        self,
        target_url: str,
        *,
        source_id: str | None,
        robots_override: bool,
        override_reason: str | None,
        budget_deadline: float,
    ) -> None:
        self._ensure_robots(
            target_url,
            source_id=source_id,
            robots_override=robots_override,
            override_reason=override_reason,
            budget_deadline=budget_deadline,
        )
        base = self._host_base(target_url)
        state = self._host_robots.get(base)
        if state is not None and state.status == "unreadable" and not robots_override:
            raise FetchRejected("robots.txt ilegible; host bloqueado en esta corrida")
        if (
            not robots_override
            and state is not None
            and state.parser is not None
            and not state.parser.can_fetch(self.user_agent, target_url)
        ):
            raise FetchRejected(f"robots.txt bloquea la URL: {target_url}")

    def _build_fetch_result(
        self,
        *,
        final_url: str,
        original_url: str,
        status_code: int,
        raw_bytes: bytes,
        truncated: bool,
        is_pdf: bool,
    ) -> FetchResult:
        pdf_pages: int | None = None
        pdf_text_empty = False
        truncated_unprocessable = False
        if is_pdf:
            if truncated:
                text = ""
                truncated_unprocessable = True
            else:
                try:
                    text, pdf_pages = extract_pdf_text(raw_bytes)
                except Exception:
                    text = ""
                    pdf_pages = None
                pdf_text_empty = not text.strip()
            raw_body = base64.b64encode(raw_bytes).decode("ascii")
            content_hash = hashlib.sha256(raw_bytes).hexdigest()
        else:
            text = html_to_text(raw_bytes.decode("utf-8", errors="replace"))
            raw_body = raw_bytes.decode("utf-8", errors="replace")
            content_hash = hashlib.sha256(raw_bytes).hexdigest()

        return FetchResult(
            url=final_url,
            original_url=original_url,
            status_code=status_code,
            raw_body=raw_body,
            text=text,
            content_hash=content_hash,
            from_cache=False,
            bytes_len=len(raw_bytes),
            truncated=truncated,
            is_pdf=is_pdf,
            pdf_pages=pdf_pages,
            pdf_text_empty=pdf_text_empty,
            truncated_unprocessable=truncated_unprocessable,
        )

    def _perform_http(
        self,
        url: str,
        *,
        source_id: str | None,
        budget_deadline: float,
        retried: bool,
        robots_override: bool,
        override_reason: str | None,
    ) -> FetchResult:
        original_url = url
        started = time.monotonic()
        if time.monotonic() > budget_deadline:
            raise FetchRejected(
                f"timeout: tope de {self.source_budget_s:.0f}s por fuente alcanzado"
            )
        try:
            with build_sync_client(
                timeout=self.request_timeout_s,
                headers=self._request_headers(),
            ) as client:
                current_url = url
                stream_resp: httpx.Response | None = None
                for _redirects in range(MAX_REDIRECTS):
                    if time.monotonic() > budget_deadline:
                        raise FetchRejected(
                            f"timeout: tope de {self.source_budget_s:.0f}s por fuente alcanzado"
                        )
                    request = client.build_request("GET", current_url)
                    hop = client.send(request, stream=True)
                    status = hop.status_code
                    if status in REDIRECT_STATUS:
                        location = hop.headers.get("location")
                        hop.close()
                        if not location:
                            raise FetchRejected(f"HTTP {status} sin Location")
                        next_url = urljoin(current_url, location)
                        if (
                            urlparse(next_url).netloc.lower()
                            != urlparse(current_url).netloc.lower()
                        ):
                            self._ensure_redirect_host_allowed(
                                next_url,
                                source_id=source_id,
                                robots_override=robots_override,
                                override_reason=override_reason,
                                budget_deadline=budget_deadline,
                            )
                        current_url = next_url
                        continue
                    stream_resp = hop
                    break
                else:
                    raise FetchRejected("demasiados redirects")

                if stream_resp is None:
                    raise FetchRejected("redirect loop sin respuesta")
                response = stream_resp

                final_url = current_url
                status = response.status_code

                if status in (401, 403, 404):
                    cause = f"HTTP {status}"
                    _log_issue(
                        logging.ERROR,
                        "fetch rechazado",
                        source_id=source_id,
                        url=final_url,
                        cause=cause,
                        elapsed_s=time.monotonic() - started,
                    )
                    response.close()
                    raise FetchRejected(cause)

                if status == 429 or status >= 500:
                    if not retried:
                        wait = _parse_retry_after(response)
                        response.close()
                        if time.monotonic() + wait > budget_deadline:
                            raise FetchRejected(
                                "timeout: espera Retry-After supera el tope por fuente"
                            )
                        time.sleep(wait)
                        return self._perform_http(
                            url,
                            source_id=source_id,
                            budget_deadline=budget_deadline,
                            retried=True,
                            robots_override=robots_override,
                            override_reason=override_reason,
                        )
                    cause = f"HTTP {status} tras reintento"
                    _log_issue(
                        logging.ERROR,
                        "fetch rechazado",
                        source_id=source_id,
                        url=final_url,
                        cause=cause,
                        elapsed_s=time.monotonic() - started,
                    )
                    response.close()
                    raise FetchRejected(cause)

                if not (200 <= status < 300):
                    cause = f"HTTP {status}"
                    _log_issue(
                        logging.ERROR,
                        "fetch rechazado",
                        source_id=source_id,
                        url=final_url,
                        cause=cause,
                        elapsed_s=time.monotonic() - started,
                    )
                    response.close()
                    raise FetchRejected(cause)

                if url_requires_login(final_url):
                    response.close()
                    raise FetchRejected(
                        "requiere_login: URL final es página de autenticación"
                    )

                raw_bytes, truncated, byte_len, is_pdf = self._read_body_limited(
                    response,
                    url=final_url,
                )
                response.close()
        except FetchRejected:
            raise
        except httpx.TimeoutException as exc:
            _log_issue(
                logging.ERROR,
                "fetch timeout",
                source_id=source_id,
                url=url,
                cause=str(exc),
                elapsed_s=time.monotonic() - started,
            )
            raise FetchRejected(f"timeout: pedido HTTP ({exc})") from exc
        except httpx.ConnectError as exc:
            if is_tls_verification_error(exc):
                cause = f"error de TLS: {exc}"
                _log_issue(
                    logging.ERROR,
                    "fetch error TLS",
                    source_id=source_id,
                    url=url,
                    cause=cause,
                    elapsed_s=time.monotonic() - started,
                )
                raise FetchRejected(cause) from exc
            _log_issue(
                logging.ERROR,
                "fetch error de red",
                source_id=source_id,
                url=url,
                cause=str(exc),
                elapsed_s=time.monotonic() - started,
            )
            raise FetchRejected(f"error de red: {exc}") from exc
        except httpx.NetworkError as exc:
            _log_issue(
                logging.ERROR,
                "fetch error de red",
                source_id=source_id,
                url=url,
                cause=str(exc),
                elapsed_s=time.monotonic() - started,
            )
            raise FetchRejected(f"error de red: {exc}") from exc

        result = self._build_fetch_result(
            final_url=final_url,
            original_url=original_url,
            status_code=status,
            raw_bytes=raw_bytes,
            truncated=truncated,
            is_pdf=is_pdf,
        )
        logger.info(
            "fetch ok",
            extra={
                "source_id": source_id or "—",
                "host": urlparse(final_url).netloc,
                "url": final_url,
                "original_url": original_url,
                "status": status,
                "bytes": byte_len,
                "truncated": truncated,
                "is_pdf": is_pdf,
                "pdf_pages": result.pdf_pages,
                "elapsed_s": round(time.monotonic() - started, 3),
            },
        )
        return result

    def fetch(
        self,
        url: str,
        *,
        use_cache: bool = True,
        source_id: str | None = None,
        robots_override: bool = False,
        override_reason: str | None = None,
    ) -> FetchResult:
        self._check_allowed_host(url)
        started = time.monotonic()
        budget_deadline = started + self.source_budget_s

        if use_cache:
            cached = self._read_cache(url)
            if cached is not None:
                logger.info(
                    "fetch cache hit",
                    extra={
                        "source_id": source_id or "—",
                        "url": cached.url,
                        "bytes": cached.bytes_len,
                        "status": cached.status_code,
                        "elapsed_s": round(time.monotonic() - started, 3),
                    },
                )
                return cached

        self._ensure_robots(
            url,
            source_id=source_id,
            robots_override=robots_override,
            override_reason=override_reason,
            budget_deadline=budget_deadline,
        )

        base = self._host_base(url)
        state = self._host_robots.get(base)
        if state is not None and state.status == "unreadable" and not robots_override:
            cause = "robots.txt ilegible; host bloqueado en esta corrida"
            _log_issue(
                logging.ERROR,
                cause,
                source_id=source_id,
                url=url,
                cause=cause,
                elapsed_s=time.monotonic() - started,
            )
            raise FetchRejected(cause)

        if robots_override:
            _log_issue(
                logging.WARNING,
                "robots_override: descarga autorizada",
                source_id=source_id,
                url=url,
                cause=override_reason or "sin motivo",
                elapsed_s=time.monotonic() - started,
            )
        elif state is not None and state.parser is not None and not state.parser.can_fetch(
            self.user_agent, url
        ):
            cause = f"robots.txt bloquea la URL: {url}"
            _log_issue(
                logging.WARNING,
                "fetch bloqueado por robots",
                source_id=source_id,
                url=url,
                cause=cause,
                elapsed_s=time.monotonic() - started,
            )
            raise FetchRejected(cause)

        self._rate_limit(url)
        result = self._perform_http(
            url,
            source_id=source_id,
            budget_deadline=budget_deadline,
            retried=False,
            robots_override=robots_override,
            override_reason=override_reason,
        )
        if not result.truncated and not result.truncated_unprocessable:
            self._write_cache(result)
        return result