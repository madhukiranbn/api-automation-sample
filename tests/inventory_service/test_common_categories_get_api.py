"""
Test cases for GET Common Categories API.
GET /api/common/categories

Base URL: config.base_url_inventory_qa

Contract (observed live response): legacy execution envelope
  { data: [ {category, subCategory} ], responseMessage, isExecuted, statusCode, messages }
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.common_lookups_test_data import (
    InventoryCommonLookupsTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Create an authenticated Inventory Service API client with a fresh token."""
    client = APIClient(base_url=config.base_url_inventory_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.mark.endpoint("GET /api/common/categories")
@pytest.mark.service("InventoryCommon")
class TestGetCommonCategoriesAPI:
    """Tests for GET /api/common/categories."""

    ENDPOINT = InventoryCommonLookupsTestData.ENDPOINT_CATEGORIES

    @classmethod
    def _get_response(cls, client: APIClient) -> dict:
        """Call the endpoint, assert HTTP 200, and return the parsed JSON body."""
        response = client.get(cls.ENDPOINT)
        ResponseValidator.validate_status_code(
            response, InventoryCommonLookupsTestData.STATUS_OK
        )
        return ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_common_categories_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with isExecuted=True within the threshold."""
        response = inventory_client.get(self.ENDPOINT)
        ResponseValidator.validate_status_code(
            response, InventoryCommonLookupsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, "Expected isExecuted=True"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_common_categories_response_structure(self, inventory_client):
        """S: legacy envelope present and data is a list of {category, subCategory}."""
        json_data = self._get_response(inventory_client)
        for field in InventoryCommonLookupsTestData.ENVELOPE_FIELDS:
            assert field in json_data, f"Missing envelope field '{field}'"
        assert isinstance(json_data["data"], list), "Expected data to be a list"
        for index, item in enumerate(json_data["data"]):
            for field in InventoryCommonLookupsTestData.CATEGORY_ITEM_FIELDS:
                assert field in item, (
                    f"Category item at index {index} missing field '{field}'"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_common_categories_without_auth_returns_401(self):
        """A: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(self.ENDPOINT)
            ResponseValidator.validate_status_code(
                response,
                [
                    InventoryCommonLookupsTestData.STATUS_UNAUTHORIZED,
                    InventoryCommonLookupsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
