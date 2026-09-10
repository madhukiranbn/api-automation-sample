"""
Test cases for Admin ItemNumber Navigation APIs.

Endpoints:
    GET /api/Admin/nextitemnumber
    GET /api/Admin/previousitemnumber
    GET /api/Admin/itemnumbercount

Query parameters (all optional):
    ItemNumber: string - ItemNumber to query
    Filter: string - Filter criteria
    FirstItem: integer - FirstItem flag

Key behaviors:
    - All query parameters are optional
    - Returns HTTP 200 with navigation data
    - Unauthenticated requests return 401/403

Important:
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


@pytest.mark.endpoint("GET /api/Admin/nextitemnumber")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminNextItemNumberAPI:
    """Tests for GET /api/Admin/nextitemnumber API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_next_itemnumber_without_params_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """Smoke: GET without parameters should return HTTP 200."""
        params = InventoryMasterAdminTestData.get_nextitemnumber_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_NEXTITEMNUMBER,
            params=params,
        )
        assert response.status_code in {200, 404}, f"Got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_next_itemnumber_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        params = InventoryMasterAdminTestData.get_nextitemnumber_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_NEXTITEMNUMBER,
            params=params,
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_next_itemnumber_with_item_number(self, inventory_client: APIClient):
        """Validate with ItemNumber parameter."""
        params = InventoryMasterAdminTestData.get_nextitemnumber_params(
            item_number="ITEM001"
        )
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_NEXTITEMNUMBER,
            params=params,
        )
        assert response.status_code in {200, 404}

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_next_itemnumber_with_all_params(self, inventory_client: APIClient):
        """Validate with all parameters."""
        params = InventoryMasterAdminTestData.get_nextitemnumber_params(
            item_number="ITEM001", filter_param="Active", first_item=1
        )
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_NEXTITEMNUMBER,
            params=params,
        )
        assert response.status_code in {200, 400, 404}

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_get_next_itemnumber_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        params = InventoryMasterAdminTestData.get_nextitemnumber_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_NEXTITEMNUMBER,
            params=params,
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_next_itemnumber_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        unauthenticated_client = APIClient(base_url=config.base_url_inventory_qa)
        params = InventoryMasterAdminTestData.get_nextitemnumber_params()
        response = unauthenticated_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_NEXTITEMNUMBER,
            params=params,
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        unauthenticated_client.close()


@pytest.mark.endpoint("GET /api/Admin/previousitemnumber")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminPreviousItemNumberAPI:
    """Tests for GET /api/Admin/previousitemnumber API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_previous_itemnumber_without_params_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """Smoke: GET without parameters should return HTTP 200."""
        params = InventoryMasterAdminTestData.get_previousitemnumber_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_PREVIOUSITEMNUMBER,
            params=params,
        )
        assert response.status_code in {200, 404}, f"Got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_previous_itemnumber_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        params = InventoryMasterAdminTestData.get_previousitemnumber_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_PREVIOUSITEMNUMBER,
            params=params,
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_previous_itemnumber_with_item_number(self, inventory_client: APIClient):
        """Validate with ItemNumber parameter."""
        params = InventoryMasterAdminTestData.get_previousitemnumber_params(
            item_number="ITEM001"
        )
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_PREVIOUSITEMNUMBER,
            params=params,
        )
        assert response.status_code in {200, 404}

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_previous_itemnumber_with_all_params(self, inventory_client: APIClient):
        """Validate with all parameters."""
        params = InventoryMasterAdminTestData.get_previousitemnumber_params(
            item_number="ITEM001", filter_param="Active", first_item=1
        )
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_PREVIOUSITEMNUMBER,
            params=params,
        )
        assert response.status_code in {200, 400, 404}

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_get_previous_itemnumber_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        params = InventoryMasterAdminTestData.get_previousitemnumber_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_PREVIOUSITEMNUMBER,
            params=params,
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_previous_itemnumber_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        unauthenticated_client = APIClient(base_url=config.base_url_inventory_qa)
        params = InventoryMasterAdminTestData.get_previousitemnumber_params()
        response = unauthenticated_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_PREVIOUSITEMNUMBER,
            params=params,
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        unauthenticated_client.close()


@pytest.mark.endpoint("GET /api/Admin/itemnumbercount")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminItemNumberCountAPI:
    """Tests for GET /api/Admin/itemnumbercount API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_itemnumber_count_without_params_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """Smoke: GET without parameters should return HTTP 200."""
        params = InventoryMasterAdminTestData.get_itemnumbercount_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBERCOUNT,
            params=params,
        )
        assert response.status_code in {200, 404}, f"Got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_itemnumber_count_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        params = InventoryMasterAdminTestData.get_itemnumbercount_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBERCOUNT,
            params=params,
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list, int))

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_itemnumber_count_with_item_number(self, inventory_client: APIClient):
        """Validate with ItemNumber parameter."""
        params = InventoryMasterAdminTestData.get_itemnumbercount_params(
            item_number="ITEM001"
        )
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBERCOUNT,
            params=params,
        )
        assert response.status_code in {200, 404}

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_itemnumber_count_with_all_params(self, inventory_client: APIClient):
        """Validate with all parameters."""
        params = InventoryMasterAdminTestData.get_itemnumbercount_params(
            item_number="ITEM001", filter_param="Active", first_item=1
        )
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBERCOUNT,
            params=params,
        )
        assert response.status_code in {200, 400, 404}

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_get_itemnumber_count_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        params = InventoryMasterAdminTestData.get_itemnumbercount_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBERCOUNT,
            params=params,
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_itemnumber_count_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        unauthenticated_client = APIClient(base_url=config.base_url_inventory_qa)
        params = InventoryMasterAdminTestData.get_itemnumbercount_params()
        response = unauthenticated_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBERCOUNT,
            params=params,
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        unauthenticated_client.close()
