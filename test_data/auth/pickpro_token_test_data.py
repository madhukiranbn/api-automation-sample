"""
Test data for PickPro Token API.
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
    def get_valid_token_payload() -> dict:
        return {
            "grant_type": "password",
            "username": config.username,
            "password": config.password,
            "client_id": config.pickpro_client_id,
            "client_secret": config.pickpro_client_secret,
            "scope": config.pickpro_scope,
            "wsid": config.pickpro_workstation_id,
        }

    @staticmethod
    def get_workstation_cookies() -> dict:
        return {
            "WorkstationId": config.pickpro_workstation_id,
            "WSName": config.ws_name,
        }


    @staticmethod
    def get_invalid_password_payload() -> dict:
        payload = PickProTokenTestData.get_valid_token_payload()
        payload["password"] = "InvalidPassword123"
        return payload