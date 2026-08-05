"""
Reusable API client for PickPro 2.0 API Automation Framework.
"""

import time
from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config.settings import Config, config
from utils.logger import get_logger

logger = get_logger(__name__)


class APIClient:
    """Reusable API client with common HTTP methods."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
        cfg: Optional[Config] = None,
    ):
        self.config = cfg or config
        self.base_url = (base_url or self.config.base_url).rstrip("/")

        self.session = requests.Session()
        self.session.headers.update(self.config.get_headers())

        if headers:
            self.session.headers.update(headers)

        retry_strategy = Retry(
            total=self.config.retry_total,
            backoff_factor=self.config.retry_backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "HEAD", "OPTIONS"],
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        logger.info(f"APIClient initialized with base URL: {self.base_url}")

    def _build_url(self, endpoint: str) -> str:
        """Build full request URL."""
        if endpoint.startswith("http"):
            return endpoint

        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs,
    ) -> requests.Response:
        """Execute HTTP request with logging."""

        url = self._build_url(endpoint)

        headers = kwargs.pop("headers", {})
        timeout = kwargs.pop("timeout", self.config.get_timeout())

        request_headers = {
            **dict(self.session.headers),
            **headers,
        }

        payload = kwargs.get("json") or kwargs.get("data")

        logger.info(f"{method.upper()} Request | URL: {url}")

        safe_headers = {
            key: value
            for key, value in request_headers.items()
            if key.lower() not in ["authorization", "x-api-key", "cookie"]
        }

        logger.info(f"Request Headers: {safe_headers}")

        if kwargs.get("params"):
            logger.info(f"Request Params: {kwargs.get('params')}")

        if payload is not None:
            if isinstance(payload, dict):
                sensitive_fields = {
                    "password",
                    "client_secret",
                    "access_token",
                    "refresh_token",
                    "id_token",
                }

                safe_payload = {
                    key: (
                        "***MASKED***"
                        if key.lower() in sensitive_fields
                        else value
                    )
                    for key, value in payload.items()
                }

                logger.info(f"Request Payload: {safe_payload}")
            else:
                logger.info("Request payload provided")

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
                f"Response | Status Code: {response.status_code} | "
                f"URL: {response.url} | Duration: {duration:.3f}s"
            )

            try:
                response_data = response.json()

                if isinstance(response_data, dict):
                    sensitive_fields = {
                        "access_token",
                        "refresh_token",
                        "id_token",
                    }

                    safe_response = {
                        key: (
                            "***MASKED***"
                            if key.lower() in sensitive_fields
                            else value
                        )
                        for key, value in response_data.items()
                    }

                    logger.info(f"Response Body: {safe_response}")
                else:
                    logger.info(f"Response Body: {response_data}")

            except ValueError:
                logger.info(f"Response Text: {response.text}")

            return response

        except requests.exceptions.RequestException as error:
            duration = time.time() - start_time

            logger.error(
                f"{method.upper()} request failed after "
                f"{duration:.3f}s | Error: {str(error)}"
            )

            raise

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

    def set_auth_token(
        self,
        token: str,
        token_type: str = "Bearer",
    ) -> None:
        """Update authorization token."""
        self.session.headers.update(
            {
                "Authorization": f"{token_type} {token}",
            }
        )

        logger.info("Authorization token updated")

    def set_api_key(
        self,
        api_key: str,
        header_name: str = "X-API-Key",
    ) -> None:
        """Update API key."""
        self.session.headers.update(
            {
                header_name: api_key,
            }
        )

        logger.info(f"API key updated in header: {header_name}")

    def update_headers(
        self,
        headers: Dict[str, str],
    ) -> None:
        """Update session headers."""
        self.session.headers.update(headers)

        logger.info(f"Headers updated: {list(headers.keys())}")

    def close(self) -> None:
        """Close API session."""
        self.session.close()

        logger.info("API client session closed")