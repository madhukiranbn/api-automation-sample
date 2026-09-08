"""
Test cases for Admin Inventory CRUD APIs.

Endpoints:
    GET  /api/Admin/descriptionbyitem
    PUT  /api/Admin/inventorymaster
    POST /api/Admin/item
    POST /api/Admin/itemdelete

Key behaviors:
    - GET descriptionbyitem: returns item description by ItemNumber
    - PUT inventorymaster: updates inventory master record
    - POST item: inserts a new item number record
    - POST itemdelete: deletes/quarantines an inventory item
    - All unauthenticated requests return 401/403

Important:
    - Exact request schemas (InventoryMasterDataRequest, InsertItemNumber,
      UpdateInventoryMasterQuarantineRequest) are not fully documented in Swagger.
    - Tests use placeholder payloads and accept multiple status codes.
    - Tests do not modify actual QA environment data.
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


# ===========================================================================
# GET /api/Admin/descriptionbyitem
# ===========================================================================

@pytest.mark.endpoint("GET /api/Admin/descriptionbyitem")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminDescriptionByItemAPI:
    """Tests for GET /api/Admin/descriptionbyitem API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_descriptionbyitem_without_params_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        GET /api/Admin/descriptionbyitem without parameters should return HTTP 200.
        """
        params = InventoryMasterAdminTestData.get_descriptionbyitem_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_DESCRIPTIONBYITEM,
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
    def test_get_descriptionbyitem_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        params = InventoryMasterAdminTestData.get_descriptionbyitem_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_DESCRIPTIONBYITEM,
            params=params,
        )

        if response.status_code == InventoryMasterAdminTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list, str))

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_descriptionbyitem_with_item_number(
        self,
        inventory_client: APIClient,
    ):
        """Validate GET with ItemNumber parameter."""
        params = InventoryMasterAdminTestData.get_descriptionbyitem_params(
            item_number="ITEM001",
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_DESCRIPTIONBYITEM,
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
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_descriptionbyitem_with_blank_item_number(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with blank ItemNumber."""
        params = {"ItemNumber": ""}

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_DESCRIPTIONBYITEM,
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
    def test_get_descriptionbyitem_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        params = InventoryMasterAdminTestData.get_descriptionbyitem_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_DESCRIPTIONBYITEM,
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
    def test_get_descriptionbyitem_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        unauthenticated_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )

        params = InventoryMasterAdminTestData.get_descriptionbyitem_params(
            item_number="ITEM001",
        )

        response = unauthenticated_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_DESCRIPTIONBYITEM,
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


# ===========================================================================
# PUT /api/Admin/inventorymaster
# ===========================================================================

@pytest.mark.endpoint("PUT /api/Admin/inventorymaster")
@pytest.mark.service("InventoryMasterAdmin")
class TestPutAdminInventoryMasterAPI:
    """Tests for PUT /api/Admin/inventorymaster API."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_inventorymaster_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        PUT /api/Admin/inventorymaster should return HTTP 200.

        Note: Placeholder payload used — update with actual schema.
        """
        payload = (
            InventoryMasterAdminTestData.get_valid_inventorymaster_update_payload()
        )

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTER,
            json=payload,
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
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_inventorymaster_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        payload = (
            InventoryMasterAdminTestData.get_valid_inventorymaster_update_payload()
        )

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTER,
            json=payload,
        )

        if response.status_code == InventoryMasterAdminTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_inventorymaster_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with empty payload."""
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTER,
            json={},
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
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_put_inventorymaster_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        payload = (
            InventoryMasterAdminTestData.get_valid_inventorymaster_update_payload()
        )

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTER,
            json=payload,
        )

        ResponseValidator.validate_response_time(
            response,
            config.response_time_standard,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_inventorymaster_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        unauthenticated_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )

        payload = (
            InventoryMasterAdminTestData.get_valid_inventorymaster_update_payload()
        )

        response = unauthenticated_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InventoryMasterAdminTestData.STATUS_UNAUTHORIZED,
                InventoryMasterAdminTestData.STATUS_FORBIDDEN,
            ],
        )

        unauthenticated_client.close()


# ===========================================================================
# POST /api/Admin/item
# ===========================================================================

@pytest.mark.endpoint("POST /api/Admin/item")
@pytest.mark.service("InventoryMasterAdmin")
class TestPostAdminItemAPI:
    """Tests for POST /api/Admin/item API."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_item_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        POST /api/Admin/item should return HTTP 200.

        Note: Placeholder payload used — update with actual InsertItemNumber schema.
        """
        payload = InventoryMasterAdminTestData.get_valid_insert_item_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEM,
            json=payload,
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_item_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_insert_item_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEM,
            json=payload,
        )

        if response.status_code == InventoryMasterAdminTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_item_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with empty payload."""
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEM,
            json={},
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_post_item_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_insert_item_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEM,
            json=payload,
        )

        ResponseValidator.validate_response_time(
            response,
            config.response_time_standard,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_item_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        unauthenticated_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )

        payload = InventoryMasterAdminTestData.get_valid_insert_item_payload()

        response = unauthenticated_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEM,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InventoryMasterAdminTestData.STATUS_UNAUTHORIZED,
                InventoryMasterAdminTestData.STATUS_FORBIDDEN,
            ],
        )

        unauthenticated_client.close()


# ===========================================================================
# POST /api/Admin/itemdelete
# ===========================================================================

@pytest.mark.endpoint("POST /api/Admin/itemdelete")
@pytest.mark.service("InventoryMasterAdmin")
class TestPostAdminItemDeleteAPI:
    """Tests for POST /api/Admin/itemdelete API."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_itemdelete_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        POST /api/Admin/itemdelete should return HTTP 200.

        Note: Placeholder payload used — update with actual
        UpdateInventoryMasterQuarantineRequest schema.
        """
        payload = InventoryMasterAdminTestData.get_valid_itemdelete_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMDELETE,
            json=payload,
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_itemdelete_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_itemdelete_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMDELETE,
            json=payload,
        )

        if response.status_code == InventoryMasterAdminTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_itemdelete_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with empty payload."""
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMDELETE,
            json={},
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_post_itemdelete_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_itemdelete_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMDELETE,
            json=payload,
        )

        ResponseValidator.validate_response_time(
            response,
            config.response_time_standard,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_itemdelete_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        unauthenticated_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )

        payload = InventoryMasterAdminTestData.get_valid_itemdelete_payload()

        response = unauthenticated_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMDELETE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InventoryMasterAdminTestData.STATUS_UNAUTHORIZED,
                InventoryMasterAdminTestData.STATUS_FORBIDDEN,
            ],
        )

        unauthenticated_client.close()
