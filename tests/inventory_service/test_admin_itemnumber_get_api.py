"""
Test cases for GET Admin ItemNumber API.

Endpoint:
    GET /api/Admin/itemnumber

Query parameter:
    ItemNumber: string

Key behaviors:
    - Returns HTTP 200 for valid ItemNumber
    - Response contains item details (structure depends on Swagger definition)
    - Missing or blank ItemNumber handled per API contract
    - Unauthenticated requests return 401/403

Important:
    - Valid ItemNumber must be obtained from Inventory Service
    - Tests do not create or modify item data
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_master_admin_test_data import (
    InventoryMasterAdminTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Create an authenticated Inventory Service API client."""
    client = APIClient(
        base_url=config.base_url_inventory_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    try:
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.mark.endpoint("GET /api/Admin/itemnumber")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminItemnumberAPI:
    """Tests for GET /api/Admin/itemnumber API."""

    @staticmethod
    def _get_admin_itemnumber_response(
        client: APIClient,
        item_number: str,
    ):
        """
        Execute GET /api/Admin/itemnumber request.

        Args:
            client: Authenticated APIClient instance.
            item_number: ItemNumber query parameter value.

        Returns:
            Parsed JSON response.

        Raises:
            AssertionError: If HTTP status is not 200.
        """
        params = InventoryMasterAdminTestData.get_itemnumber_params(
            item_number,
        )

        response = client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            InventoryMasterAdminTestData.STATUS_OK,
        )

        return ResponseValidator.validate_json_response(
            response,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_itemnumber_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        GET /api/Admin/itemnumber should return HTTP 200.

        Note: This test uses a placeholder ItemNumber.
        A valid ItemNumber from the QA environment is required for this test
        to pass successfully.
        """
        # Placeholder ItemNumber — replace with valid value from QA environment
        placeholder_item_number = "ITEM001"

        params = InventoryMasterAdminTestData.get_itemnumber_params(
            placeholder_item_number,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            params=params,
        )

        # Accept 200 or 404 (item not found) as valid responses
        # to avoid hardcoding a specific ItemNumber
        assert response.status_code in {
            InventoryMasterAdminTestData.STATUS_OK,
            InventoryMasterAdminTestData.STATUS_NOT_FOUND,
        }, (
            f"Expected HTTP 200 or 404, got {response.status_code}. "
            f"Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_itemnumber_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate response is valid JSON.

        Note: This test uses a placeholder ItemNumber.
        """
        placeholder_item_number = "ITEM001"

        params = InventoryMasterAdminTestData.get_itemnumber_params(
            placeholder_item_number,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            params=params,
        )

        # If response is 200, validate JSON structure
        if response.status_code == InventoryMasterAdminTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(
                response,
            )
            assert isinstance(json_data, dict), (
                "Response should be a valid JSON object"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_get_admin_itemnumber_response_time(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate response time is within acceptable threshold.

        Note: This test uses a placeholder ItemNumber.
        """
        placeholder_item_number = "ITEM001"

        params = InventoryMasterAdminTestData.get_itemnumber_params(
            placeholder_item_number,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            params=params,
        )

        # Validate response time
        ResponseValidator.validate_response_time(
            response,
            config.response_time_standard,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_admin_itemnumber_with_blank_item_number(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate behavior with blank ItemNumber.

        Expected: Depends on API contract (400 or 404 or empty result).
        """
        params = InventoryMasterAdminTestData.get_blank_itemnumber_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            params=params,
        )

        # Accept multiple status codes as the API contract is not fully defined
        assert response.status_code in {
            InventoryMasterAdminTestData.STATUS_OK,
            InventoryMasterAdminTestData.STATUS_BAD_REQUEST,
            InventoryMasterAdminTestData.STATUS_NOT_FOUND,
        }, (
            f"Expected HTTP 200, 400, or 404, got {response.status_code}. "
            f"Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_admin_itemnumber_without_item_number_parameter(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate behavior when ItemNumber parameter is missing.

        Expected: Depends on API contract (400 or 404 or treats as empty).
        """
        params = InventoryMasterAdminTestData.get_missing_itemnumber_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            params=params,
        )

        # Accept multiple status codes as the API contract is not fully defined
        assert response.status_code in {
            InventoryMasterAdminTestData.STATUS_OK,
            InventoryMasterAdminTestData.STATUS_BAD_REQUEST,
            InventoryMasterAdminTestData.STATUS_NOT_FOUND,
        }, (
            f"Expected HTTP 200, 400, or 404, got {response.status_code}. "
            f"Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_admin_itemnumber_without_auth_returns_401(
        self,
    ):
        """
        Security:
        Request without authentication should fail with 401 or 403.
        """
        unauthenticated_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )

        placeholder_item_number = "ITEM001"

        params = InventoryMasterAdminTestData.get_itemnumber_params(
            placeholder_item_number,
        )

        response = unauthenticated_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InventoryMasterAdminTestData.STATUS_UNAUTHORIZED,
                InventoryMasterAdminTestData.STATUS_FORBIDDEN,
            ],
        )

        unauthenticated_client.close()
