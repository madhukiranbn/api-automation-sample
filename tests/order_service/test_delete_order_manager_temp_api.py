"""
Test cases for DELETE /api/orders/OrderManager/temp API.

Current Swagger KEY: order|DELETE|/api/orders/ordermanager/temp
Backend: OrderManagerController.OrderManagerTempDelete()
  -> IOrderManagerService.ClearOrderManagerTempAsync()
  -> LegacyCommonResponse<string>

No request body.
Response envelope: LegacyCommonResponse<T>
  { data:"", responseMessage:"Record deleted successfully.", isExecuted:true, statusCode, messages }
data: empty string (string.Empty from service)

Business intent: Clears the WSID working set populated by POST tempdata.
  Idempotent: calling DELETE when the working set is already empty still returns isExecuted=true.
  Setup: POST /api/orders/OrderManager/tempdata first to populate the working set.

Developer scenario reconciliation:
  - No developer controller test for temp DELETE found in OrderManagerControllerTests.cs.
    NOT_APPLICABLE: No developer scenario for this DELETE path.

Coverage: H (happy path + envelope with POST setup), S (schema/contract), X (idempotent — second DELETE still succeeds), A (auth).
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.order_manager_test_data import OrderManagerTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def order_service_client() -> APIClient:
    """Create Order Service API client with a dynamic bearer token."""
    client = APIClient(base_url=config.base_url)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestDeleteOrderManagerTempAPI:
    """Tests for DELETE /api/orders/OrderManager/temp."""

    ENDPOINT = OrderManagerTestData.ENDPOINT_TEMP
    ENDPOINT_TEMPDATA = OrderManagerTestData.ENDPOINT_TEMPDATA

    def _populate_temp(self, client: APIClient) -> None:
        """Helper: POST tempdata to populate the WSID working set."""
        response = client.post(
            self.ENDPOINT_TEMPDATA,
            json=OrderManagerTestData.get_valid_tempdata_payload(),
        )
        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_temp_returns_success(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: POST tempdata first, then DELETE returns 200 with isExecuted=true."""
        # Setup: populate the working set.
        self._populate_temp(order_service_client)

        response = order_service_client.delete(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["isExecuted"] is True
        assert json_data["responseMessage"] == OrderManagerTestData.EXPECTED_RESPONSE_MESSAGE_DELETED

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_temp_response_structure(
        self,
        order_service_client,
    ):
        """S: LegacyCommonResponse envelope fields match the Swagger contract."""
        # Setup: populate the working set.
        self._populate_temp(order_service_client)

        response = order_service_client.delete(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in OrderManagerTestData.EXPECTED_LEGACY_ENVELOPE_FIELDS:
            assert field in json_data

        assert json_data["isExecuted"] is True
        # data is an empty string for this endpoint.
        assert json_data["data"] is not None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_temp_when_already_empty_still_returns_success(
        self,
        order_service_client,
    ):
        """X: DELETE when working set is already empty — idempotent, still returns isExecuted=true."""
        # Ensure working set is empty first (clear any existing state).
        order_service_client.delete(self.ENDPOINT)

        # Second DELETE — working set is empty.
        response = order_service_client.delete(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: ClearOrderManagerTempAsync is idempotent — deleting an empty set returns ok=true.
        assert json_data["isExecuted"] is True

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_temp_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.delete(self.ENDPOINT)

            ResponseValidator.validate_status_code(
                response,
                [
                    OrderManagerTestData.STATUS_UNAUTHORIZED,
                    OrderManagerTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
