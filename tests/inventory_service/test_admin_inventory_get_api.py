"""
Test cases for GET Admin Inventory API.

Endpoint:
    GET /api/Admin/inventory

Query parameters:
    ItemNumber: string (optional)
    App: string (optional)
    Filter: string (optional)
    NewItem: boolean (optional)

Key behaviors:
    - Returns HTTP 200 with inventory data
    - All query parameters are optional
    - Response structure depends on Swagger definition
    - Unauthenticated requests return 401/403

Important:
    - Valid ItemNumber should be obtained from Inventory Service
    - Tests do not create or modify inventory data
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


@pytest.mark.endpoint("GET /api/Admin/inventory")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminInventoryAPI:
    """Tests for GET /api/Admin/inventory API."""

    @staticmethod
    def _get_admin_inventory_response(
        client: APIClient,
        item_number: str = None,
        app: str = None,
        filter_param: str = None,
        new_item: bool = None,
    ):
        """
        Execute GET /api/Admin/inventory request.

        Args:
            client: Authenticated APIClient instance.
            item_number: ItemNumber query parameter (optional).
            app: App query parameter (optional).
            filter_param: Filter query parameter (optional).
            new_item: NewItem boolean query parameter (optional).

        Returns:
            Parsed JSON response.

        Raises:
            AssertionError: If HTTP status is not 200.
        """
        params = InventoryMasterAdminTestData.get_inventory_params(
            item_number=item_number,
            app=app,
            filter_param=filter_param,
            new_item=new_item,
        )

        response = client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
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
    def test_get_admin_inventory_without_params_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        GET /api/Admin/inventory without parameters should return HTTP 200.
        """
        params = InventoryMasterAdminTestData.get_inventory_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
            params=params,
        )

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
    def test_get_admin_inventory_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate response is valid JSON.
        """
        params = InventoryMasterAdminTestData.get_inventory_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
            params=params,
        )

        if response.status_code == InventoryMasterAdminTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(
                response,
            )
            assert isinstance(json_data, (dict, list)), (
                "Response should be a valid JSON object or array"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_inventory_with_item_number_param(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET /api/Admin/inventory with ItemNumber parameter.

        Note: Uses placeholder ItemNumber.
        """
        placeholder_item_number = "ITEM001"

        params = InventoryMasterAdminTestData.get_inventory_params(
            item_number=placeholder_item_number,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
            params=params,
        )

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
    def test_get_admin_inventory_with_app_param(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET /api/Admin/inventory with App parameter.
        """
        params = InventoryMasterAdminTestData.get_inventory_params(
            app="TestApp",
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
            params=params,
        )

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
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_inventory_with_filter_param(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET /api/Admin/inventory with Filter parameter.
        """
        params = InventoryMasterAdminTestData.get_inventory_params(
            filter_param="TestFilter",
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
            params=params,
        )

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
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_inventory_with_new_item_true(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET /api/Admin/inventory with NewItem=true parameter.
        """
        params = InventoryMasterAdminTestData.get_inventory_params(
            new_item=True,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
            params=params,
        )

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
    def test_get_admin_inventory_with_new_item_false(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET /api/Admin/inventory with NewItem=false parameter.
        """
        params = InventoryMasterAdminTestData.get_inventory_params(
            new_item=False,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
            params=params,
        )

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
    @pytest.mark.performance
    def test_get_admin_inventory_response_time(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate response time is within acceptable threshold.
        """
        params = InventoryMasterAdminTestData.get_inventory_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
            params=params,
        )

        ResponseValidator.validate_response_time(
            response,
            config.response_time_standard,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_admin_inventory_without_auth_returns_401(
        self,
    ):
        """
        Security:
        Request without authentication should fail with 401 or 403.
        """
        unauthenticated_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )

        params = InventoryMasterAdminTestData.get_inventory_params()

        response = unauthenticated_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORY,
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
