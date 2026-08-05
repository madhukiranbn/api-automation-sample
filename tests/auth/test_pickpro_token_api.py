"""
Test cases for PickPro Token API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from test_data.auth.pickpro_token_test_data import PickProTokenTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def pickpro_token_client() -> APIClient:
    """Create PickPro auth client."""
    client = APIClient(base_url=config.pickpro_auth_url)

    yield client

    client.close()


class TestPickProTokenAPI:
    """Tests for POST /connect/token."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_generate_pickpro_token_returns_success(
        self,
        pickpro_token_client,
        performance_threshold_standard,
    ):
        response = pickpro_token_client.post(
            PickProTokenTestData.ENDPOINT,
            data=PickProTokenTestData.get_valid_token_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            PickProTokenTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "access_token" in json_data
        assert json_data["access_token"]
        assert json_data["token_type"] == "Bearer"
        assert json_data["expires_in"] > 0

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_pickpro_token_response_structure(
        self,
        pickpro_token_client,
    ):
        response = pickpro_token_client.post(
            PickProTokenTestData.ENDPOINT,
            data=PickProTokenTestData.get_valid_token_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            PickProTokenTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "access_token" in json_data
        assert "token_type" in json_data
        assert "expires_in" in json_data
        assert "id_token" in json_data
        assert json_data["token_type"] == "Bearer"

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_pickpro_token_with_invalid_password_returns_error(
        self,
        pickpro_token_client,
    ):
        response = pickpro_token_client.post(
            PickProTokenTestData.ENDPOINT,
            data=PickProTokenTestData.get_invalid_password_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PickProTokenTestData.STATUS_BAD_REQUEST,
                PickProTokenTestData.STATUS_UNAUTHORIZED,
                PickProTokenTestData.STATUS_FORBIDDEN,
            ],
        )