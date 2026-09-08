"""
Authentication service for the Core Service DEV environment.

Core Service DEV APIs are hosted at:
    https://pickpro-core-service-dev.azurewebsites.net

Authentication is performed through the PickPro Frontend DEV/BFF:
    https://pickpro-frontend-dev.azurewebsites.net/auth-api/connect/token

The generated access token is then used as a Bearer token for
Event and Employee Core Service API requests.

Environment-specific credentials and workstation values must be supplied
through environment variables / .env and must not be committed to source
control.
"""

import time

from config.settings import config
from services.api_client import APIClient
from utils.logger import get_logger

logger = get_logger(__name__)


# Token endpoint exposed through the DEV Frontend/BFF
_CORE_SERVICE_TOKEN_ENDPOINT = "/auth-api/connect/token"


class CoreServiceAuthService:
    """Handles token generation for Event/Employee Core Service DEV APIs."""

    _token = None
    _token_expiry_time = 0

    def __init__(self, base_url: str = None):
        self.base_url = (
            base_url or config.base_url_core_service_auth
        ).rstrip("/")

        self.client = APIClient(base_url=self.base_url)

    def generate_token(self) -> str:
        """Generate or return a cached Core Service DEV access token."""

        if self._is_token_valid():
            return self.__class__._token

        self._validate_auth_config()

        payload = {
            "grant_type": "password",
            "username": config.username,
            "password": config.password,
            "client_id": config.core_service_client_id,
            "scope": config.core_service_scope,
            "wsid": config.core_service_wsid,
            "wsname": config.core_service_wsname,
        }

        response = self.client.post(
            _CORE_SERVICE_TOKEN_ENDPOINT,
            data=payload,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        if response.status_code != 200:
            raise AssertionError(
                f"Core Service DEV token API failed with status code "
                f"{response.status_code}. "
                f"URL: {self.base_url}{_CORE_SERVICE_TOKEN_ENDPOINT}. "
                f"Response: {response.text[:500]}"
            )

        json_data = response.json()
        access_token = json_data.get("access_token")

        if not access_token:
            raise AssertionError(
                "Core Service DEV token API response does not contain "
                f"access_token. Response keys: {list(json_data.keys())}"
            )

        expires_in = json_data.get("expires_in", 3600)

        try:
            expires_in = int(expires_in)
        except (TypeError, ValueError):
            expires_in = 3600

        self.__class__._token = access_token
        self.__class__._token_expiry_time = (
            time.time() + max(expires_in - 60, 0)
        )

        logger.info(
            "Core Service DEV token generated successfully"
        )

        return self.__class__._token

    def _validate_auth_config(self) -> None:
        """Validate required Core Service authentication configuration."""

        required_config = {
            "PICKPRO_USERNAME": config.username,
            "PICKPRO_PASSWORD": config.password,
            "CORE_SERVICE_CLIENT_ID": config.core_service_client_id,
            "CORE_SERVICE_SCOPE": config.core_service_scope,
            "CORE_SERVICE_WSID": config.core_service_wsid,
            "CORE_SERVICE_WSNAME": config.core_service_wsname,
        }

        missing = [
            name
            for name, value in required_config.items()
            if not value
        ]

        if missing:
            raise ValueError(
                "Missing required Core Service DEV authentication "
                f"configuration: {', '.join(missing)}"
            )

    def _is_token_valid(self) -> bool:
        """Check whether the cached token is still valid."""

        return (
            self.__class__._token is not None
            and time.time() < self.__class__._token_expiry_time
        )

    def clear_token_cache(self) -> None:
        """Clear the cached authentication token."""

        self.__class__._token = None
        self.__class__._token_expiry_time = 0

    def close(self) -> None:
        """Close the underlying API client."""

        self.client.close()