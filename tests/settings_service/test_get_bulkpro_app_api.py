"""
Test cases for GET BulkPro App API.
GET /api/settings/bulkpro/App

Base URL: config.base_url_bulkpro_qa
  (https://bulkpro-frontend-qa.azurewebsites.net/settings-api)

Returns all BulkPro app entries for the authenticated tenant.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.bulkpro_test_data import BulkProTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_client() -> APIClient:
    """
    Create BulkPro Settings API client with dynamic auth token.

    The BulkPro Settings API (proxied via bulkpro-frontend-qa.azurewebsites.net/settings-api)
    accepts the same PickPro JWT token generated from the PickPro frontend login.
    Token is generated via config.base_url_frontend_qa (PickPro login endpoint).
    """
    client = APIClient(base_url=config.base_url_bulkpro_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestGetBulkProAppAPI:
    """Tests for GET /api/settings/bulkpro/App."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    def test_get_bulkpro_app_returns_200(
        self,
        bulkpro_client,
        performance_threshold_standard,
    ):
        """Positive: GET BulkPro App list returns 200 with valid structure."""
        response = bulkpro_client.get(
            BulkProTestData.ENDPOINT_BULKPRO_APP,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    def test_get_bulkpro_app_response_structure(
        self,
        bulkpro_client,
    ):
        """Positive: Validate top-level response structure."""
        response = bulkpro_client.get(
            BulkProTestData.ENDPOINT_BULKPRO_APP,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkProTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.get
    def test_get_bulkpro_app_data_is_list(
        self,
        bulkpro_client,
    ):
        """Positive: data field is a list (read-only list of app entries)."""
        response = bulkpro_client.get(
            BulkProTestData.ENDPOINT_BULKPRO_APP,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data["data"], list), (
            "Expected data to be a list of BulkPro app entries"
        )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_bulkpro_app_items_have_expected_fields(
        self,
        bulkpro_client,
    ):
        """Positive: Each item in the list has all expected fields."""
        response = bulkpro_client.get(
            BulkProTestData.ENDPOINT_BULKPRO_APP,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]
        assert isinstance(items, list)

        if len(items) > 0:
            first_item = items[0]
            for field in BulkProTestData.EXPECTED_APP_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected field '{field}' not found in BulkPro app item"
                )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_bulkpro_app_items_data_types(
        self,
        bulkpro_client,
    ):
        """Positive: Validate data types of key fields in each app entry."""
        response = bulkpro_client.get(
            BulkProTestData.ENDPOINT_BULKPRO_APP,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]

        for item in items:
            assert isinstance(item["id"], str), "id should be a string (UUID)"
            assert isinstance(item["appId"], int), "appId should be an integer"
            assert isinstance(item["appName"], str), "appName should be a string"
            assert isinstance(item["isActive"], bool), "isActive should be a boolean"
            assert isinstance(item["sessionTimeoutMinutes"], int), (
                "sessionTimeoutMinutes should be an integer"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    def test_get_bulkpro_app_without_auth_returns_401(self):
        """Security: No Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                BulkProTestData.ENDPOINT_BULKPRO_APP,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    BulkProTestData.STATUS_UNAUTHORIZED,
                    BulkProTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
