"""
Authentication service for PickPro token generation.

Used by PickPro QA services such as Settings, Order, Inventory,
and BulkPro where the standard PickPro authentication flow applies.

Authentication payload and workstation context are provided by
PickProTokenTestData.

Access tokens are cached and must never be logged.
"""

import time

from services.api_client import APIClient
from test_data.auth.pickpro_token_test_data import (
    PickProTokenTestData,
)
from utils.logger import get_logger


logger = get_logger(__name__)


class AuthService:
    """Handles PickPro token generation with caching."""

    _token = None
    _token_expiry_time = 0

    def __init__(self, base_url: str):
        if not base_url:
            raise ValueError(
                "Authentication base URL cannot be empty."
            )

        self.base_url = base_url.rstrip("/")
        self.client = APIClient(
            base_url=self.base_url
        )

    def generate_token(self) -> str:
        """Generate or return a cached PickPro access token."""

        if self._is_token_valid():
            return self.__class__._token

        payload = (
            PickProTokenTestData
            .get_valid_token_payload()
        )

        cookies = (
            PickProTokenTestData
            .get_workstation_cookies()
        )

        response = self.client.post(
            PickProTokenTestData.ENDPOINT,
            data=payload,
            cookies=cookies,
            headers={
                "Content-Type":
                    "application/x-www-form-urlencoded",
                "Accept":
                    "application/json",
            },
        )

        if (
            response.status_code
            != PickProTokenTestData.STATUS_OK
        ):
            raise AssertionError(
                "Token API failed with status code "
                f"{response.status_code}. "
                "Authentication response body is not "
                "included to avoid exposing sensitive data."
            )

        try:
            json_data = response.json()
        except ValueError as error:
            raise AssertionError(
                "Token API returned a non-JSON response."
            ) from error

        access_token = json_data.get(
            "access_token"
        )

        if not access_token:
            raise AssertionError(
                "Token API response does not contain "
                "a valid access_token. "
                f"Response keys: {list(json_data.keys())}"
            )

        expires_in = json_data.get(
            "expires_in",
            3600,
        )

        try:
            expires_in = int(expires_in)
        except (TypeError, ValueError):
            expires_in = 3600

        self.__class__._token = access_token

        # Keep a small buffer so the token is refreshed
        # before its actual expiry time.
        self.__class__._token_expiry_time = (
            time.time()
            + max(expires_in - 60, 0)
        )

        logger.info(
            "PickPro access token generated successfully"
        )

        return self.__class__._token

    def _is_token_valid(self) -> bool:
        """Check whether the cached token is still valid."""

        return (
            self.__class__._token is not None
            and time.time()
            < self.__class__._token_expiry_time
        )

    def clear_token_cache(self) -> None:
        """Clear the cached authentication token."""

        self.__class__._token = None
        self.__class__._token_expiry_time = 0

    def close(self) -> None:
        """Close the underlying API client."""

        self.client.close()