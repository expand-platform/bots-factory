import random
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from curl_cffi.requests import Session


DEFAULT_IMPERSONATE = "chrome"
DEFAULT_ACCEPT_LANGUAGE = "uk-UA,uk;q=0.9,ru;q=0.8,en-US;q=0.7,en;q=0.6"
DEFAULT_REQUEST_TIMEOUT = 30
DEFAULT_MAX_RETRIES = 3
DEFAULT_RETRY_DELAY_SECONDS = 2
DEFAULT_MIN_REQUEST_INTERVAL_SECONDS = 2.0
DEFAULT_REQUEST_INTERVAL_JITTER_SECONDS = 1.0


class ParserError(Exception):
    pass


class ParserBlockedError(ParserError):
    pass


@dataclass
class BaseParser(ABC):
    """
    HTTP session + retry wrapper for site scrapers.

    Uses curl_cffi Chrome impersonation so Cloudflare TLS/JS checks
    do not immediately 403 the session. Subclasses implement ensure_session().
    """

    impersonate: str = DEFAULT_IMPERSONATE
    request_timeout: int = DEFAULT_REQUEST_TIMEOUT
    max_retries: int = DEFAULT_MAX_RETRIES
    retry_delay_seconds: int = DEFAULT_RETRY_DELAY_SECONDS
    min_request_interval_seconds: float = DEFAULT_MIN_REQUEST_INTERVAL_SECONDS
    request_interval_jitter_seconds: float = DEFAULT_REQUEST_INTERVAL_JITTER_SECONDS

    _session: Session = field(init=False)
    _last_request_at: float = field(default=0.0, init=False)

    def __post_init__(self) -> None:
        self._session = Session(impersonate=self.impersonate)
        self._session.headers.update({"Accept-Language": DEFAULT_ACCEPT_LANGUAGE})

    @abstractmethod
    def ensure_session(self) -> None:
        """Login or refresh session before fetch."""

    def _throttle(self) -> None:
        """Wait so consecutive requests are not sent back-to-back."""
        if self.min_request_interval_seconds <= 0:
            return

        elapsed = time.monotonic() - self._last_request_at
        wait_for = self.min_request_interval_seconds - elapsed
        if self.request_interval_jitter_seconds > 0:
            wait_for += random.uniform(0, self.request_interval_jitter_seconds)
        if wait_for > 0 and self._last_request_at > 0:
            time.sleep(wait_for)

    def _mark_request(self) -> None:
        self._last_request_at = time.monotonic()

    def request_page(
        self,
        url: str,
        *,
        method: str = "GET",
        headers: dict | None = None,
        data: dict | None = None,
        allow_forbidden: bool = False,
    ):
        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = self._session.get(
                    url,
                    headers=headers,
                    data=data,
                    timeout=self.request_timeout,
                )
                self._mark_request()
                if response.status_code == 403:
                    if allow_forbidden:
                        return response
                    raise ParserBlockedError(self.describe_response(response))
                if response.status_code >= 400:
                    raise ParserError(self.describe_response(response))
                return response
            except ParserBlockedError:
                raise
            except ParserError:
                raise
            except Exception as error:
                last_error = error
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay_seconds)

        raise ParserError(str(last_error) if last_error else f"Failed to fetch {url}")

    def fetch_page(
        self,
        url: str,
        *,
        headers: dict | None = None,
        allow_forbidden: bool = False,
    ) -> str:
        return self.request_page(
            url,
            headers=headers,
            allow_forbidden=allow_forbidden,
        ).text

    def describe_response(self, response) -> str:
        text = response.text or ""
        parts = [f"HTTP {response.status_code}", str(response.url)]
        server = response.headers.get("Server") or response.headers.get("server")
        cf_ray = response.headers.get("CF-RAY") or response.headers.get("cf-ray")
        if server:
            parts.append(f"server={server}")
        if cf_ray:
            parts.append(f"cf-ray={cf_ray}")
        if self.is_blocked_html(text):
            parts.append("Cloudflare JS challenge (Just a moment)")
        title = self._html_title(text)
        if title:
            parts.append(f"title={title}")
        return " | ".join(parts)

    @staticmethod
    def _html_title(html: str) -> str:
        lowered = html.lower()
        start = lowered.find("<title>")
        end = lowered.find("</title>")
        if start == -1 or end == -1 or end <= start:
            return ""
        return " ".join(html[start + 7 : end].split())[:80]

    @staticmethod
    def is_blocked_html(html: str) -> bool:
        """True only for a Cloudflare interstitial, not a normal site page."""
        title = BaseParser._html_title(html).lower()
        if "just a moment" in title:
            return True
        lowered = html.lower()
        return (
            "enable javascript and cookies to continue" in lowered
            and "cf-chl-opt" in lowered
        )
