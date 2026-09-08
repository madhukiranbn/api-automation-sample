"""
Reusable API client for PickPro 2.0 API Automation Framework.
"""

import time
from typing import Any, Dict, Optional
from urllib.parse import (
    parse_qsl,
    urlencode,
    urlsplit,
    urlunsplit,
)

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config.settings import Config, config
from utils.logger import get_logger

logger = get_logger(__name__)


class APIClient:
    """Reusable API client with common HTTP methods."""

    _SENSITIVE_FIELDS = {
        "password",
        "client_secret",
        "access_token",
        "refresh_token",
        "id_token",
        "authorization",
        "x-api-key",
        "api_key",
        "token",
    }

    _MAX_LOG_BODY_LENGTH = 3000

    def __init__(
        self,
        base_url: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
        cfg: Optional[Config] = None,
    ):
        self.config = cfg or config

        self.base_url = (
            base_url or self.config.base_url
        ).rstrip("/")

        self.session = requests.Session()

        self.session.headers.update(
            self.config.get_headers()
        )

        if headers:
            self.session.headers.update(headers)

        retry_strategy = Retry(
            total=self.config.retry_total,
            connect=self.config.retry_total,
            read=self.config.retry_total,
            status=self.config.retry_total,
            backoff_factor=self.config.retry_backoff_factor,
            status_forcelist=[
                429,
                500,
                502,
                503,
                504,
            ],
            allowed_methods=[
                "GET",
                "HEAD",
                "OPTIONS",
            ],
            respect_retry_after_header=True,
            raise_on_status=False,
        )

        adapter = HTTPAdapter(
            max_retries=retry_strategy
        )

        self.session.mount(
            "http://",
            adapter,
        )

        self.session.mount(
            "https://",
            adapter,
        )

        logger.info(
            f"APIClient initialized with base URL: {self.base_url}"
        )

    def _build_url(
        self,
        endpoint: str,
    ) -> str:
        """Build full request URL."""

        endpoint = endpoint.strip()

        if endpoint.startswith(
            (
                "http://",
                "https://",
            )
        ):
            return endpoint

        return (
            f"{self.base_url}/"
            f"{endpoint.lstrip('/')}"
        )

    def _mask_sensitive_data(
        self,
        value: Any,
    ) -> Any:
        """Recursively mask sensitive values before logging."""

        if isinstance(value, dict):
            return {
                key: (
                    "***MASKED***"
                    if str(key).lower()
                    in self._SENSITIVE_FIELDS
                    else self._mask_sensitive_data(item)
                )
                for key, item in value.items()
            }

        if isinstance(value, list):
            return [
                self._mask_sensitive_data(item)
                for item in value
            ]

        if isinstance(value, tuple):
            return tuple(
                self._mask_sensitive_data(item)
                for item in value
            )

        return value

    def _sanitize_url(
        self,
        url: str,
    ) -> str:
        """Mask sensitive query parameters before logging."""

        try:
            parsed = urlsplit(url)

            query_items = parse_qsl(
                parsed.query,
                keep_blank_values=True,
            )

            safe_query = []

            for key, value in query_items:
                if (
                    key.lower()
                    in self._SENSITIVE_FIELDS
                ):
                    safe_query.append(
                        (
                            key,
                            "***MASKED***",
                        )
                    )
                else:
                    safe_query.append(
                        (
                            key,
                            value,
                        )
                    )

            return urlunsplit(
                (
                    parsed.scheme,
                    parsed.netloc,
                    parsed.path,
                    urlencode(safe_query),
                    parsed.fragment,
                )
            )

        except Exception:
            return url

    def _truncate_log_value(
        self,
        value: Any,
    ) -> str:
        """Limit large values written to logs."""

        text = str(value)

        if (
            len(text)
            <= self._MAX_LOG_BODY_LENGTH
        ):
            return text

        return (
            text[
                : self._MAX_LOG_BODY_LENGTH
            ]
            + "... [TRUNCATED]"
        )

    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs,
    ) -> requests.Response:
        """Execute HTTP request with safe logging."""

        method = method.upper()

        url = self._build_url(
            endpoint
        )

        headers = kwargs.pop(
            "headers",
            None,
        ) or {}

        timeout = kwargs.pop(
            "timeout",
            self.config.get_timeout(),
        )

        request_headers = {
            **dict(
                self.session.headers
            ),
            **headers,
        }

        safe_headers = {
            key: (
                "***MASKED***"
                if key.lower()
                in self._SENSITIVE_FIELDS
                else value
            )
            for key, value
            in request_headers.items()
        }

        logger.info(
            f"{method} Request | "
            f"URL: {self._sanitize_url(url)}"
        )

        logger.info(
            f"Request Headers: {safe_headers}"
        )

        params = kwargs.get(
            "params"
        )

        if params:
            logger.info(
                "Request Params: "
                f"{self._mask_sensitive_data(params)}"
            )

        payload = None

        if (
            kwargs.get("json")
            is not None
        ):
            payload = kwargs.get(
                "json"
            )

        elif (
            kwargs.get("data")
            is not None
        ):
            payload = kwargs.get(
                "data"
            )

        if payload is not None:
            safe_payload = (
                self._mask_sensitive_data(
                    payload
                )
            )

            logger.info(
                "Request Payload: "
                f"{self._truncate_log_value(safe_payload)}"
            )

        start_time = time.time()

        try:
            response = (
                self.session.request(
                    method=method,
                    url=url,
                    headers=request_headers,
                    timeout=timeout,
                    **kwargs,
                )
            )

            duration = (
                time.time()
                - start_time
            )

            logger.info(
                "Response | "
                f"Status Code: {response.status_code} | "
                f"URL: {self._sanitize_url(response.url)} | "
                f"Duration: {duration:.3f}s"
            )

            try:
                response_data = (
                    response.json()
                )

                safe_response = (
                    self._mask_sensitive_data(
                        response_data
                    )
                )

                logger.info(
                    "Response Body: "
                    f"{self._truncate_log_value(safe_response)}"
                )

            except ValueError:
                logger.info(
                    "Response Text: "
                    f"{self._truncate_log_value(response.text)}"
                )

            return response

        except (
            requests.exceptions.RequestException
        ) as error:
            duration = (
                time.time()
                - start_time
            )

            logger.error(
                f"{method} request failed "
                f"after {duration:.3f}s | "
                f"URL: {self._sanitize_url(url)} | "
                f"Error: {error}"
            )

            raise

    def get(
        self,
        endpoint: str,
        params: Optional[
            Dict[str, Any]
        ] = None,
        **kwargs,
    ) -> requests.Response:
        """Execute GET request."""

        return self._make_request(
            method="GET",
            endpoint=endpoint,
            params=params,
            **kwargs,
        )

    def post(
        self,
        endpoint: str,
        json: Optional[
            Dict[str, Any]
        ] = None,
        data: Optional[Any] = None,
        **kwargs,
    ) -> requests.Response:
        """Execute POST request."""

        return self._make_request(
            method="POST",
            endpoint=endpoint,
            json=json,
            data=data,
            **kwargs,
        )

    def put(
        self,
        endpoint: str,
        json: Optional[
            Dict[str, Any]
        ] = None,
        data: Optional[Any] = None,
        **kwargs,
    ) -> requests.Response:
        """Execute PUT request."""

        return self._make_request(
            method="PUT",
            endpoint=endpoint,
            json=json,
            data=data,
            **kwargs,
        )

    def patch(
        self,
        endpoint: str,
        json: Optional[
            Dict[str, Any]
        ] = None,
        data: Optional[Any] = None,
        **kwargs,
    ) -> requests.Response:
        """Execute PATCH request."""

        return self._make_request(
            method="PATCH",
            endpoint=endpoint,
            json=json,
            data=data,
            **kwargs,
        )

    def delete(
        self,
        endpoint: str,
        **kwargs,
    ) -> requests.Response:
        """Execute DELETE request."""

        return self._make_request(
            method="DELETE",
            endpoint=endpoint,
            **kwargs,
        )

    def set_auth_token(
        self,
        token: str,
        token_type: str = "Bearer",
    ) -> None:
        """Update authorization token."""

        if not token:
            raise ValueError(
                "Authorization token cannot be empty."
            )

        self.session.headers.update(
            {
                "Authorization": (
                    f"{token_type} {token}"
                )
            }
        )

        logger.info(
            "Authorization token updated"
        )

    def set_api_key(
        self,
        api_key: str,
        header_name: str = "X-API-Key",
    ) -> None:
        """Update API key."""

        if not api_key:
            raise ValueError(
                "API key cannot be empty."
            )

        self.session.headers.update(
            {
                header_name: api_key,
            }
        )

        logger.info(
            f"API key updated in header: {header_name}"
        )

    def update_headers(
        self,
        headers: Dict[str, str],
    ) -> None:
        """Update session headers."""

        if not headers:
            return

        self.session.headers.update(
            headers
        )

        logger.info(
            f"Headers updated: {list(headers.keys())}"
        )

    def close(
        self,
    ) -> None:
        """Close API session."""

        self.session.close()

        logger.info(
            "API client session closed"
        )