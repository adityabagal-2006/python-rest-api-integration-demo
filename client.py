"""HTTP client for the public DummyJSON products API."""

from __future__ import annotations

import logging
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

LOGGER = logging.getLogger(__name__)
DEFAULT_BASE_URL = "https://dummyjson.com"


class ApiClientError(RuntimeError):
    """Raised when an API response cannot be used safely."""


class ProductApiClient:
    """Fetch product records from a paginated REST API.

    The demo uses a public endpoint and therefore does not implement
    authentication. A real integration must follow the target API's auth rules.
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout_seconds: float = 15,
        session: requests.Session | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.session = session or self._build_session()

    @staticmethod
    def _build_session() -> requests.Session:
        retry_policy = Retry(
            total=4,
            connect=4,
            read=4,
            status=4,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
            respect_retry_after_header=True,
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry_policy)
        session = requests.Session()
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        session.headers.update({"Accept": "application/json"})
        return session

    def fetch_products_page(self, *, limit: int, skip: int) -> dict[str, Any]:
        """Fetch one page and validate the minimum response structure."""
        if limit <= 0 or skip < 0:
            raise ValueError("limit must be positive and skip cannot be negative")

        url = f"{self.base_url}/products"
        LOGGER.info("Requesting products page: limit=%s skip=%s", limit, skip)

        try:
            response = self.session.get(
                url,
                params={"limit": limit, "skip": skip},
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise ApiClientError(f"HTTP request failed: {exc}") from exc
        except ValueError as exc:
            raise ApiClientError("API returned invalid JSON") from exc

        if not isinstance(payload, dict):
            raise ApiClientError("API response must be a JSON object")
        if not isinstance(payload.get("products"), list):
            raise ApiClientError("API response is missing a products list")
        if not isinstance(payload.get("total"), int):
            raise ApiClientError("API response is missing an integer total")

        return payload
