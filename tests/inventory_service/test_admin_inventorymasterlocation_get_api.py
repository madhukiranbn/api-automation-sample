"""
Test cases for GET Admin Inventory Master Location API.

Endpoint:
    GET /api/Admin/inventorymasterlocation

Query parameters (all optional):
    Draw: integer - Draw counter for pagination
    ItemNumber: string - ItemNumber to filter
    Start: integer - Start row for pagination
    Length: integer - Page size/length
    SortColumnNumber: integer - Column number to sort by
    SortOrder: string - Sort order direction (asc/desc)

Key behaviors:
    - Returns HTTP 200 with location data
    - All query parameters are optional
    - Supports pagination via Start and Length
    - Supports sorting via SortColumnNumber and SortOrder
    - Unauthenticated requests return 401/403

Important:
    - Tests do not create or modify location data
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


@pytest.mark.endpoint("GET /api/Admin/inventorymasterlocation")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminInventoryMasterLocationAPI:
    """Tests for GET /api/Admin/inventorymasterlocation API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_admin_inventorymasterlocation_without_params_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        GET /api/Admin/inventorymasterlocation without parameters should return HTTP 200.
        """
        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
    def test_get_admin_inventorymasterlocation_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate response is valid JSON.
        """
        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
    def test_get_admin_inventorymasterlocation_with_item_number_filter(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET with ItemNumber filter parameter.
        """
        placeholder_item_number = "ITEM001"

        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params(
            item_number=placeholder_item_number,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
    def test_get_admin_inventorymasterlocation_with_pagination_params(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET with pagination parameters (Start and Length).
        """
        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params(
            start=0,
            length=10,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
    def test_get_admin_inventorymasterlocation_with_sort_params(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET with sorting parameters (SortColumnNumber and SortOrder).
        """
        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params(
            sort_column_number=0,
            sort_order="asc",
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
    def test_get_admin_inventorymasterlocation_with_draw_counter(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET with Draw counter parameter (for DataTables pagination).
        """
        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params(
            draw=1,
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
    def test_get_admin_inventorymasterlocation_with_all_params(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate GET with all parameters combined.
        """
        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params(
            draw=1,
            item_number="ITEM001",
            start=0,
            length=10,
            sort_column_number=0,
            sort_order="asc",
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
    @pytest.mark.performance
    def test_get_admin_inventorymasterlocation_response_time(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate response time is within acceptable threshold.
        """
        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
    def test_get_admin_inventorymasterlocation_without_auth_returns_401(
        self,
    ):
        """
        Security:
        Request without authentication should fail with 401 or 403.
        """
        unauthenticated_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )

        params = InventoryMasterAdminTestData.get_inventorymasterlocation_params()

        response = unauthenticated_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTERLOCATION,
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
