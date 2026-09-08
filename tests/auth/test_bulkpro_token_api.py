"""
Test cases for BulkPro Token API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.bulkpro_auth_service import BulkProAuthService
from test_data.auth.bulkpro_token_test_data import BulkProTokenTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_auth_client() -> APIClient:
    """Create BulkPro Auth API client."""
    client = APIClient(
        base_url=config.bulkpro_auth_url,
    )

    yield client

    client.close()


class TestBulkProTokenAPI:
    """Tests for POST /connect/token."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_generate_bulkpro_token_returns_success(
        self,
        bulkpro_auth_client,
        performance_threshold_standard,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_valid_token_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTokenTestData.STATUS_OK,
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
    def test_bulkpro_token_response_structure(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_valid_token_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTokenTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "access_token" in json_data
        assert "token_type" in json_data
        assert "expires_in" in json_data
        assert "id_token" in json_data

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_auth_service_generates_token(
        self,
    ):
        auth_service = BulkProAuthService()

        try:
            token = auth_service.generate_token()

            assert token is not None
            assert isinstance(token, str)
            assert len(token) > 0

        finally:
            auth_service.close()

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_token_with_invalid_password_returns_error(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_invalid_password_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTokenTestData.STATUS_BAD_REQUEST,
                BulkProTokenTestData.STATUS_UNAUTHORIZED,
                BulkProTokenTestData.STATUS_FORBIDDEN,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_token_with_invalid_username_returns_error(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_invalid_username_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTokenTestData.STATUS_BAD_REQUEST,
                BulkProTokenTestData.STATUS_UNAUTHORIZED,
                BulkProTokenTestData.STATUS_FORBIDDEN,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_token_with_missing_wsid_returns_error(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_missing_wsid_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTokenTestData.STATUS_BAD_REQUEST,
                BulkProTokenTestData.STATUS_UNAUTHORIZED,
                BulkProTokenTestData.STATUS_FORBIDDEN,
                BulkProTokenTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulkpro_token_with_invalid_client_returns_error(
        self,
        bulkpro_auth_client,
    ):
        response = bulkpro_auth_client.post(
            BulkProTokenTestData.ENDPOINT,
            data=BulkProTokenTestData.get_invalid_client_payload(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkProTokenTestData.STATUS_BAD_REQUEST,
                BulkProTokenTestData.STATUS_UNAUTHORIZED,
                BulkProTokenTestData.STATUS_FORBIDDEN,
            ],
        )