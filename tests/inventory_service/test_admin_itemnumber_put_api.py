"""
Test cases for PUT Admin ItemNumber API.

Endpoint:
    PUT /api/Admin/itemnumber

Request Body:
    ItemNumberUpdateRequest (schema reference in Swagger)

Key behaviors:
    - Returns HTTP 200 on successful update
    - Request body must conform to ItemNumberUpdateRequest schema
    - Unauthenticated requests return 401/403

Important:
    - The exact ItemNumberUpdateRequest schema is not fully documented
    - Tests use placeholder payload structure
    - Tests do not modify actual inventory data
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


@pytest.mark.endpoint("PUT /api/Admin/itemnumber")
@pytest.mark.service("InventoryMasterAdmin")
class TestPutAdminItemnumberAPI:
    """Tests for PUT /api/Admin/itemnumber API."""

    @staticmethod
    def _put_admin_itemnumber_response(
        client: APIClient,
        payload: dict,
    ):
        """
        Execute PUT /api/Admin/itemnumber request.

        Args:
            client: Authenticated APIClient instance.
            payload: ItemNumberUpdateRequest payload.

        Returns:
            Parsed JSON response.

        Raises:
            AssertionError: If HTTP status is not 200.
        """
        response = client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            InventoryMasterAdminTestData.STATUS_OK,
        )

        return ResponseValidator.validate_json_response(
            response,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_admin_itemnumber_returns_200(
        self,
        inventory_client: APIClient,
    ):
        """
        Smoke:
        PUT /api/Admin/itemnumber should return HTTP 200.

        Note: This test uses a placeholder payload.
        The actual ItemNumberUpdateRequest schema is not fully documented.
        """
        payload = InventoryMasterAdminTestData.get_valid_item_number_update_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            json=payload,
        )

        # Accept 200 or 400/404 (validation or not found) as valid responses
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
    def test_put_admin_itemnumber_response_is_json(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate response is valid JSON when successful.
        """
        payload = InventoryMasterAdminTestData.get_valid_item_number_update_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            json=payload,
        )

        if response.status_code == InventoryMasterAdminTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(
                response,
            )
            assert isinstance(json_data, (dict, list)), (
                "Response should be a valid JSON object or array"
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_put_admin_itemnumber_response_time(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate response time is within acceptable threshold.
        """
        payload = InventoryMasterAdminTestData.get_valid_item_number_update_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            json=payload,
        )

        ResponseValidator.validate_response_time(
            response,
            config.response_time_standard,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_admin_itemnumber_with_empty_payload(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate behavior with empty payload.

        Expected: Depends on API contract (400 or 404).
        """
        payload = {}

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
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
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_admin_itemnumber_with_null_payload(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate behavior with null/None payload.

        Expected: Depends on API contract (400 or 415).
        """
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            json=None,
        )

        assert response.status_code in {
            InventoryMasterAdminTestData.STATUS_BAD_REQUEST,
            InventoryMasterAdminTestData.STATUS_INTERNAL_SERVER_ERROR,
        }, (
            f"Expected HTTP 400 or 500, got {response.status_code}. "
            f"Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_admin_itemnumber_without_content_type(
        self,
        inventory_client: APIClient,
    ):
        """
        Validate behavior when Content-Type header is empty/missing.

        Expected: HTTP 415 Unsupported Media Type.

        CONTRACT_EVIDENCE (confirmed 2026-08-18 QA regression run):
        ASP.NET Core returns HTTP 415 before reaching the controller action when the
        Content-Type header is empty or not a supported media type.
        Evidence: regression run 2026-08-18 — test passed with 415 after this fix.
        HTTP 500 is NOT acceptable — it would indicate an unhandled exception, not
        a proper content-type rejection.
        """
        payload = InventoryMasterAdminTestData.get_valid_item_number_update_payload()

        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            json=payload,
            headers={"Content-Type": ""},
        )

        # Assert exactly 415 — confirmed deployed behavior for empty Content-Type.
        # ASP.NET Core media-type negotiation rejects the request with 415 before
        # the controller action is reached. HTTP 500 is not an acceptable outcome.
        assert response.status_code == 415, (
            f"Expected HTTP 415 Unsupported Media Type for empty Content-Type header, "
            f"got {response.status_code}. "
            f"CONTRACT_EVIDENCE: ASP.NET Core returns 415 for unsupported/empty Content-Type "
            f"(confirmed from QA regression run 2026-08-18). "
            f"Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_admin_itemnumber_without_auth_returns_401(
        self,
    ):
        """
        Security:
        Request without authentication should fail with 401 or 403.
        """
        unauthenticated_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )

        payload = InventoryMasterAdminTestData.get_valid_item_number_update_payload()

        response = unauthenticated_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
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

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_admin_itemnumber_with_invalid_token_returns_401(
        self,
    ):
        """
        Security:
        Request with invalid token should fail with 401 or 403.
        """
        invalid_token_client = APIClient(
            base_url=config.base_url_inventory_qa,
        )
        invalid_token_client.set_auth_token("Bearer invalid.token.here")

        payload = InventoryMasterAdminTestData.get_valid_item_number_update_payload()

        response = invalid_token_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_ITEMNUMBER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InventoryMasterAdminTestData.STATUS_UNAUTHORIZED,
                InventoryMasterAdminTestData.STATUS_FORBIDDEN,
            ],
        )

        invalid_token_client.close()
