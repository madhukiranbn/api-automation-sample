
"""
Reusable API client for PickPro 2.0 API Automation Framework.

Supports:
- Standard API automation
- Dynamic authentication
- HTTP retries
- Secure request/response logging
- Optional OWASP ZAP proxy integration

OWASP ZAP is disabled by default and is enabled only
when USE_ZAP=true in the QA environment.
"""

import time
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import urlsplit, urlunsplit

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
        "proxy-authorization",
        "x-api-key",
        "api_key",
        "x-auth-token",
        "token",
        "cookie",
        "set-cookie",
        "username",
        "client_id",
        "wsid",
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

        # Configure ZAP centrally for every APIClient.
        self._configure_zap_proxy()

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
            "APIClient initialized with base URL: "
            f"{self._sanitize_url(self.base_url)}"
        )

    # ========================================================
    # OWASP ZAP Configuration
    # ========================================================

    def _configure_zap_proxy(self) -> None:
        """
        Configure OWASP ZAP only for QA security testing.

        Normal automation remains unchanged when USE_ZAP
        is disabled.
        """

        if not getattr(self.config, "use_zap", False):
            return

        if self.config.environment.lower() != "qa":
            raise ValueError(
                "OWASP ZAP is permitted only in QA."
            )

        ca_bundle = getattr(
            self.config,
            "zap_ca_bundle",
            None,
        )

        if not ca_bundle:
            raise ValueError(
                "ZAP_CA_BUNDLE must be configured "
                "when USE_ZAP=true."
            )

        ca_path = Path(ca_bundle)

        if not ca_path.is_file():
            raise ValueError(
                f"ZAP CA certificate not found: {ca_path}"
            )

        zap_address = getattr(
            self.config,
            "zap_address",
            None,
        )

        if not zap_address:
            raise ValueError(
                "ZAP_ADDRESS must be configured."
            )

        parsed_proxy = urlsplit(zap_address)

        if (
            parsed_proxy.scheme not in ("http", "https")
            or not parsed_proxy.hostname
        ):
            raise ValueError(
                "ZAP_ADDRESS must be a valid proxy URL."
            )

        self.session.proxies.update({
            "http": zap_address,
            "https": zap_address,
        })

        # Trust the exported ZAP root CA certificate.
        self.session.verify = str(ca_path)

        # Prevent environmental proxy overrides.
        self.session.trust_env = False

        logger.info(
            "OWASP ZAP proxy enabled for QA security testing."
        )

    # ========================================================
    # URL Handling
    # ========================================================

    def _build_url(
        self,
        endpoint: str,
    ) -> str:
        """Build full API request URL."""

        endpoint = endpoint.strip()

        if endpoint.startswith(
            ("http://", "https://")
        ):
            return endpoint

        return (
            f"{self.base_url}/"
            f"{endpoint.lstrip('/')}"
        )

    def _sanitize_url(
        self,
        url: str,
    ) -> str:
        """
        Remove query parameters, fragments and URL credentials
        from logged URLs.
        """

        try:
            parsed = urlsplit(str(url))

            hostname = parsed.hostname or ""

            if ":" in hostname:
                hostname = f"[{hostname}]"

            netloc = hostname

            if parsed.port:
                netloc += f":{parsed.port}"

            return urlunsplit((
                parsed.scheme,
                netloc,
                parsed.path,
                "",
                "",
            ))

        except Exception:
            return "[REDACTED URL]"

    # ========================================================
    # Sensitive Data Masking
    # ========================================================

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

    def _truncate_log_value(
        self,
        value: Any,
    ) -> str:
        """Limit large logged values."""

        text = str(value)

        if len(text) <= self._MAX_LOG_BODY_LENGTH:
            return text

        return (
            text[:self._MAX_LOG_BODY_LENGTH]
            + "... [TRUNCATED]"
        )

    # ========================================================
    # HTTP Request Execution
    # ========================================================

    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs,
    ) -> requests.Response:
        """Execute an API request with safe logging."""

        method = method.upper()

        url = self._build_url(endpoint)

        headers = kwargs.pop(
            "headers",
            None,
        ) or {}

        timeout = kwargs.pop(
            "timeout",
            self.config.get_timeout(),
        )

        request_headers = {
            **dict(self.session.headers),
            **headers,
        }

        zap_enabled = getattr(
            self.config,
            "use_zap",
            False,
        )

        # Ensure requests cannot override the security proxy.
        if zap_enabled:
            if "proxies" in kwargs or "verify" in kwargs:
                raise ValueError(
                    "Per-request proxy or TLS overrides "
                    "are not allowed during ZAP testing."
                )

        logger.info(
            f"{method} Request | "
            f"URL: {self._sanitize_url(url)}"
        )

        # Log header names, not potentially sensitive values.
        logger.info(
            "Request Header Names: "
            f"{list(request_headers.keys())}"
        )

        # Avoid logging query parameter values.
        if kwargs.get("params"):
            logger.info(
                "Request Params: [REDACTED]"
            )

        # Avoid logging credentials or arbitrary request bodies.
        if (
            kwargs.get("json") is not None
            or kwargs.get("data") is not None
            or kwargs.get("files") is not None
        ):
            logger.info(
                "Request Payload: [REDACTED]"
            )

        start_time = time.time()

        try:
            response = self.session.request(
                method=method,
                url=url,
                headers=request_headers,
                timeout=timeout,
                **kwargs,
            )

            duration = time.time() - start_time

            logger.info(
                "Response | "
                f"Status Code: {response.status_code} | "
                f"URL: {self._sanitize_url(response.url)} | "
                f"Duration: {duration:.3f}s"
            )

            # Do not log arbitrary response bodies.
            # OAuth responses can contain authentication tokens.
            logger.info(
                "Response Body: [REDACTED]"
            )

            return response

        except requests.exceptions.RequestException:
            duration = time.time() - start_time

            logger.error(
                f"{method} request failed "
                f"after {duration:.3f}s | "
                f"URL: {self._sanitize_url(url)} | "
                "RequestException raised; details suppressed."
            )

            raise

    # ========================================================
    # Common HTTP Methods
    # ========================================================

    def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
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
        json: Optional[Dict[str, Any]] = None,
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
        json: Optional[Dict[str, Any]] = None,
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
        json: Optional[Dict[str, Any]] = None,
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

    # ========================================================
    # Authentication Methods
    # ========================================================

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

        self.session.headers.update({
            "Authorization": f"{token_type} {token}"
        })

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

        self.session.headers.update({
            header_name: api_key,
        })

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

        self.session.headers.update(headers)

        logger.info(
            f"Headers updated: {list(headers.keys())}"
        )

    # ========================================================
    # Session Cleanup
    # ========================================================

    def close(self) -> None:
        """Close API session."""

        self.session.close()

        logger.info(
            "API client session closed"
        )
