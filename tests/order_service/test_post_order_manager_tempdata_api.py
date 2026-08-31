"""
Test cases for POST /api/orders/OrderManager/tempdata API.

Current Swagger KEY: order|POST|/api/orders/ordermanager/tempdata
Backend: OrderManagerController.FillOrderManTempData()
  -> IOrderManagerService.PopulateOrderManagerTempAsync()
  -> LegacyCommonResponse<OrderManagerTempRequest>

Request body: OrderManagerTempRequest (all fields optional strings):
  { startRow, endRow, sortCol, sortOrder, searchColumn, searchString, sortColumn,
    Col, ColVal1, ColVal2, WhereClause, TransType, ViewType, OrderType, MaxOrders, filter }
Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Record inserted successfully.", isExecuted:true, statusCode, messages }
data: the echoed OrderManagerTempRequest

Business intent: Populates the WSID working set with matching orders for the Order Manager grid.
  Natural cleanup: DELETE /api/orders/OrderManager/temp clears the WSID working set.

Developer scenario reconciliation:
  - No developer controller test for tempdata POST found in OrderManagerControllerTests.cs.
    NOT_APPLICABLE: No developer scenario for this POST path.

Coverage: H (happy path + envelope), S (schema/contract), N (no body), A (auth).
Cleanup: DELETE /api/orders/OrderManager/temp after successful POST.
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


class TestPostOrderManagerTempDataAPI:
    """Tests for POST /api/orders/OrderManager/tempdata."""

    ENDPOINT = OrderManagerTestData.ENDPOINT_TEMPDATA
    ENDPOINT_TEMP = OrderManagerTestData.ENDPOINT_TEMP

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_tempdata_returns_success(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: happy path returns 200 with isExecuted=true and correct responseMessage.
        Cleanup: DELETE /api/orders/OrderManager/temp clears the working set.
        """
        payload = OrderManagerTestData.get_valid_tempdata_payload()

        response = order_service_client.post(
            self.ENDPOINT,
            json=payload,
        )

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
        assert json_data["responseMessage"] == OrderManagerTestData.EXPECTED_RESPONSE_MESSAGE_INSERTED

        # Cleanup: clear the working set after successful POST.
        try:
            order_service_client.delete(self.ENDPOINT_TEMP)
        except Exception:
            pass  # NOTE_PP: cleanup is best-effort; test result is not affected.

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_tempdata_response_structure(
        self,
        order_service_client,
    ):
        """S: LegacyCommonResponse envelope fields match the Swagger contract."""
        payload = OrderManagerTestData.get_valid_tempdata_payload()

        response = order_service_client.post(
            self.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            OrderManagerTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in OrderManagerTestData.EXPECTED_LEGACY_ENVELOPE_FIELDS:
            assert field in json_data

        assert json_data["isExecuted"] is True

        # Cleanup.
        try:
            order_service_client.delete(self.ENDPOINT_TEMP)
        except Exception:
            pass

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_tempdata_with_no_body_returns_error(
        self,
        order_service_client,
    ):
        """N: no body -> 400/415/422."""
        response = order_service_client.post(
            self.ENDPOINT,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                OrderManagerTestData.STATUS_BAD_REQUEST,
                OrderManagerTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                OrderManagerTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_tempdata_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.post(
                OrderManagerTestData.ENDPOINT_TEMPDATA,
                json=OrderManagerTestData.get_valid_tempdata_payload(),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    OrderManagerTestData.STATUS_UNAUTHORIZED,
                    OrderManagerTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
