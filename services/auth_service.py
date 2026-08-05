"""
Authentication service for PickPro token generation.
"""

import time

from services.api_client import APIClient
from test_data.auth.pickpro_token_test_data import (
    PickProTokenTestData,
)


class AuthService:
    """Handles PickPro token generation with caching."""

    _token = None
    _token_expiry_time = 0

    def __init__(self, base_url):
        self.client = APIClient(base_url=base_url)

    def generate_token(self):
        """Generate or return a cached PickPro access token."""

        if self._is_token_valid():
            return self.__class__._token

        payload = PickProTokenTestData.get_valid_token_payload()
        cookies = PickProTokenTestData.get_workstation_cookies()

        response = self.client.post(
            PickProTokenTestData.ENDPOINT,
            data=payload,
            cookies=cookies,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        if response.status_code != PickProTokenTestData.STATUS_OK:
            raise AssertionError(
                f"Token API failed with status code "
                f"{response.status_code}. Response: {response.text}"
            )

        json_data = response.json()

        access_token = json_data.get("access_token")

        if not access_token:
            raise AssertionError(
                "Token API response does not contain a valid access_token. "
                f"Response: {json_data}"
            )

        expires_in = json_data.get("expires_in", 3600)

        self.__class__._token = access_token

        # Keep a small buffer so the token is refreshed before expiry.
        self.__class__._token_expiry_time = (
            time.time() + max(expires_in - 60, 0)
        )

        return self.__class__._token

    def _is_token_valid(self):
        """Check whether the cached token is still valid."""

        return (
            self.__class__._token is not None
            and time.time() < self.__class__._token_expiry_time
        )

    def clear_token_cache(self):
        """Clear the cached authentication token."""

        self.__class__._token = None
        self.__class__._token_expiry_time = 0

    def close(self):
        """Close the underlying API client."""

        self.client.close()