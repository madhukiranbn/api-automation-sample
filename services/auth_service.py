"""
Authentication service for token generation.
"""

from config.settings import config
from services.api_client import APIClient
from test_data.auth.login_test_data import LoginTestData


class AuthService:
    """Handles authentication APIs."""

    def __init__(self, base_url):
        self.client = APIClient(base_url=base_url)

    def generate_token(self):
        """Generate dynamic auth token."""

        payload = LoginTestData.get_valid_login_payload()
        cookies = LoginTestData.get_workstation_cookies()

        response = self.client.post(
            LoginTestData.ENDPOINT_LOGIN,
            json=payload,
            cookies=cookies,
        )

        if response.status_code != LoginTestData.STATUS_OK:
            raise AssertionError(
                f"Login API failed with status code {response.status_code}. "
                f"Response: {response.text}"
            )

        json_data = response.json()

        assert json_data["isExecuted"] is True, (
            f"Login API execution failed. Response: {json_data}"
        )

        assert json_data["data"] is not None, (
            f"Login response data is missing. Response: {json_data}"
        )

        assert json_data["data"]["token"], (
            f"Token is missing in login response. Response: {json_data}"
        )

        return json_data["data"]["token"]

    def close(self):
        """Close API client session."""
        self.client.close()