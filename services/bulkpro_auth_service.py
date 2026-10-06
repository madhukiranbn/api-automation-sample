"""
BulkPro Auth Service.

Generates and caches BulkPro OAuth access token.
"""

import time

from config.settings import config
from services.api_client import APIClient


class BulkProAuthService:
    """Service for generating and caching BulkPro access token."""

    # The BulkPro auth server is served through the PickPro Frontend QA / BFF.
    # The OpenIddict token endpoint is mounted at /auth-api/connect/token on that host.
    # Using /connect/token directly returns nginx 405 Not Allowed.
    TOKEN_ENDPOINT = "/auth-api/connect/token"

    _access_token = None
    _token_expiry_time = 0

    def __init__(self):
        self.client = APIClient(
            base_url=config.bulkpro_auth_url,
        )

    def generate_token(self) -> str:
        """
        Generate or return cached BulkPro access token.

        Returns:
            str: Access token
        """

        if self._is_token_valid():
            return self._access_token

        payload = {
            "grant_type": "password",
            "client_id": config.bulkpro_client_id,
            "client_secret": config.bulkpro_client_secret,
            "username": config.bulkpro_username,
            "password": config.bulkpro_password,
            "scope": config.bulkpro_scope,
            "wsid": config.bulkpro_wsid,
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
        }

        response = self.client.post(
            self.TOKEN_ENDPOINT,
            data=payload,
            headers=headers,
        )

        response.raise_for_status()

        json_response = response.json()

        if "access_token" not in json_response:
            raise Exception(
                f"Access Token not found. Response: {json_response}"
            )

        expires_in = json_response.get("expires_in", 3599)

        self.__class__._access_token = json_response["access_token"]

        # Keep 60 seconds buffer before actual expiry
        self.__class__._token_expiry_time = time.time() + int(expires_in) - 60

        return self.__class__._access_token

    def _is_token_valid(self) -> bool:
        """Check whether cached token is still valid."""
        return (
            self.__class__._access_token is not None
            and time.time() < self.__class__._token_expiry_time
        )

    def get_auth_headers(self) -> dict:
        """Return BulkPro authorization headers."""
        token = self.generate_token()

        return {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    def clear_token_cache(self):
        """Clear cached token manually, if required."""
        self.__class__._access_token = None
        self.__class__._token_expiry_time = 0

    def close(self):
        self.client.close()