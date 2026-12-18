import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Optional
from urllib.parse import urlencode

import requests


DEFAULT_TIMEOUT = 30
DEFAULT_MAX_RETRIES = 3
DEFAULT_RETRY_DELAY_SECONDS = 2
DEFAULT_MAX_RATE_LIMIT_WAIT_SECONDS = 60
DEFAULT_ACCEPT_LANGUAGE = "uk"


class ApiError(Exception):
    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        url: str = "",
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.url = url


class ApiAuthError(ApiError):
    pass


class ApiBlockedError(ApiError):
    pass


class ApiRateLimitError(ApiError):
    pass


@dataclass
class APIClient:
    """Credentials for an external API. HTTP clients extend BaseApiClient."""

    token: str
    secret: Optional[str] = None


@dataclass
class BaseApiClient(APIClient):
    """
    JSON HTTP client with Bearer auth, retry, and 429 Retry-After handling.

    Subclasses set base_url and expose domain methods (list_projects, …).
    """

    base_url: str = ""
    timeout: int = DEFAULT_TIMEOUT
    max_retries: int = DEFAULT_MAX_RETRIES
    retry_delay_seconds: int = DEFAULT_RETRY_DELAY_SECONDS
    max_rate_limit_wait_seconds: int = DEFAULT_MAX_RATE_LIMIT_WAIT_SECONDS
    accept_language: str = DEFAULT_ACCEPT_LANGUAGE

    _session: requests.Session = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._session = requests.Session()
        headers = {
            "Accept": "application/json",
            "Accept-Language": self.accept_language,
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        self._session.headers.update(headers)

    def get(self, path: str, *, params: dict[str, Any] | None = None) -> Any:
        return self.request("GET", path, params=params)

    def post(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
    ) -> Any:
        return self.request("POST", path, params=params, json=json)

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
    ) -> Any:
        if not self.token:
            raise ApiAuthError("API token is empty")

        url = self._build_url(path, params)
        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = self._session.request(
                    method=method.upper(),
                    url=url,
                    json=json,
                    timeout=self.timeout,
                )
            except requests.RequestException as error:
                last_error = error
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay_seconds)
                    continue
                raise ApiError(str(error), url=url) from error

            status = response.status_code
            if status == 401:
                raise ApiAuthError(
                    self._describe(response),
                    status_code=status,
                    url=str(response.url),
                )
            if status == 403:
                raise ApiBlockedError(
                    self._describe(response),
                    status_code=status,
                    url=str(response.url),
                )
            if status == 429:
                wait_for = self._rate_limit_wait_seconds(response)
                last_error = ApiRateLimitError(
                    self._describe(response),
                    status_code=status,
                    url=str(response.url),
                )
                if attempt < self.max_retries and wait_for is not None:
                    time.sleep(wait_for)
                    continue
                raise last_error
            if status >= 500:
                last_error = ApiError(
                    self._describe(response),
                    status_code=status,
                    url=str(response.url),
                )
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay_seconds)
                    continue
                raise last_error
            if status >= 400:
                raise ApiError(
                    self._describe(response),
                    status_code=status,
                    url=str(response.url),
                )
            if not response.content:
                return None
            try:
                return response.json()
            except ValueError as error:
                raise ApiError(
                    f"Non-JSON response | {self._describe(response)}",
                    status_code=status,
                    url=str(response.url),
                ) from error

        raise ApiError(str(last_error) if last_error else f"Failed to request {url}", url=url)

    def _build_url(self, path: str, params: dict[str, Any] | None) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            url = path
        else:
            url = f"{self.base_url.rstrip('/')}/{path.lstrip('/')}"
        if not params:
            return url
        query = urlencode(params, doseq=True, safe="[]")
        separator = "&" if "?" in url else "?"
        return f"{url}{separator}{query}"

    def _rate_limit_wait_seconds(self, response: requests.Response) -> float | None:
        """Seconds to wait after 429, capped. None = do not retry."""
        wait_for = self._parse_retry_after(response.headers.get("Retry-After"))
        if wait_for is None:
            wait_for = float(self.retry_delay_seconds)
        if wait_for > self.max_rate_limit_wait_seconds:
            return None
        return max(wait_for, 0.0)

    @staticmethod
    def _parse_retry_after(value: str | None) -> float | None:
        if not value:
            return None
        stripped = value.strip()
        try:
            return float(stripped)
        except ValueError:
            pass
        try:
            retry_at = parsedate_to_datetime(stripped)
        except (TypeError, ValueError, IndexError):
            return None
        if retry_at.tzinfo is None:
            retry_at = retry_at.replace(tzinfo=timezone.utc)
        return (retry_at - datetime.now(timezone.utc)).total_seconds()

    @staticmethod
    def _describe(response: requests.Response) -> str:
        parts = [f"HTTP {response.status_code}", str(response.url)]
        remaining = response.headers.get("X-Ratelimit-Remaining")
        limit = response.headers.get("X-Ratelimit-Limit")
        retry_after = response.headers.get("Retry-After")
        if limit is not None:
            parts.append(f"rate-limit={limit}")
        if remaining is not None:
            parts.append(f"rate-remaining={remaining}")
        if retry_after:
            parts.append(f"retry-after={retry_after}")
        snippet = " ".join((response.text or "").split())[:200]
        if snippet:
            parts.append(snippet)
        return " | ".join(parts)


@dataclass
class APIClients:
    Binance: str = "Binance"
    FreelanceHunt: str = "FreelanceHunt"


API_CLIENTS = APIClients()
