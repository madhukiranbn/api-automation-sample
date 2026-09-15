"""
Authentication service for the Tenant Onboarding Service QA environment.

Tenant Onboarding Service QA APIs are hosted at:
    https://pickpro-tenant-onboarding-service-qa.azurewebsites.net

Authentication is performed through the PickPro Frontend QA/BFF:
    https://peaklogix-logixpro-qa.azurewebsites.net/auth-api/connect/token

This is the same authentication flow used by PickPro Settings, Order, and
Inventory services. The generated access token is used as a Bearer token for
all Tenant Onboarding Service API requests that require authentication.

NOTE: The validate-code endpoint (POST /api/tenants/validate-code) has
[AllowAnonymous] in the controller and does NOT require a Bearer token.
See CONTRACT_DRIFT CD-001 in api-coverage/catalog/tenant-enriched.md.

Environment-specific credentials must be supplied through environment
variables / .env and must not be committed to source control.
"""

import time

from config.settings import config
from services.api_client import APIClient
from utils.logger import get_logger

logger = get_logger(__name__)


# NOTE_PP: Token endpoint path on the QA Frontend/BFF auth server.
# This is the same endpoint used by other PickPro QA services.
_TENANT_TOKEN_ENDPOINT = "/auth-api/connect/token"


class TenantAuthService:
    """
    Handles token generation for Tenant Onboarding Service QA APIs.

    Uses the PickPro QA Frontend/BFF as the auth server - the same
    auth flow as Settings, Order, and Inventory services.

    Credentials are read from environment variables:
        PICKPRO_USERNAME, PICKPRO_PASSWORD
        PICKPRO_CLIENT_ID, PICKPRO_CLIENT_SECRET, PICKPRO_SCOPE
        WORKSTATION_ID, WS_NAME
    """

    _token = None
    _token_expiry_time = 0

    def __init__(self, base_url: str = None):
        self.base_url = (
            base_url or config.base_url_tenant_auth
        ).rstrip("/")

        self.client = APIClient(base_url=self.base_url)

    def generate_token(self) -> str:
        """Generate or return a cached Tenant Service QA access token."""

        if self._is_token_valid():
            return self.__class__._token

        self._validate_auth_config()

        payload = {
            "grant_type": "password",
            "username": config.username,
            "password": config.password,
            "client_id": config.pickpro_client_id,
            "client_secret": config.pickpro_client_secret,
            "scope": config.pickpro_scope,
            "wsid": config.workstation_id,
            "wsname": config.ws_name,
        }

        response = self.client.post(
            _TENANT_TOKEN_ENDPOINT,
            data=payload,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        if response.status_code != 200:
            raise AssertionError(
                f"Tenant Service QA token API failed with status code "
                f"{response.status_code}. "
                f"URL: {self.base_url}{_TENANT_TOKEN_ENDPOINT}. "
                f"Response: {response.text[:500]}"
            )

        json_data = response.json()
        access_token = json_data.get("access_token")

        if not access_token:
            raise AssertionError(
                "Tenant Service QA token API response does not contain "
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
            "Tenant Service QA token generated successfully"
        )

        return self.__class__._token

    def _validate_auth_config(self) -> None:
        """Validate required Tenant authentication configuration."""

        required_config = {
            "PICKPRO_USERNAME": config.username,
            "PICKPRO_PASSWORD": config.password,
            "PICKPRO_CLIENT_ID": config.pickpro_client_id,
            "PICKPRO_CLIENT_SECRET": config.pickpro_client_secret,
            "PICKPRO_SCOPE": config.pickpro_scope,
            "WORKSTATION_ID": config.workstation_id,
            "WS_NAME": config.ws_name,
        }

        missing = [
            name
            for name, value in required_config.items()
            if not value
        ]

        if missing:
            raise ValueError(
                "Missing required Tenant Service QA authentication "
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
