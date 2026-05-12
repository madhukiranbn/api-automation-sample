"""
Test cases for Login API.
"""

import pytest

from services.api_client import APIClient
from test_data.auth.login_test_data import LoginTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def auth_client():
    """Authentication API client."""

    client = APIClient(
        base_url="https://pickpro-frontend-dev.azurewebsites.net"
    )

    yield client
    client.close()


class TestLoginAPI:
    """Tests for POST /api/users/login."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    def test_login_returns_success(
        self,
        auth_client,
        performance_threshold_standard,
    ):
        payload = LoginTestData.get_valid_login_payload()

        response = auth_client.post(
            LoginTestData.ENDPOINT_LOGIN,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            LoginTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response
        )

        assert json_data["isExecuted"] is True
        assert json_data["data"]["token"] is not None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    def test_login_with_invalid_credentials_returns_error(
        self,
        auth_client,
    ):
        payload = LoginTestData.get_invalid_login_payload()

        response = auth_client.post(
            LoginTestData.ENDPOINT_LOGIN,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                LoginTestData.STATUS_UNAUTHORIZED,
                LoginTestData.STATUS_BAD_REQUEST,
            ],
        )