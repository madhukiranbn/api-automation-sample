"""
Test data for Login API.
"""


class LoginTestData:
    """Login API test data."""

    ENDPOINT_LOGIN = "/api/users/login"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401

    INVALID_USERNAME = "invalid_user"
    INVALID_PASSWORD = "invalid_password"

    @staticmethod
    def get_invalid_login_payload() -> dict:
        return {
            "username": LoginTestData.INVALID_USERNAME,
            "password": LoginTestData.INVALID_PASSWORD,
        }