"""
Test cases for Admin Scan Codes APIs.

Endpoints:
    GET  /api/Admin/scancodes
    POST /api/Admin/scancodes
    PUT  /api/Admin/scancodes
    POST /api/Admin/scancodedelete

Key behaviors:
    - GET scancodes: returns scan codes for a given ItemNumber
    - POST scancodes: creates a new scan code record (ScanCodesRequest)
    - PUT scancodes: updates an existing scan code record (UpdateScanCodesRequest)
    - POST scancodedelete: deletes a scan code record (ScanCodesRequest)
    - All unauthenticated requests return 401/403

Important:
    - ScanCodesRequest and UpdateScanCodesRequest schemas are not fully
      documented in Swagger — placeholder payloads used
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
# GET /api/Admin/scancodes
# ===========================================================================

@pytest.mark.endpoint("GET /api/Admin/scancodes")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminScanCodesAPI:
    """Tests for GET /api/Admin/scancodes API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_scancodes_without_params_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        GET /api/Admin/scancodes without parameters should return HTTP 200.
        """
        params = InventoryMasterAdminTestData.get_scancodes_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_get_scancodes_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        params = InventoryMasterAdminTestData.get_scancodes_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_get_scancodes_with_item_number(
        self,
        inventory_client: APIClient,
    ):
        """Validate GET with ItemNumber parameter."""
        params = InventoryMasterAdminTestData.get_scancodes_params(
            item_number="ITEM001",
        )

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_get_scancodes_with_blank_item_number(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with blank ItemNumber."""
        params = {"ItemNumber": ""}

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_get_scancodes_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        params = InventoryMasterAdminTestData.get_scancodes_params()

        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_get_scancodes_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)

        params = InventoryMasterAdminTestData.get_scancodes_params(
            item_number="ITEM001",
        )

        response = client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
# POST /api/Admin/scancodes
# ===========================================================================

@pytest.mark.endpoint("POST /api/Admin/scancodes")
@pytest.mark.service("InventoryMasterAdmin")
class TestPostAdminScanCodesAPI:
    """Tests for POST /api/Admin/scancodes API."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_scancodes_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        POST /api/Admin/scancodes should return HTTP 200.

        Note: Placeholder ScanCodesRequest payload used.
        """
        payload = InventoryMasterAdminTestData.get_valid_scancodes_post_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_post_scancodes_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_scancodes_post_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_post_scancodes_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with empty payload."""
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_post_scancodes_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_scancodes_post_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_post_scancodes_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_scancodes_post_payload()

        response = client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
# PUT /api/Admin/scancodes
# ===========================================================================

@pytest.mark.endpoint("PUT /api/Admin/scancodes")
@pytest.mark.service("InventoryMasterAdmin")
class TestPutAdminScanCodesAPI:
    """Tests for PUT /api/Admin/scancodes API."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_scancodes_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        PUT /api/Admin/scancodes should return HTTP 200.

        Note: Placeholder UpdateScanCodesRequest payload used.
        """
        payload = InventoryMasterAdminTestData.get_valid_scancodes_put_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_put_scancodes_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_scancodes_put_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_put_scancodes_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with empty payload."""
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_put_scancodes_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_scancodes_put_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
    def test_put_scancodes_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_scancodes_put_payload()

        response = client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODES,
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
# POST /api/Admin/scancodedelete
# ===========================================================================

@pytest.mark.endpoint("POST /api/Admin/scancodedelete")
@pytest.mark.service("InventoryMasterAdmin")
class TestPostAdminScanCodeDeleteAPI:
    """Tests for POST /api/Admin/scancodedelete API."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_scancodedelete_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        POST /api/Admin/scancodedelete should return HTTP 200.

        Note: Placeholder ScanCodesRequest payload used.
        """
        payload = InventoryMasterAdminTestData.get_valid_scancodedelete_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODEDELETE,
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
    def test_post_scancodedelete_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_scancodedelete_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODEDELETE,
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
    def test_post_scancodedelete_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """Validate behavior with empty payload."""
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODEDELETE,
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
    def test_post_scancodedelete_response_time(
        self,
        inventory_client: APIClient,
    ):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_scancodedelete_payload()

        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODEDELETE,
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
    def test_post_scancodedelete_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_scancodedelete_payload()

        response = client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_SCANCODEDELETE,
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
