"""
Test cases for Login API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from test_data.auth.login_test_data import LoginTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def auth_client():
    """Authentication API client."""

    client = APIClient(
        base_url=config.base_url_frontend_qa,
    )

    yield client

    client.close()


class TestLoginAPI:
    """Tests for POST /api/users/login."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_login_returns_success(
        self,
        auth_client,
        performance_threshold_standard,
    ):
        payload = LoginTestData.get_valid_login_payload()

        response = auth_client.post(
            LoginTestData.ENDPOINT_LOGIN,
            json=payload,
            cookies=LoginTestData.get_workstation_cookies(),
        )

        ResponseValidator.validate_status_code(
            response,
            LoginTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["isExecuted"] is True
        assert json_data["data"]["token"] is not None
        assert json_data["responseMessage"] == "Successfully Logged In"

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    @pytest.mark.validation
    def test_login_with_invalid_credentials_returns_error(
        self,
        auth_client,
    ):
        """N: POST /api/users/login with invalid credentials returns 400.

        CONTRACT_CLARIFICATION (2026-09-16): The deployed API returns HTTP 400
        (not 200 with isExecuted=False) when credentials are invalid.
        The response body still contains the legacy envelope with
        isExecuted=False and responseMessage='Invalid Username or Password'.
        """
        payload = LoginTestData.get_invalid_login_payload()

        response = auth_client.post(
            LoginTestData.ENDPOINT_LOGIN,
            json=payload,
            cookies=LoginTestData.get_workstation_cookies(),
        )

        # Deployed API returns 400 for invalid credentials (not 200 with isExecuted=False).
        ResponseValidator.validate_status_code(
            response,
            LoginTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["isExecuted"] is False
        assert json_data["data"] is None
        assert json_data["responseMessage"] == "Invalid Username or Password"
