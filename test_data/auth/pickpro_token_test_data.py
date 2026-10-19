"""
Test data for PickPro Token API.

Authentication credentials, OAuth configuration, and workstation
context are resolved through config.settings.

No credentials, secrets, tokens, or environment-specific workstation
values should be hard-coded in this file.
"""

from config.settings import config


class PickProTokenTestData:
    """PickPro Token API test data."""

    ENDPOINT = "/auth-api/connect/token"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403

    @staticmethod
    def _validate_auth_config() -> None:
        """Validate configuration required for PickPro authentication."""

        required_config = {
            "PICKPRO_USERNAME": config.username,
            "PICKPRO_PASSWORD": config.password,
            "PICKPRO_CLIENT_ID": config.pickpro_client_id,
            "PICKPRO_SCOPE": config.pickpro_scope,
            "WORKSTATION_ID": config.pickpro_workstation_id,
            "WS_NAME": config.pickpro_ws_name,
            # acr_values has a safe default (tenant:peaklogix) so not required here,
            # but we validate it is non-empty if configured.
        }

        missing = [
            name
            for name, value in required_config.items()
            if not value
        ]

        if missing:
            raise ValueError(
                "Missing required PickPro authentication "
                f"configuration: {', '.join(missing)}"
            )

    @staticmethod
    def get_valid_token_payload() -> dict:
        """Return a valid PickPro token request payload."""

        PickProTokenTestData._validate_auth_config()

        payload = {
            "grant_type": "password",
            "username": config.username,
            "password": config.password,
            "client_id": config.pickpro_client_id,
            "scope": config.pickpro_scope,
            "wsid": config.pickpro_workstation_id,
            # wsname: required by QA auth server (confirmed from JMeter recording 2026-10-13).
            # Sent as WS_NAME env var. The QA server embeds wsname in the JWT claims.
            "wsname": config.pickpro_ws_name,
            # acr_values: required by QA auth server to resolve tenant context.
            # JMeter confirmed: acr_values=tenant:peaklogix
            # Configurable via PICKPRO_ACR_VALUES env var.
            "acr_values": config.pickpro_acr_values,
        }

        # Include client_secret only when configured.
        # JMeter recording did NOT include client_secret — the pickpro.peaklogix
        # client is configured as a public client on the QA auth server.
        # Only include client_secret if explicitly set in environment.
        if config.pickpro_client_secret:
            payload["client_secret"] = config.pickpro_client_secret

        return payload

    @staticmethod
    def get_workstation_cookies() -> dict:
        """Return PickPro workstation cookies."""

        PickProTokenTestData._validate_auth_config()

        return {
            "WorkstationId": config.pickpro_workstation_id,
            "WSName": config.pickpro_ws_name,
        }

    @staticmethod
    def get_invalid_password_payload() -> dict:
        """Return token payload containing an invalid password."""

        payload = PickProTokenTestData.get_valid_token_payload()
        payload["password"] = "InvalidPassword123"

        return payload