"""
Test data for BulkPro Token API.
"""

from config.settings import config


class BulkProTokenTestData:
    """BulkPro Token API test data."""

    # BulkPro auth is served through the PickPro Frontend QA / BFF.
    # The OpenIddict token endpoint is at /auth-api/connect/token on that host.
    # /connect/token directly returns nginx 405 Not Allowed.
    ENDPOINT = "/auth-api/connect/token"

    # Expected Status Codes
    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_INTERNAL_SERVER_ERROR = 500

    @staticmethod
    def get_valid_token_payload() -> dict:
        """
        Return valid form-urlencoded payload
        used for BulkPro token generation.
        """
        return {
            "grant_type": "password",
            "client_id": config.bulkpro_client_id,
            "client_secret": config.bulkpro_client_secret,
            "username": config.bulkpro_username,
            "password": config.bulkpro_password,
            "scope": config.bulkpro_scope,
            "wsid": config.bulkpro_wsid,
        }

    @staticmethod
    def get_invalid_password_payload() -> dict:
        """Invalid password."""
        payload = BulkProTokenTestData.get_valid_token_payload()
        payload["password"] = "InvalidPassword123"
        return payload

    @staticmethod
    def get_invalid_username_payload() -> dict:
        """Invalid username."""
        payload = BulkProTokenTestData.get_valid_token_payload()
        payload["username"] = "invalid_user"
        return payload

    @staticmethod
    def get_missing_wsid_payload() -> dict:
        """Payload without WSID."""
        payload = BulkProTokenTestData.get_valid_token_payload()
        payload.pop("wsid", None)
        return payload

    @staticmethod
    def get_invalid_client_payload() -> dict:
        """Invalid client credentials."""
        payload = BulkProTokenTestData.get_valid_token_payload()
        payload["client_id"] = "invalid-client"
        payload["client_secret"] = "invalid-secret"
        return payload