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

        if config.workstation_id:
            self.client.session.cookies.set(
                "WorkstationId",
                config.workstation_id,
            )

        if config.ws_name:
            self.client.session.cookies.set(
                "WSName",
                config.ws_name,
            )

        payload = {
            "username": config.username,
            "password": config.password,
        }

        response = self.client.post(
            LoginTestData.ENDPOINT_LOGIN,
            json=payload,
        )

        if response.status_code != LoginTestData.STATUS_OK:
            raise AssertionError(
                f"Login API failed with status code {response.status_code}. "
                f"Response: {response.text}"
            )

        json_data = response.json()

        assert json_data["isExecuted"] is True, "Login API execution failed."
        assert json_data["data"]["token"], "Token is missing in login response."

        return json_data["data"]["token"]

    def close(self):
        """Close API client session."""
        self.client.close()