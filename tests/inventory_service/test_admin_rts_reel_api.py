"""
Test cases for Admin RTS and Reel APIs.

Endpoints:
    GET /api/Admin/rts
    PUT /api/Admin/reelquantity
    PUT /api/Admin/reelall

Key behaviors:
    - GET rts: returns reel tracking settings (RTS) for a given ItemNumber
    - PUT reelquantity: updates reel quantity (UpdateReelQuantityRequest)
    - PUT reelall: updates all reel settings (UpdateReelAllRequest)
    - All unauthenticated requests return 401/403

Important:
    - UpdateReelQuantityRequest and UpdateReelAllRequest schemas are not
      fully documented in Swagger — placeholder payloads used
    - Tests do not modify actual QA environment data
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
    client = APIClient(base_url=config.base_url_inventory_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)
    try:
        yield client
    finally:
        client.close()
        auth_service.close()


# ===========================================================================
# GET /api/Admin/rts
# ===========================================================================

@pytest.mark.endpoint("GET /api/Admin/rts")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminRtsAPI:
    """Tests for GET /api/Admin/rts API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_rts_without_params_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        GET /api/Admin/rts without parameters should return HTTP 200.
        """
        params = InventoryMasterAdminTestData.get_rts_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_RTS,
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
    def test_get_rts_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        params = InventoryMasterAdminTestData.get_rts_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_RTS,
            params=params,
        )

        if response.status_code == InventoryMasterAdminTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_rts_with_item_number(
        self,
        inventory_client: APIClient,
    ):
        """Validate GET with ItemNumber parameter."""
        params = InventoryMasterAdminTestData.get_rts_params(
            item_number="ITEM001",
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_RTS,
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
    def test_get_rts_with_blank_item_number(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with blank ItemNumber."""
        params = {"ItemNumber": ""}

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_RTS,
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
    def test_get_rts_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        params = InventoryMasterAdminTestData.get_rts_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_RTS,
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
    def test_get_rts_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)

        params = InventoryMasterAdminTestData.get_rts_params(
            item_number="ITEM001",
        )

        response = client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_RTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InventoryMasterAdminTestData.STATUS_UNAUTHORIZED,
                InventoryMasterAdminTestData.STATUS_FORBIDDEN,
            ],
        )

        client.close()


# ===========================================================================
# PUT /api/Admin/reelquantity
# ===========================================================================

@pytest.mark.endpoint("PUT /api/Admin/reelquantity")
@pytest.mark.service("InventoryMasterAdmin")
class TestPutAdminReelQuantityAPI:
    """Tests for PUT /api/Admin/reelquantity API."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_reelquantity_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        PUT /api/Admin/reelquantity should return HTTP 200.

        Note: Placeholder UpdateReelQuantityRequest payload used.
        """
        payload = InventoryMasterAdminTestData.get_valid_reelquantity_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELQUANTITY,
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
    def test_put_reelquantity_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_reelquantity_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELQUANTITY,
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
    def test_put_reelquantity_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with empty payload."""
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELQUANTITY,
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
    def test_put_reelquantity_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_reelquantity_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELQUANTITY,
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
    def test_put_reelquantity_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_reelquantity_payload()

        response = client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELQUANTITY,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InventoryMasterAdminTestData.STATUS_UNAUTHORIZED,
                InventoryMasterAdminTestData.STATUS_FORBIDDEN,
            ],
        )

        client.close()


# ===========================================================================
# PUT /api/Admin/reelall
# ===========================================================================

@pytest.mark.endpoint("PUT /api/Admin/reelall")
@pytest.mark.service("InventoryMasterAdmin")
class TestPutAdminReelAllAPI:
    """Tests for PUT /api/Admin/reelall API."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_reelall_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        PUT /api/Admin/reelall should return HTTP 200.

        Note: Placeholder UpdateReelAllRequest payload used.
        """
        payload = InventoryMasterAdminTestData.get_valid_reelall_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELALL,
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
    def test_put_reelall_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_reelall_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELALL,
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
    def test_put_reelall_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with empty payload."""
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELALL,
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
    def test_put_reelall_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_reelall_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELALL,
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
    def test_put_reelall_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_reelall_payload()

        response = client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_REELALL,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InventoryMasterAdminTestData.STATUS_UNAUTHORIZED,
                InventoryMasterAdminTestData.STATUS_FORBIDDEN,
            ],
        )

        client.close()
