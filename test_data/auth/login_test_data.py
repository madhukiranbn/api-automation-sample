"""
Test data for Login API.
"""

from config.settings import config


class LoginTestData:
    """Login API test data."""

    ENDPOINT_LOGIN = "/api/users/login"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_INTERNAL_SERVER_ERROR = 500

    INVALID_USERNAME = "invalid_user"
    INVALID_PASSWORD = "invalid_password"

    @staticmethod
    def get_valid_login_payload() -> dict:
        return {
            "username": config.username,
            "password": config.password,
        }

    @staticmethod
    def get_invalid_login_payload() -> dict:
        return {
            "username": LoginTestData.INVALID_USERNAME,
            "password": LoginTestData.INVALID_PASSWORD,
        }

    @staticmethod
    def get_workstation_cookies() -> dict:
        return {
            "WorkstationId": config.workstation_id,
            "WSName": config.ws_name,
        }