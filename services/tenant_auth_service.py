
"""
Authentication service for the Tenant Onboarding Service QA environment.

Tenant API:
    https://pickpro-tenant-onboarding-service-qa.azurewebsites.net

Tenant authentication:
    https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token

Uses dedicated TENANT_* configuration values rather than the shared
PICKPRO_* authentication settings.

Credentials and secrets must be supplied through .env/environment
variables and must never be committed to source control.
"""

import time

from config.settings import config
from services.api_client import APIClient
from utils.logger import get_logger

logger = get_logger(__name__)

_TENANT_TOKEN_ENDPOINT = "/auth-api/connect/token"


class TenantAuthService:
    """
    Handles access-token generation for Tenant Onboarding Service QA.

    Required configuration attributes:
        config.base_url_tenant_auth
        config.tenant_username
        config.tenant_password
        config.tenant_client_id
        config.tenant_client_secret
        config.tenant_scope
        config.tenant_acr_values

    Optional:
        config.tenant_wsid

    These attributes must be defined in config/settings.py.
    """

    # Cache is shared across instances of this authentication service.
    _token = None
    _token_expiry_time = 0

    def __init__(self, base_url: str = None):
        self.base_url = (
            base_url or config.base_url_tenant_auth
        ).rstrip("/")

        self.client = APIClient(base_url=self.base_url)

    def generate_token(self) -> str:
        """Generate or return a cached Tenant QA access token."""

        if self._is_token_valid():
            return self.__class__._token

        self._validate_auth_config()

        payload = {
            "grant_type": "password",
            "username": config.tenant_username,
            "password": config.tenant_password,
            "client_id": config.tenant_client_id,
            "client_secret": config.tenant_client_secret,
            "scope": config.tenant_scope,
            "wsid": config.tenant_wsid or "",
            "acr_values": config.tenant_acr_values,
        }

        # Do not log the payload: it contains credentials.
        response = self.client.post(
            _TENANT_TOKEN_ENDPOINT,
            data=payload,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        if response.status_code != 200:
            # Avoid exposing response bodies that might contain
            # authentication-related sensitive information.
            raise AssertionError(
                "Tenant Service QA token generation failed. "
                f"HTTP status: {response.status_code}. "
                f"Endpoint: {self.base_url}{_TENANT_TOKEN_ENDPOINT}"
            )

        try:
            json_data = response.json()
        except ValueError as exc:
            raise AssertionError(
                "Tenant Service QA token endpoint returned "
                "an invalid JSON response."
            ) from exc

        if not isinstance(json_data, dict):
            raise AssertionError(
                "Tenant Service QA token response must be a JSON object."
            )

        access_token = json_data.get("access_token")

        if not isinstance(access_token, str) or not access_token:
            raise AssertionError(
                "Tenant Service QA token response does not contain "
                "a valid access_token."
            )

        expires_in = json_data.get("expires_in", 3600)

        try:
            expires_in = int(expires_in)
        except (TypeError, ValueError):
            expires_in = 3600

        # Refresh slightly before the token expires.
        # Never cache an already-expired token.
        cache_lifetime = max(expires_in - 60, 0)

        self.__class__._token = access_token
        self.__class__._token_expiry_time = (
            time.time() + cache_lifetime
        )

        logger.info(
            "Tenant Service QA token generated successfully."
        )

        return access_token

    def _validate_auth_config(self) -> None:
        """Validate required Tenant-specific authentication settings."""

        required_config = {
            "TENANT_AUTH_URL": config.base_url_tenant_auth,
            "TENANT_USERNAME": config.tenant_username,
            "TENANT_PASSWORD": config.tenant_password,
            "TENANT_CLIENT_ID": config.tenant_client_id,
            "TENANT_CLIENT_SECRET": config.tenant_client_secret,
            "TENANT_SCOPE": config.tenant_scope,
            "TENANT_ACR_VALUES": config.tenant_acr_values,
        }

        missing = [
            name
            for name, value in required_config.items()
            if not isinstance(value, str) or not value.strip()
        ]

        if missing:
            raise ValueError(
                "Missing required Tenant Service QA authentication "
                f"configuration: {', '.join(missing)}"
            )

    def _is_token_valid(self) -> bool:
        """Check whether the cached access token is still valid."""

        return (
            self.__class__._token is not None
            and time.time() < self.__class__._token_expiry_time
        )

    def clear_token_cache(self) -> None:
        """Clear the cached Tenant authentication token."""

        self.__class__._token = None
        self.__class__._token_expiry_time = 0

    def close(self) -> None:
        """Close the underlying HTTP client session."""

        self.client.close()
